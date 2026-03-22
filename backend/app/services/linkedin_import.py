import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.user import User
from app.schemas.user import LinkedInJsonImportResponse


PROFILE_KEYS = {
    "name", "fullname", "full_name", "formattedname", "firstname", "lastname",
    "headline", "title", "occupation", "summaryheadline", "publicprofileurl", "linkedinurl",
    "email", "emailaddress", "location", "city", "country", "industry",
}
POST_LIST_KEYS = {"posts", "shares", "updates", "articles", "activity", "ugcposts"}
COUNT_KEYS = {"connections", "connectioncount", "followers", "postcount", "postscount"}


def _normalize_text(value: object) -> str | None:
    if isinstance(value, str):
        value = value.replace("\x00", "").strip()
        return value or None
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        items = [item for item in (_normalize_text(item) for item in value) if item]
        return ", ".join(items) if items else None
    if isinstance(value, dict):
        parts = [item for item in (_normalize_text(item) for item in value.values()) if item]
        return " / ".join(parts) if parts else None
    return None


def _flatten_pairs(node: object, parent: str = "") -> list[tuple[str, object]]:
    pairs: list[tuple[str, object]] = []
    if isinstance(node, dict):
        for key, value in node.items():
            normalized = key.replace(" ", "").replace("_", "").lower()
            pairs.append((normalized, value))
            pairs.extend(_flatten_pairs(value, normalized))
    elif isinstance(node, list):
        for item in node:
            pairs.extend(_flatten_pairs(item, parent))
    return pairs


def _find_first_text(node: object, candidates: set[str]) -> str | None:
    for key, value in _flatten_pairs(node):
        if key in candidates:
            text = _normalize_text(value)
            if text:
                return text
    return None


def _find_first_int(node: object, candidates: set[str]) -> int | None:
    for key, value in _flatten_pairs(node):
        if key in candidates:
            if isinstance(value, bool):
                continue
            if isinstance(value, (int, float)):
                return int(value)
            if isinstance(value, str):
                digits = "".join(char for char in value if char.isdigit())
                if digits:
                    return int(digits)
    return None


def _find_post_items(node: object) -> list[dict]:
    if isinstance(node, dict):
        for key, value in node.items():
            normalized = key.replace(" ", "").replace("_", "").lower()
            if normalized in POST_LIST_KEYS and isinstance(value, list):
                return [item for item in value if isinstance(item, dict)]
            found = _find_post_items(value)
            if found:
                return found
    elif isinstance(node, list):
        for item in node:
            found = _find_post_items(item)
            if found:
                return found
    return []


def _extract_headlines(post_items: list[dict]) -> list[str]:
    headlines: list[str] = []
    for item in post_items:
        for key in ["title", "headline", "text", "content", "summary", "commentary", "body"]:
            value = item.get(key)
            text = _normalize_text(value)
            if text:
                headlines.append(text[:180])
                break
        if len(headlines) >= 5:
            break
    return headlines


async def import_linkedin_json(db: Session, user: User, file: UploadFile) -> LinkedInJsonImportResponse:
    extension = Path(file.filename or "").suffix.lower()
    if extension != ".json":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please upload a LinkedIn JSON export file")

    content = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="JSON file too large")

    try:
        payload = json.loads(content.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid JSON file") from exc

    settings.upload_path.mkdir(parents=True, exist_ok=True)
    filename = f"linkedin_export_{user.id}_{uuid4().hex}.json"
    file_path = settings.upload_path / filename
    file_path.write_bytes(content)

    name = _find_first_text(payload, {"name", "fullname", "full_name", "formattedname"})
    headline = _find_first_text(payload, {"headline", "title", "occupation", "summaryheadline"})
    location = _find_first_text(payload, {"location", "city", "country"})
    linkedin_url = _find_first_text(payload, {"publicprofileurl", "linkedinurl"})
    imported_connections = _find_first_int(payload, {"connections", "connectioncount", "followers"})
    post_items = _find_post_items(payload)
    imported_posts = len(post_items) or _find_first_int(payload, {"postcount", "postscount"})
    headlines = _extract_headlines(post_items)

    user.full_name = name or user.full_name
    user.headline = headline or user.headline
    user.location = location or user.location
    user.linkedin_url = linkedin_url or user.linkedin_url
    user.linkedin_export_uploaded = True
    user.linkedin_export_path = str(file_path)
    user.linkedin_imported_connections = imported_connections
    user.linkedin_imported_posts = imported_posts
    user.linkedin_post_headlines = "|".join(headlines)
    user.linkedin_export_imported_at = datetime.now(timezone.utc)

    db.add(user)
    db.commit()
    db.refresh(user)

    return LinkedInJsonImportResponse(
        message="LinkedIn JSON imported successfully.",
        imported_connections=imported_connections,
        imported_posts=imported_posts,
        headlines=headlines,
    )
