from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models  # noqa: F401
from app.api.router import api_router
from app.core.config import settings
from app.db.base import Base
from app.db.migrations import run_startup_migrations
from app.db.session import engine

if settings.bootstrap_schema:
    Base.metadata.create_all(bind=engine)

if settings.run_startup_migrations_on_boot:
    run_startup_migrations(engine)

app = FastAPI(title=settings.app_name)

allowed_origins = {
    *settings.frontend_origin_list,
    "http://localhost:3000",
    "http://127.0.0.1:3000",
}
allow_origin_regex = r"https://.*\.vercel\.app" if settings.cors_allow_vercel_preview else None

app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(origin for origin in allowed_origins if origin),
    allow_origin_regex=allow_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get("/")
def root() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
