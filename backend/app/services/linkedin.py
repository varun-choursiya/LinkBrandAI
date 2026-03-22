from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_state_token, decrypt_text, encrypt_text, verify_state_token
from app.models.user import User

AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
USERINFO_URL = "https://api.linkedin.com/v2/userinfo"
UGC_POSTS_URL = "https://api.linkedin.com/v2/ugcPosts"


def ensure_linkedin_configured() -> None:
    if not settings.linkedin_client_id or not settings.linkedin_client_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="LinkedIn OAuth is not configured on the server.",
        )


def build_authorization_url(user: User) -> str:
    ensure_linkedin_configured()
    state = create_state_token(str(user.id))
    query = urlencode(
        {
            "response_type": "code",
            "client_id": settings.linkedin_client_id,
            "redirect_uri": settings.linkedin_redirect_uri,
            "scope": settings.linkedin_scopes,
            "state": state,
        }
    )
    return f"{AUTH_URL}?{query}"


def _normalize_location(value: object) -> str | None:
    if isinstance(value, str):
        cleaned = value.strip()
        if cleaned and "/" not in cleaned:
            return cleaned
        return None
    if isinstance(value, dict):
        city = value.get("city")
        region = value.get("region")
        country = value.get("country")
        parts = [part for part in [city, region, country] if isinstance(part, str) and part]
        return ", ".join(parts) if parts else None
    return None


def _extract_profile(data: dict) -> dict:
    given_name = data.get("given_name", "")
    family_name = data.get("family_name", "")
    full_name = (f"{given_name} {family_name}").strip() or data.get("name") or "LinkedIn User"
    profile_url = None
    vanity = data.get("vanityName") or data.get("preferred_username")
    if vanity:
        profile_url = f"https://www.linkedin.com/in/{vanity}"

    profile_location = _normalize_location(data.get("location"))

    return {
        "member_id": data.get("sub"),
        "full_name": full_name,
        "headline": data.get("headline") or data.get("job_title") or None,
        "avatar_url": data.get("picture") or None,
        "email": data.get("email") or None,
        "linkedin_url": profile_url,
        "location": profile_location,
    }


def exchange_code_for_user(db: Session, code: str, state: str) -> User:
    ensure_linkedin_configured()
    try:
        user_id = int(verify_state_token(state))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid LinkedIn OAuth state") from exc

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    with httpx.Client(timeout=20.0) as client:
        token_response = client.post(
            TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "code": code,
                "client_id": settings.linkedin_client_id,
                "client_secret": settings.linkedin_client_secret,
                "redirect_uri": settings.linkedin_redirect_uri,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )

        if token_response.status_code >= 400:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="LinkedIn token exchange failed")

        token_data = token_response.json()
        access_token = token_data.get("access_token")
        if not access_token:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="LinkedIn token exchange returned no access token")

        profile_response = client.get(
            USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )

        if profile_response.status_code >= 400:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="LinkedIn profile fetch failed")

        profile = _extract_profile(profile_response.json())

    user.linkedin_member_id = profile["member_id"]
    user.linkedin_access_token = encrypt_text(access_token)
    refresh_token = token_data.get("refresh_token")
    user.linkedin_refresh_token = encrypt_text(refresh_token) if refresh_token else None
    expires_in = int(token_data.get("expires_in", 0) or 0)
    user.linkedin_token_expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in) if expires_in else None
    user.linkedin_connected = True
    user.linkedin_connected_at = datetime.now(timezone.utc)
    user.full_name = profile["full_name"] or user.full_name
    user.headline = profile["headline"] or user.headline
    user.avatar_url = profile["avatar_url"] or user.avatar_url
    user.linkedin_url = profile["linkedin_url"] or user.linkedin_url
    if profile["location"]:
        user.location = profile["location"]

    if profile["email"] and profile["email"] == user.email:
        user.email = profile["email"]

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def publish_text_post(user: User, content: str) -> str:
    ensure_linkedin_configured()
    if not user.linkedin_connected or not user.linkedin_member_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Connect LinkedIn first before publishing posts.")

    access_token = decrypt_text(user.linkedin_access_token)
    if not access_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="LinkedIn access token is missing. Reconnect LinkedIn and try again.")

    author = f"urn:li:person:{user.linkedin_member_id}"
    payload = {
        "author": author,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": content},
                "shareMediaCategory": "NONE",
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
        },
    }

    with httpx.Client(timeout=20.0) as client:
        response = client.post(
            UGC_POSTS_URL,
            json=payload,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
                "X-Restli-Protocol-Version": "2.0.0",
            },
        )

    if response.status_code >= 400:
        detail = response.text or "LinkedIn post publish failed"
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

    post_id = response.headers.get("x-restli-id") or response.headers.get("X-RestLi-Id") or "published"
    return post_id
