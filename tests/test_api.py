from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app

# tests use a temporary in-memory database, not the real one
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
Base.metadata.create_all(bind=engine)
client = TestClient(app)


def get_headers():
    client.post(
        "/auth/register",
        json={"username": "tester", "email": "tester@example.com", "password": "secret123"},
    )
    res = client.post("/auth/login", data={"username": "tester", "password": "secret123"})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def make_transaction(headers):
    return client.post(
        "/transactions",
        json={
            "title": "Lunch",
            "amount": 250,
            "type": "expense",
            "category": "Food",
            "date": "2026-01-10",
        },
        headers=headers,
    )


def test_create_transaction():
    headers = get_headers()
    res = make_transaction(headers)
    assert res.status_code == 201
    assert res.json()["title"] == "Lunch"
    assert res.json()["amount"] == 250


def test_get_transactions():
    headers = get_headers()
    make_transaction(headers)
    res = client.get("/transactions", headers=headers)
    assert res.status_code == 200
    assert len(res.json()) >= 1


def test_get_specific_transaction():
    headers = get_headers()
    transaction_id = make_transaction(headers).json()["id"]
    res = client.get(f"/transactions/{transaction_id}", headers=headers)
    assert res.status_code == 200
    assert res.json()["id"] == transaction_id

    # an id that does not exist gives 404
    assert client.get("/transactions/99999", headers=headers).status_code == 404


def test_update_transaction():
    headers = get_headers()
    transaction_id = make_transaction(headers).json()["id"]
    res = client.put(
        f"/transactions/{transaction_id}",
        json={
            "title": "Dinner",
            "amount": 500,
            "type": "expense",
            "category": "Food",
            "date": "2026-01-11",
        },
        headers=headers,
    )
    assert res.status_code == 200
    assert res.json()["title"] == "Dinner"
    assert res.json()["amount"] == 500


def test_delete_transaction():
    headers = get_headers()
    transaction_id = make_transaction(headers).json()["id"]
    res = client.delete(f"/transactions/{transaction_id}", headers=headers)
    assert res.status_code == 200

    # deleting again should give 404
    res = client.delete(f"/transactions/{transaction_id}", headers=headers)
    assert res.status_code == 404
