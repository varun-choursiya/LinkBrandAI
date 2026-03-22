from pydantic import BaseModel


class ResumeAnalysisResponse(BaseModel):
    ats_score: int
    keyword_gaps: list[str]
    rewritten_bullets: list[str]
    suggestions: list[str]
