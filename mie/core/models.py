from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ExecutionMode(StrEnum):
    ECO = "eco"
    BALANCED = "balanced"
    PREMIUM = "premium"


class TaskStatus(StrEnum):
    PLANNED = "planned"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    SKIPPED = "skipped"


class SourceRef(BaseModel):
    source_id: str
    source_name: str
    version: str | None = None
    location: str | None = None
    content_hash: str | None = None


class KnowledgeCapsule(BaseModel):
    capsule_id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str
    project_id: str
    topic: str
    facts: list[str] = Field(default_factory=list)
    entities: list[str] = Field(default_factory=list)
    relations: list[dict[str, Any]] = Field(default_factory=list)
    sources: list[SourceRef] = Field(default_factory=list)
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    created_at: datetime = Field(default_factory=utc_now)
    schema_version: str = "1.0"


class TaskRequest(BaseModel):
    task_type: str = Field(min_length=2, max_length=80)
    prompt: str = Field(min_length=1, max_length=20_000)
    tenant_id: str = Field(min_length=1, max_length=120)
    project_id: str = Field(min_length=1, max_length=120)
    mode: ExecutionMode = ExecutionMode.ECO
    estimated_input_tokens: int = Field(default=500, ge=0)
    estimated_output_tokens: int = Field(default=300, ge=0)
    max_cost_eur: float = Field(default=0.25, ge=0)
    max_parallel_agents: int = Field(default=2, ge=1, le=32)


class TaskResult(BaseModel):
    task_id: str
    status: TaskStatus
    provider_id: str | None = None
    output: str | None = None
    estimated_cost_eur: float = 0.0
    error: str | None = None


class OrchestrationResponse(BaseModel):
    orchestration_id: str = Field(default_factory=lambda: str(uuid4()))
    status: TaskStatus
    results: list[TaskResult]
    total_estimated_cost_eur: float
    selected_providers: list[str]
