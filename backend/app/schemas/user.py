from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LinkedInProfileDraftResponse(BaseModel):
    draft_id: str
    headline: str | None
    primary_role: str | None
    current_education: str | None
    about: str | None
    skills: list[str]


class LinkedInProfileSaveRequest(BaseModel):
    draft_id: str
    primary_role: str | None = Field(default=None, max_length=160)
    current_education: str | None = Field(default=None, max_length=220)
    about: str | None = Field(default=None, max_length=1200)
    skills: list[str] = Field(default_factory=list)


class LinkedInProfileImportResponse(BaseModel):
    message: str
    headline: str | None
    primary_role: str | None
    current_company: str | None
    current_education: str | None
    about: str | None
    skills: list[str]


class UserProfileResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    headline: str
    primary_role: str | None
    current_company: str | None
    current_education: str | None
    avatar_url: str
    linkedin_url: str | None
    location: str
    connections: int
    posts: int
    activity_score: int
    top_skills: list[str]
    linkedin_connected: bool
    linkedin_member_id: str | None
    linkedin_profile_document_uploaded: bool
    linkedin_about: str | None
    linkedin_skills: list[str]

    model_config = ConfigDict(from_attributes=True)
