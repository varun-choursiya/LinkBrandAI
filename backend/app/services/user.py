import re

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserProfileResponse

NOISE_MARKERS = [
    "%pdf",
    "author (linkedin)",
    "resume generated from profile",
    "apache fop",
    "creationdate",
    "endobj",
    "rdf:description",
    "dc:description",
]
BAD_TITLE_RE = re.compile(r"^\(?\s*(?:[A-Za-z]+\s+)?20\d{2}\s*[-]\s*.*$")
BAD_LOCATION_RE = re.compile(r"^[A-Za-z]{2}\s*/\s*[a-z]{2}$")
DEFAULT_AVATAR_URL = "https://images.unsplash.com/photo-1542909168-82c3e7fdca5c?auto=format&fit=crop&w=240&q=80"


def _is_noisy(value: str | None) -> bool:
    if not value:
        return False
    lowered = value.lower()
    return any(marker in lowered for marker in NOISE_MARKERS) or ("<" in value and ">" in value)


def _clean_display_text(value: str | None, fallback: str) -> str:
    if not value or _is_noisy(value) or BAD_TITLE_RE.match(value.strip()):
        return fallback
    return re.sub(r"\s+", " ", value).strip()


def _clean_optional_text(value: str | None) -> str | None:
    if not value or _is_noisy(value) or BAD_TITLE_RE.match(value.strip()):
        return None
    return re.sub(r"\s+", " ", value).strip()


def _clean_location(value: str | None) -> str:
    if not value:
        return "Remote"
    cleaned = re.sub(r"\s+", " ", value).strip()
    if not cleaned or BAD_LOCATION_RE.match(cleaned):
        return "Remote"
    return cleaned


def build_user_profile(db: Session, user: User) -> UserProfileResponse:
    imported_skills = [item for item in (user.linkedin_skills or "").split("|") if item]
    top_skills = imported_skills[:5] if imported_skills else [skill.name for skill in user.skills[:5]]
    posts = len(user.posts)
    connections = 500 + user.id * 23 + len(top_skills) * 17
    activity_score = min(98, 55 + posts * 5 + len(top_skills) * 3)

    safe_role = _clean_optional_text(user.primary_role)
    safe_education = _clean_optional_text(user.current_education)
    safe_headline = _clean_display_text(user.headline, safe_role or safe_education or "LinkedIn Personal Brand Builder")
    safe_about = _clean_optional_text(user.linkedin_about)
    safe_company = _clean_optional_text(user.current_company)

    return UserProfileResponse(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        headline=safe_headline,
        primary_role=safe_role,
        current_company=safe_company,
        current_education=safe_education,
        avatar_url=user.avatar_url or DEFAULT_AVATAR_URL,
        linkedin_url=user.linkedin_url,
        location=_clean_location(user.location),
        connections=connections,
        posts=posts,
        activity_score=activity_score,
        top_skills=top_skills,
        linkedin_connected=bool(user.linkedin_connected),
        linkedin_member_id=user.linkedin_member_id,
        linkedin_profile_document_uploaded=bool(user.linkedin_profile_document_uploaded),
        linkedin_about=safe_about,
        linkedin_skills=imported_skills,
    )
