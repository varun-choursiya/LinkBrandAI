from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.rate_limit import rate_limit
from app.db.session import get_db
from app.models.job import Job
from app.models.user import User
from app.schemas.job import JobResponse, JobsRequest
from app.services.ai import recommend_jobs

router = APIRouter()
ai_limiter = rate_limit("ai_jobs", settings.ai_rate_limit_requests, settings.ai_rate_limit_window_seconds)


@router.post("/jobs", response_model=list[JobResponse], dependencies=[Depends(ai_limiter)])
def get_jobs(
    payload: JobsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[JobResponse]:
    suggestions = recommend_jobs(current_user, payload.location, payload.relevance, payload.work_mode, payload.posted_date)
    existing = db.query(Job).filter(Job.user_id == current_user.id).all()
    if not existing:
        for item in suggestions:
            db.add(
                Job(
                    title=item["title"],
                    company=item["company"],
                    location=item["location"],
                    match_percent=item["match_percent"],
                    missing_skills=",".join(item["missing_skills"]),
                    description=item["description"],
                    apply_url=item.get("apply_url"),
                    user_id=current_user.id,
                )
            )
        db.commit()

    return [
        JobResponse(
            id=index + 1,
            title=item["title"],
            company=item["company"],
            location=item["location"],
            match_percent=item["match_percent"],
            missing_skills=item["missing_skills"],
            description=item["description"],
            apply_url=item.get("apply_url"),
        )
        for index, item in enumerate(suggestions)
    ]
