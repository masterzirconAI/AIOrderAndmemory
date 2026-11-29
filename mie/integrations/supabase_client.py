from __future__ import annotations

import httpx

from mie.core.config import settings


class SupabaseGateway:
    """Minimal Supabase Auth gateway using a publishable key and user JWTs.

    User-scoped database operations must forward the caller's access token so
    Postgres RLS evaluates the end-user identity. A privileged service-role
    key is intentionally not used by this gateway.
    """

    def __init__(self, project_url: str, publishable_key: str, timeout_seconds: int = 15):
        self._client = httpx.AsyncClient(
            base_url=project_url.rstrip("/"),
            headers={"apikey": publishable_key, "Accept": "application/json"},
            timeout=timeout_seconds,
        )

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

        # Authorization roles must come from database membership records,
        # not user-editable user_metadata fields.
        return {"id": user_id, "email": user.get("email")}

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
