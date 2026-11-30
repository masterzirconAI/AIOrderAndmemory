from dataclasses import dataclass
from typing import Annotated

import httpx
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

security = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class AuthenticatedUser:
    user_id: str
    email: str | None
    access_token: str


async def get_current_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
) -> AuthenticatedUser:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="A valid Bearer access token is required.")

    gateway = getattr(request.app.state, "supabase_gateway", None)
    if gateway is None:
        raise HTTPException(status_code=503, detail="Supabase Auth is not configured.")

    try:
        user = await gateway.get_user(credentials.credentials)
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail="Supabase Auth is temporarily unavailable.") from exc

    if user is None:
        raise HTTPException(status_code=401, detail="The access token is invalid or expired.")
    return AuthenticatedUser(
        user_id=user["id"],
        email=user.get("email"),
        access_token=credentials.credentials,
    )
