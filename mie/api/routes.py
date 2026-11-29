from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from mie.auth.dependencies import get_current_user
from mie.core.models import TaskRequest
from mie.documents.fingerprint import content_sha256
from mie.orchestrator.engine import engine
from mie.providers.registry import registry

router = APIRouter()


class FingerprintRequest(BaseModel):
    content: str = Field(max_length=2_000_000)


@router.get("/providers")
async def list_providers():
    return {"items": [provider.model_dump() for provider in registry.list()]}


@router.get("/auth/me")
async def auth_me(current_user: Annotated[dict, Depends(get_current_user)]):
    return current_user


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
