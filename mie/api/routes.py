from typing import Annotated
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from mie.auth.dependencies import AuthenticatedUser, get_current_user
from mie.core.models import TaskRequest
from mie.documents.fingerprint import content_sha256
from mie.integrations.supabase_client import SupabaseAPIError
from mie.orchestrator.engine import engine
from mie.providers.registry import registry

router = APIRouter()


class FingerprintRequest(BaseModel):
    content: str = Field(max_length=2_000_000)


class TenantCreateRequest(BaseModel):
    slug: str = Field(min_length=3, max_length=63, pattern=r"^[a-z0-9][a-z0-9-]*[a-z0-9]$")
    display_name: str = Field(min_length=1, max_length=160)


class ProjectCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=4000)


def _get_supabase_gateway(request: Request):
    gateway = getattr(request.app.state, "supabase_gateway", None)
    if gateway is None:
        raise HTTPException(status_code=503, detail="Supabase is not configured.")
    return gateway


def _raise_supabase_error(exc: SupabaseAPIError) -> None:
    if exc.status_code in (401, 403):
        raise HTTPException(status_code=403, detail="Supabase rejected this operation.") from exc
    if exc.status_code == 404:
        raise HTTPException(
            status_code=503,
            detail="MIE database schema is not deployed or exposed through the Supabase Data API.",
        ) from exc
    if exc.status_code == 409:
        raise HTTPException(status_code=409, detail="The requested resource already exists.") from exc
    if exc.status_code == 400 or exc.status_code == 422:
        raise HTTPException(status_code=422, detail="Supabase rejected the supplied data.") from exc
    raise HTTPException(status_code=503, detail="Supabase database is temporarily unavailable.") from exc


@router.get("/providers")
async def list_providers():
    return {"items": [provider.model_dump() for provider in registry.list()]}


@router.get("/auth/me")
async def auth_me(current_user: Annotated[AuthenticatedUser, Depends(get_current_user)]):
    return {"id": current_user.user_id, "email": current_user.email}


@router.get("/tenants")
async def list_tenants(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
):
    gateway = _get_supabase_gateway(request)
    try:
        return {"items": await gateway.list_tenants(current_user.access_token)}
    except SupabaseAPIError as exc:
        _raise_supabase_error(exc)
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail="Supabase database is unavailable.") from exc


@router.post("/tenants", status_code=201)
async def create_tenant(
    payload: TenantCreateRequest,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
):
    gateway = _get_supabase_gateway(request)
    try:
        return await gateway.create_tenant(
            current_user.access_token,
            slug=payload.slug,
            display_name=payload.display_name,
        )
    except SupabaseAPIError as exc:
        _raise_supabase_error(exc)
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail="Supabase database is unavailable.") from exc


@router.get("/tenants/{tenant_id}/projects")
async def list_projects(
    tenant_id: UUID,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
):
    gateway = _get_supabase_gateway(request)
    try:
        return {
            "items": await gateway.list_projects(
                current_user.access_token,
                tenant_id=str(tenant_id),
            )
        }
    except SupabaseAPIError as exc:
        _raise_supabase_error(exc)
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail="Supabase database is unavailable.") from exc


@router.post("/tenants/{tenant_id}/projects", status_code=201)
async def create_project(
    tenant_id: UUID,
    payload: ProjectCreateRequest,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
):
    gateway = _get_supabase_gateway(request)
    try:
        return await gateway.create_project(
            current_user.access_token,
            tenant_id=str(tenant_id),
            name=payload.name,
            description=payload.description,
        )
    except SupabaseAPIError as exc:
        _raise_supabase_error(exc)
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail="Supabase database is unavailable.") from exc


@router.post("/route/plan")
async def route_plan(request: TaskRequest):
    return await engine.plan(request)


@router.post("/orchestrations")
async def create_orchestration(request: TaskRequest):
    try:
        return await engine.execute(request)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Orchestration failed.") from exc


@router.post("/documents/fingerprint")
async def fingerprint_document(request: FingerprintRequest):
    raw = request.content.encode("utf-8")
    return {"sha256": content_sha256(raw), "bytes": len(raw)}
