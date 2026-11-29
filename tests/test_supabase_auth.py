from fastapi.testclient import TestClient
from pydantic import SecretStr

from mie.core.config import Settings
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
    assert payload["version"] == "1.1.0.dev1"
    assert payload["deployment_mode"] == "hybrid"


def test_empty_supabase_key_is_not_a_configured_integration():
    config = Settings(
        supabase_url="https://example.supabase.co",
        supabase_publishable_key=SecretStr(""),
    )
    assert config.supabase_configured is False
