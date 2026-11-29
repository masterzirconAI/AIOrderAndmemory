from __future__ import annotations

import httpx

from mie.core.config import settings


class SupabaseGateway:
    """Minimal Supabase Auth/Data API gateway using a publishable key and user JWTs.

    User-scoped requests must forward the caller's access token so Postgres RLS
    evaluates the end-user identity. A privileged secret/service-role key is
    intentionally not used by this gateway.
    """

    def __init__(self, project_url: str, publishable_key: str, timeout_seconds: int = 15):
        self._client = httpx.AsyncClient(
            base_url=f"{project_url.rstrip('/')}/auth/v1",
            headers={"apikey": publishable_key, "Accept": "application/json"},
            timeout=timeout_seconds,
        )

    async def get_user(self, access_token: str) -> dict | None:
        response = await self._client.get(
            "/user",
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
    if not settings.supabase_url and not settings.supabase_publishable_key:
        return None
    if not settings.supabase_url or not settings.supabase_publishable_key:
        raise RuntimeError(
            "Configure both SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY, or leave both empty."
        )
    return SupabaseGateway(
        project_url=settings.supabase_url,
        publishable_key=settings.supabase_publishable_key.get_secret_value(),
        timeout_seconds=settings.supabase_request_timeout_seconds,
    )
