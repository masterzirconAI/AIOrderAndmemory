from fastapi.testclient import TestClient

from mie.main import app

client = TestClient(app)


def test_auth_me_requires_bearer_token():
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_health_reports_optional_integrations():
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["deployment_mode"] == "hybrid"
