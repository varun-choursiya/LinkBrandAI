from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import LinkedInProfileDraftResponse, LinkedInProfileImportResponse, LinkedInProfileSaveRequest, UserProfileResponse
from app.services.linkedin_profile_import import build_profile_import_preview, save_profile_import
from app.services.user import build_user_profile

router = APIRouter()


@router.get("/profile", response_model=UserProfileResponse)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> UserProfileResponse:
    return build_user_profile(db, current_user)


@router.post("/linkedin/import-profile-document", response_model=LinkedInProfileDraftResponse)
async def import_profile_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
) -> LinkedInProfileDraftResponse:
    content = await file.read()
    return build_profile_import_preview(content, file.filename or "", current_user)


@router.post("/linkedin/save-profile-import", response_model=LinkedInProfileImportResponse)
def save_imported_profile(
    payload: LinkedInProfileSaveRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> LinkedInProfileImportResponse:
    return save_profile_import(db, current_user, payload)
