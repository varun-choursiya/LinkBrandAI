from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.rate_limit import rate_limit
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import AuthResponse, LinkedInConnectResponse, LoginRequest, SignupRequest
from app.services.auth import login_user, signup_user
from app.services.linkedin import build_authorization_url, exchange_code_for_user
from app.services.user import build_user_profile

router = APIRouter()
auth_limiter = rate_limit("auth", settings.auth_rate_limit_requests, settings.auth_rate_limit_window_seconds)


@router.post("/signup", response_model=AuthResponse, dependencies=[Depends(auth_limiter)])
def signup(payload: SignupRequest, db: Session = Depends(get_db)) -> AuthResponse:
    user, token = signup_user(db, payload)
    return AuthResponse(access_token=token, user=build_user_profile(db, user))


@router.post("/login", response_model=AuthResponse, dependencies=[Depends(auth_limiter)])
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    user, token = login_user(db, payload)
    return AuthResponse(access_token=token, user=build_user_profile(db, user))


@router.get("/linkedin/connect-url", response_model=LinkedInConnectResponse)
def linkedin_connect_url(current_user: User = Depends(get_current_user)) -> LinkedInConnectResponse:
    return LinkedInConnectResponse(authorization_url=build_authorization_url(current_user))


@router.get("/linkedin/callback")
def linkedin_callback(
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    dashboard_url = f"{settings.frontend_url}/dashboard"

    if error:
        return RedirectResponse(url=f"{dashboard_url}?linkedin=error")
    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing LinkedIn callback parameters")

    exchange_code_for_user(db, code, state)
    return RedirectResponse(url=f"{dashboard_url}?linkedin=connected")
