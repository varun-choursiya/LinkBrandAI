# LinkBrand AI

Production-ready full-stack SaaS for AI-powered LinkedIn personal branding.

## Structure

- `frontend/`: Next.js App Router client with Tailwind, reusable UI primitives, SaaS dashboard pages, and authenticated API integration.
- `backend/`: FastAPI service with JWT auth, PostgreSQL-ready SQLAlchemy models, AI workflows, and secure resume uploads.

## Quick Start

### Backend

1. `cd backend`
2. `copy .env.example .env`
3. Update `DATABASE_URL`, `SECRET_KEY`, and optional `OPENAI_API_KEY`
4. `pip install -r requirements.txt`
5. `uvicorn app.main:app --reload`

### Frontend

1. `cd frontend`
2. `copy .env.local.example .env.local`
3. `npm install`
4. `npm run dev`

Frontend: `http://localhost:3000`
Backend: `http://localhost:8000`
