from pydantic import BaseModel, Field


class GeneratePostRequest(BaseModel):
    topic: str = Field(min_length=4, max_length=200)
    tone: str = Field(pattern="^(professional|storytelling|viral)$")


class PublishLinkedInPostRequest(BaseModel):
    content: str = Field(min_length=10, max_length=3000)


class LinkedInPublishResponse(BaseModel):
    message: str
    post_id: str


class GeneratedPost(BaseModel):
    hook: str
    body: str
    cta: str
    hashtags: list[str]
    full_post: str
