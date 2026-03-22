from pydantic import BaseModel, EmailStr, Field


class SignupRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)
    headline: str | None = Field(default=None, max_length=160)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LinkedInConnectResponse(BaseModel):
    authorization_url: str


class AuthResponse(TokenResponse):
    user: "UserProfileResponse"


from app.schemas.user import UserProfileResponse

AuthResponse.model_rebuild()
