from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.post import Post
from app.models.user import User
from app.schemas.post import GeneratePostRequest, GeneratedPost, LinkedInPublishResponse, PublishLinkedInPostRequest
from app.services.ai import generate_post
from app.services.linkedin import publish_text_post

router = APIRouter()


@router.post("/generate-post", response_model=GeneratedPost)
def create_post(
    payload: GeneratePostRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GeneratedPost:
    result = generate_post(payload.topic, payload.tone, current_user)
    post = Post(
        topic=payload.topic,
        tone=payload.tone,
        content=result.full_post,
        hashtags=",".join(result.hashtags),
        user_id=current_user.id,
    )
    db.add(post)
    db.commit()
    return result


@router.post("/post-to-linkedin", response_model=LinkedInPublishResponse)
def publish_linkedin_post(
    payload: PublishLinkedInPostRequest,
    current_user: User = Depends(get_current_user),
) -> LinkedInPublishResponse:
    post_id = publish_text_post(current_user, payload.content)
    return LinkedInPublishResponse(message="Post published to LinkedIn successfully.", post_id=post_id)
