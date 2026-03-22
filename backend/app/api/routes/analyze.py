from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.rate_limit import rate_limit
from app.models.user import User
from app.schemas.analyze import AnalyzeProfileRequest, AnalyzeProfileResponse
from app.services.ai import analyze_profile

router = APIRouter()
ai_limiter = rate_limit("ai_analyze", settings.ai_rate_limit_requests, settings.ai_rate_limit_window_seconds)


@router.post("/analyze-profile", response_model=AnalyzeProfileResponse, dependencies=[Depends(ai_limiter)])
def analyze_linkedin_profile(
    payload: AnalyzeProfileRequest,
    current_user: User = Depends(get_current_user),
) -> AnalyzeProfileResponse:
    return analyze_profile(current_user, payload.target_role)
