
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_restaurants():
    response = client.get("/restaurants/")
    assert response.status_code == 200
    assert len(response.json()) > 0


def test_hyderabad_restaurants():
    response = client.get("/restaurants/?city=Hyderabad")
    assert response.status_code == 200
    assert len(response.json()) > 0


def test_dishes():
    response = client.get("/dishes/")
    assert response.status_code == 200
    assert len(response.json()) > 0


def test_eval_token():
    response = client.post(
        "/api/eval/token",
        json={
            "diet": "veg",
            "allergens": ["peanut"],
            "city": "Hyderabad",
            "budget": 500
        }
    )
    assert response.status_code == 200
    assert "token" in response.json()
