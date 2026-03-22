# LinkBrand AI Backend

## Run Locally

1. Create a PostgreSQL database.
2. Copy `.env.example` to `.env`.
3. Update `DATABASE_URL`, `SECRET_KEY`, and optional AI/OAuth credentials.
4. Install dependencies:
   `pip install -r requirements.txt`
5. Start the API:
   `uvicorn app.main:app --reload`

The API runs on `http://localhost:8000` with routes under `/api`.

## Tests

```powershell
python -m pytest tests
```

## Alembic

Initial Alembic scaffold is included.

Run migrations:

```powershell
alembic upgrade head
```

Create a new migration after schema changes:

```powershell
alembic revision -m "describe_change"
```

For production, prefer:

```env
BOOTSTRAP_SCHEMA=false
RUN_STARTUP_MIGRATIONS_ON_BOOT=false
```

That way schema creation is handled by Alembic, not app startup.
