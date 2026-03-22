from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.rate_limit import rate_limit
from app.db.session import get_db
from app.models.resume import Resume
from app.models.user import User
from app.schemas.resume import ResumeAnalysisResponse
from app.services.ai import analyze_resume_text
from app.services.resume import save_upload

router = APIRouter()
ai_limiter = rate_limit("ai_resume", settings.ai_rate_limit_requests, settings.ai_rate_limit_window_seconds)


@router.post("/resume/analyze", response_model=ResumeAnalysisResponse, dependencies=[Depends(ai_limiter)])
async def analyze_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResumeAnalysisResponse:
    file_path, text = await save_upload(file, current_user.id)
    analysis = analyze_resume_text(text)

    db_resume = Resume(
        filename=file.filename or "resume.txt",
        file_path=file_path,
        extracted_text=text,
        ats_score=analysis.ats_score,
        keyword_gaps=",".join(analysis.keyword_gaps),
        suggestions="|".join(analysis.suggestions),
        user_id=current_user.id,
    )
    db.add(db_resume)
    db.commit()
    return analysis
