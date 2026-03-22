# LinkBrand AI Backend

## Run

1. Create a PostgreSQL database.
2. Copy `.env.example` to `.env` and update the values.
3. Install dependencies:
   `pip install -r requirements.txt`
4. Start the API:
   `uvicorn app.main:app --reload`

The API is available at `http://localhost:8000` with routes under `/api`.
