# LinkBrand AI

LinkBrand AI is a full-stack SaaS for LinkedIn personal branding, AI-assisted content generation, profile analysis, resume scoring, and job discovery.

## Stack

- Frontend: Next.js App Router, Tailwind CSS, reusable UI primitives, Recharts
- Backend: FastAPI, SQLAlchemy, PostgreSQL, JWT auth, LinkedIn OAuth, OpenAI-ready services
- Infra: Dockerfiles for frontend/backend, PostgreSQL via Docker Compose, Alembic migration scaffold, GitHub Actions CI

## Local Development

### Backend

1. `cd backend`
2. `copy .env.example .env`
3. Fill `DATABASE_URL`, `SECRET_KEY`, and API keys
4. `pip install -r requirements.txt`
5. `uvicorn app.main:app --reload`

### Frontend

1. `cd frontend`
2. `copy .env.local.example .env.local`
3. `npm install`
4. `npm run dev`

Frontend runs on `http://localhost:3000`
Backend runs on `http://localhost:8000`

## Tests and Build Checks

### Backend tests

```powershell
python -m pytest backend\tests
```

### Frontend production build

```powershell
cd frontend
npm run build
```

## Database Migrations

Alembic scaffold is included in `backend/alembic`.

### Existing database created before Alembic

```powershell
cd backend
python -m alembic stamp 20260322_01
```

### Fresh database

```powershell
cd backend
python -m alembic upgrade head
```

### Recommended production env

```env
BOOTSTRAP_SCHEMA=false
RUN_STARTUP_MIGRATIONS_ON_BOOT=false
```

That keeps schema changes controlled through Alembic instead of app boot.

## Docker Compose

A root `docker-compose.yml` is included for local container deployment.

```powershell
docker compose up --build
```

Before running Docker Compose:
- create `backend/.env`
- create `frontend/.env.local`
- update secrets and API keys

## Operational Hardening

Included now:
- GitHub Actions CI in `.github/workflows/ci.yml`
- container healthchecks for frontend, backend, and Postgres
- lightweight in-memory rate limiting for auth and AI-heavy endpoints

## Production Readiness Notes

Current state is beta/deployment-ready for demos and pilot usage.

Before public launch, still recommended:
- rotate exposed secrets and API keys
- add managed logging/monitoring
- move from in-memory rate limits to Redis/shared store if running multiple backend instances
- wire deployment secrets into your hosting platform
