from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "LinkBrand AI API"
    app_env: str = "development"
    secret_key: str = "change-me"
    access_token_expire_minutes: int = 1440
    database_url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/linkbrand_ai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    frontend_url: str = "http://localhost:3000"
    upload_dir: str = "uploads"
    max_upload_mb: int = 5
    bootstrap_schema: bool = True
    run_startup_migrations_on_boot: bool = True
    auth_rate_limit_requests: int = 20
    auth_rate_limit_window_seconds: int = 60
    ai_rate_limit_requests: int = 30
    ai_rate_limit_window_seconds: int = 60
    linkedin_client_id: str = ""
    linkedin_client_secret: str = ""
    linkedin_redirect_uri: str = "http://localhost:8000/api/auth/linkedin/callback"
    linkedin_scopes: str = "openid profile email w_member_social"
    rapidapi_key: str = ""
    rapidapi_host: str = ""
    rapidapi_jobs_url: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def upload_path(self) -> Path:
        return Path(self.upload_dir)


settings = Settings()
