# Expense Tracker API

A simple expense tracker API built with FastAPI, SQLAlchemy and PostgreSQL.
Users can register, log in (JWT) and manage their own income and expenses.

## Run locally
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and fill in `DATABASE_URL` and `SECRET_KEY`
3. `uvicorn main:app --reload`
4. Open http://127.0.0.1:8000/docs

## Run tests
`pytest`

## Endpoints
- POST /auth/register
- POST /auth/login
- POST /transactions
- GET /transactions
- GET /transactions/filter?type=expense&category=Food&minimum_amount=100&maximum_amount=5000
- GET /transactions/{id}
- PUT /transactions/{id}
- DELETE /transactions/{id}

Live link: https://expense-tracker-api-svvk.onrender.com/docs
