from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_root():

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "CloudGuard"


def test_health():

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_liveness():

    response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.json()["status"] == "alive"


def test_readiness():

    response = client.get("/api/v1/health/ready")

    assert response.status_code == 200
    assert response.json()["database"] == "connected"
