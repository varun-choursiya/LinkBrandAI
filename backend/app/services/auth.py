from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.skill import Skill
from app.models.user import User
from app.schemas.auth import LoginRequest, SignupRequest


def signup_user(db: Session, payload: SignupRequest) -> tuple[User, str]:
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    user = User(
        full_name=payload.full_name,
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        headline=payload.headline or "Building a stronger LinkedIn presence",
    )
    db.add(user)
    db.flush()

    starter_skills = [
        Skill(user_id=user.id, name="Personal Branding", category="branding"),
        Skill(user_id=user.id, name="Content Strategy", category="content"),
        Skill(user_id=user.id, name="Networking", category="growth"),
    ]
    db.add_all(starter_skills)
    db.commit()
    db.refresh(user)

    return user, create_access_token(str(user.id))


def login_user(db: Session, payload: LoginRequest) -> tuple[User, str]:
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    return user, create_access_token(str(user.id))
