from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_extract_requires_api_key():
    resp = client.post("/api/v1/extract", files={"file": ("test.txt", b"hello", "text/plain")})
    assert resp.status_code == 422  # missing required header
