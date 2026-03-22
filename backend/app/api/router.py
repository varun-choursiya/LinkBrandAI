from fastapi import APIRouter

from app.api.routes import analyze, auth, jobs, posts, resume, user

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(user.router, prefix="/user", tags=["user"])
api_router.include_router(posts.router, tags=["posts"])
api_router.include_router(jobs.router, tags=["jobs"])
api_router.include_router(resume.router, tags=["resume"])
api_router.include_router(analyze.router, tags=["analyze"])
