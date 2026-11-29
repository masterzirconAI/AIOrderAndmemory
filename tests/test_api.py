from fastapi.testclient import TestClient

from mie.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_providers_endpoint():
    response = client.get("/api/v1/providers")
    assert response.status_code == 200
    assert any(item["provider_id"] == "local.rules" for item in response.json()["items"])
