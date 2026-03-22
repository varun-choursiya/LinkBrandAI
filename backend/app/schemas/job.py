from pydantic import BaseModel, Field


class JobsRequest(BaseModel):
    location: str = Field(default="Remote", max_length=120)
    relevance: str = Field(default="high", pattern="^(high|medium|all)$")
    work_mode: str = Field(default="all", pattern="^(all|remote|hybrid|onsite)$")
    posted_date: str = Field(default="all", pattern="^(all|today|3days|week|month)$")


class JobResponse(BaseModel):
    id: int
    title: str
    company: str
    location: str
    match_percent: int
    missing_skills: list[str]
    description: str
    apply_url: str | None
