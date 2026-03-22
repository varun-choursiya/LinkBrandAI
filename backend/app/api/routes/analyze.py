from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.analyze import AnalyzeProfileRequest, AnalyzeProfileResponse
from app.services.ai import analyze_profile

router = APIRouter()


@router.post("/analyze-profile", response_model=AnalyzeProfileResponse)
def analyze_linkedin_profile(
    payload: AnalyzeProfileRequest,
    current_user: User = Depends(get_current_user),
) -> AnalyzeProfileResponse:
    return analyze_profile(current_user, payload.target_role)
