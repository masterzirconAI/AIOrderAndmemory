from fastapi.testclient import TestClient
from pydantic import SecretStr

from mie.core.config import Settings
from mie.main import app

client = TestClient(app)


class FakeSupabaseGateway:
    def __init__(self):
        self.calls = []

    async def get_user(self, access_token: str):
        self.calls.append(("get_user", access_token))
        if access_token == "invalid-token":
            return None
        return {"id": "user-123", "email": "user@example.test"}

    async def list_tenants(self, access_token: str):
        self.calls.append(("list_tenants", access_token))
        return [{"id": "tenant-1", "slug": "zirconai", "display_name": "ZirconAI"}]

    async def create_tenant(self, access_token: str, *, slug: str, display_name: str):
        self.calls.append(("create_tenant", access_token, slug, display_name))
        return {"id": "tenant-2", "slug": slug, "display_name": display_name}

    async def list_projects(self, access_token: str, *, tenant_id: str):
        self.calls.append(("list_projects", access_token, tenant_id))
        return [{"id": "project-1", "tenant_id": tenant_id, "name": "MIE"}]

    async def create_project(
        self, access_token: str, *, tenant_id: str, name: str, description: str | None = None
    ):
        self.calls.append(("create_project", access_token, tenant_id, name, description))
        return {"id": "project-2", "tenant_id": tenant_id, "name": name, "description": description}


def test_auth_me_requires_bearer_token():
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_invalid_supabase_access_token_is_rejected():
    with TestClient(app) as test_client:
        test_client.app.state.supabase_gateway = FakeSupabaseGateway()
        response = test_client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid-token"},
        )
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


def test_tenant_and_project_routes_forward_the_supabase_user_token():
    with TestClient(app) as test_client:
        gateway = FakeSupabaseGateway()
        test_client.app.state.supabase_gateway = gateway
        headers = {"Authorization": "Bearer test-user-token"}

        tenants = test_client.get("/api/v1/tenants", headers=headers)
        assert tenants.status_code == 200
        assert tenants.json()["items"][0]["slug"] == "zirconai"

        created_tenant = test_client.post(
            "/api/v1/tenants",
            headers=headers,
            json={"slug": "new-tenant", "display_name": "New tenant"},
        )
        assert created_tenant.status_code == 201
        assert created_tenant.json()["id"] == "tenant-2"

        tenant_id = "00000000-0000-0000-0000-000000000001"
        projects = test_client.get(
            f"/api/v1/tenants/{tenant_id}/projects",
            headers=headers,
        )
        assert projects.status_code == 200
        assert projects.json()["items"][0]["tenant_id"] == tenant_id

        created_project = test_client.post(
            f"/api/v1/tenants/{tenant_id}/projects",
            headers=headers,
            json={"name": "MIE V1.1", "description": "Initial project"},
        )
        assert created_project.status_code == 201
        assert created_project.json()["name"] == "MIE V1.1"

        assert all(call[1] == "test-user-token" for call in gateway.calls)
