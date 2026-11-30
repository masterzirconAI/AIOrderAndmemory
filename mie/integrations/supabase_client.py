from __future__ import annotations

import httpx

from mie.core.config import settings


class SupabaseAPIError(Exception):
    def __init__(self, status_code: int):
        self.status_code = status_code
        super().__init__(f"Supabase API returned HTTP {status_code}.")


class SupabaseGateway:
    """Supabase Auth and user-scoped PostgREST access.

    All database requests forward the caller's access token. Postgres RLS
    remains the authorization boundary. A service-role key is never used.
    """

    def __init__(self, project_url: str, publishable_key: str, timeout_seconds: int = 15):
        self._client = httpx.AsyncClient(
            base_url=project_url.rstrip("/"),
            headers={"apikey": publishable_key, "Accept": "application/json"},
            timeout=timeout_seconds,
        )

    async def _request(
        self,
        method: str,
        path: str,
        access_token: str,
        *,
        params: dict | None = None,
        json_body: dict | None = None,
        representation: bool = False,
    ):
        headers = {"Authorization": f"Bearer {access_token}"}
        if representation:
            headers["Prefer"] = "return=representation"
        response = await self._client.request(
            method,
            path,
            headers=headers,
            params=params,
            json=json_body,
        )
        if response.is_error:
            raise SupabaseAPIError(response.status_code)
        if response.status_code == 204 or not response.content:
            return []
        return response.json()

    async def get_user(self, access_token: str) -> dict | None:
        response = await self._client.get(
            "/auth/v1/user",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        if response.status_code in (401, 403):
            return None
        response.raise_for_status()

        user = response.json()
        user_id = user.get("id") if isinstance(user, dict) else None
        if not user_id:
            return None
        return {"id": user_id, "email": user.get("email")}

    async def list_tenants(self, access_token: str) -> list[dict]:
        return await self._request(
            "GET",
            "/rest/v1/mie_tenants",
            access_token,
            params={"select": "id,slug,display_name,created_at", "order": "created_at.asc"},
        )

    async def create_tenant(
        self, access_token: str, *, slug: str, display_name: str
    ) -> dict:
        rows = await self._request(
            "POST",
            "/rest/v1/mie_tenants",
            access_token,
            params={"select": "id,slug,display_name,created_at"},
            json_body={"slug": slug, "display_name": display_name},
            representation=True,
        )
        return rows[0] if rows else {}

    async def list_projects(self, access_token: str, *, tenant_id: str) -> list[dict]:
        return await self._request(
            "GET",
            "/rest/v1/mie_projects",
            access_token,
            params={
                "select": "id,tenant_id,name,description,status,created_at,updated_at",
                "tenant_id": f"eq.{tenant_id}",
                "order": "created_at.asc",
            },
        )

    async def create_project(
        self,
        access_token: str,
        *,
        tenant_id: str,
        name: str,
        description: str | None = None,
    ) -> dict:
        body = {"tenant_id": tenant_id, "name": name}
        if description is not None:
            body["description"] = description
        rows = await self._request(
            "POST",
            "/rest/v1/mie_projects",
            access_token,
            params={"select": "id,tenant_id,name,description,status,created_at,updated_at"},
            json_body=body,
            representation=True,
        )
        return rows[0] if rows else {}

    async def aclose(self) -> None:
        await self._client.aclose()


async def create_supabase_gateway() -> SupabaseGateway | None:
    project_url = (settings.supabase_url or "").strip()
    publishable_key = (
        settings.supabase_publishable_key.get_secret_value().strip()
        if settings.supabase_publishable_key is not None
        else ""
    )
    if not project_url and not publishable_key:
        return None
    if not project_url or not publishable_key:
        raise RuntimeError(
            "Configure both SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY, or leave both empty."
        )
    return SupabaseGateway(
        project_url=project_url,
        publishable_key=publishable_key,
        timeout_seconds=settings.supabase_request_timeout_seconds,
    )
