# E-Commerce Backend

## Setup

1. The default configuration uses a local SQLite database at `ecommerce.db`.
2. Copy `.env.example` to `.env` to configure an optional MySQL `DATABASE_URL` or `ADMIN_API_KEY`.
3. Install dependencies:
   `pip install -r requirements.txt`
4. Start the API:
   `uvicorn backend.main:app --reload`

API docs: http://127.0.0.1:8000/docs

Send `X-Admin-Key: <ADMIN_API_KEY>` for all `/admin` routes.
