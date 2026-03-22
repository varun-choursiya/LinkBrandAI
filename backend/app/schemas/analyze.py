from pydantic import BaseModel, Field


class AnalyzeProfileRequest(BaseModel):
    target_role: str = Field(min_length=2, max_length=120)


class AnalyzeProfileResponse(BaseModel):
    missing_skills: list[str]
    improvement_tips: list[str]
    content_strategy: list[str]
