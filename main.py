from fastapi import FastAPI

import models
from database import engine
from routers import auth, transactions

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Expense Tracker API")

app.include_router(auth.router)
app.include_router(transactions.router)


@app.get("/")
def home():
    return {"message": "Expense Tracker API is running. Go to /docs to try it."}
