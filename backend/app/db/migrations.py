from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine


USER_COLUMNS = {
    "linkedin_member_id": "ALTER TABLE users ADD COLUMN IF NOT EXISTS linkedin_member_id VARCHAR(255)",
    "linkedin_access_token": "ALTER TABLE users ADD COLUMN IF NOT EXISTS linkedin_access_token TEXT",
    "linkedin_refresh_token": "ALTER TABLE users ADD COLUMN IF NOT EXISTS linkedin_refresh_token TEXT",
    "linkedin_token_expires_at": "ALTER TABLE users ADD COLUMN IF NOT EXISTS linkedin_token_expires_at TIMESTAMPTZ",
    "linkedin_connected": "ALTER TABLE users ADD COLUMN IF NOT EXISTS linkedin_connected BOOLEAN DEFAULT FALSE",
    "linkedin_connected_at": "ALTER TABLE users ADD COLUMN IF NOT EXISTS linkedin_connected_at TIMESTAMPTZ",
    "linkedin_profile_document_uploaded": "ALTER TABLE users ADD COLUMN IF NOT EXISTS linkedin_profile_document_uploaded BOOLEAN DEFAULT FALSE",
    "linkedin_profile_document_path": "ALTER TABLE users ADD COLUMN IF NOT EXISTS linkedin_profile_document_path VARCHAR(500)",
    "linkedin_about": "ALTER TABLE users ADD COLUMN IF NOT EXISTS linkedin_about TEXT",
    "linkedin_skills": "ALTER TABLE users ADD COLUMN IF NOT EXISTS linkedin_skills TEXT",
    "primary_role": "ALTER TABLE users ADD COLUMN IF NOT EXISTS primary_role VARCHAR(160)",
    "current_company": "ALTER TABLE users ADD COLUMN IF NOT EXISTS current_company VARCHAR(160)",
    "current_education": "ALTER TABLE users ADD COLUMN IF NOT EXISTS current_education VARCHAR(220)",
}

JOB_COLUMNS = {
    "apply_url": "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS apply_url VARCHAR(1000)",
}


def _apply_columns(engine: Engine, table_name: str, statements: dict[str, str]) -> None:
    inspector = inspect(engine)
    if table_name not in inspector.get_table_names():
        return
    with engine.begin() as connection:
        for statement in statements.values():
            connection.execute(text(statement))


def run_startup_migrations(engine: Engine) -> None:
    _apply_columns(engine, "users", USER_COLUMNS)
    _apply_columns(engine, "jobs", JOB_COLUMNS)
