import asyncio
from uuid import uuid4

from mie.core.models import (
    OrchestrationResponse,
    TaskRequest,
    TaskResult,
    TaskStatus,
)
from mie.cost.policy import CostPolicy
from mie.providers.registry import registry


class OrchestrationEngine:
    """Bounded async orchestration skeleton. Real provider adapters plug in later."""

    def __init__(self, max_parallel_agents: int = 8) -> None:
        self._global_limit = asyncio.Semaphore(max_parallel_agents)
        self._cost_policy = CostPolicy()

    async def plan(self, request: TaskRequest, *, allow_paid: bool = False) -> dict:
        capability = self._capability_for(request.task_type)
        decision = self._cost_policy.select(
            registry.eligible(capability),
            capability=capability,
            input_tokens=request.estimated_input_tokens,
            output_tokens=request.estimated_output_tokens,
            max_cost_eur=request.max_cost_eur,
            mode=request.mode,
            allow_paid=allow_paid,
        )
        return {
            "task_type": request.task_type,
            "capability": capability,
            "provider_id": decision.provider.provider_id if decision.provider else None,
            "estimated_cost_eur": decision.estimated_cost_eur,
            "reason": decision.reason,
            "within_budget": decision.provider is not None,
        }

    async def execute(
        self, request: TaskRequest, *, allow_paid: bool = False
    ) -> OrchestrationResponse:
        plan = await self.plan(request, allow_paid=allow_paid)
        task_id = str(uuid4())
        if not plan["within_budget"]:
            return OrchestrationResponse(
                status=TaskStatus.SKIPPED,
                results=[
                    TaskResult(
                        task_id=task_id,
                        status=TaskStatus.SKIPPED,
                        error=plan["reason"],
                    )
                ],
                total_estimated_cost_eur=0.0,
                selected_providers=[],
            )

        async with self._global_limit:
            # Only deterministic local capabilities execute in this prototype.
            # External LLM adapters are not reported as successful before implementation.
            if plan["provider_id"] != "local.rules":
                return OrchestrationResponse(
                    status=TaskStatus.SKIPPED,
                    results=[
                        TaskResult(
                            task_id=task_id,
                            status=TaskStatus.SKIPPED,
                            error="Provider adapter is not implemented yet.",
                        )
                    ],
                    total_estimated_cost_eur=0.0,
                    selected_providers=[plan["provider_id"]],
                )

            output = self._run_local_rule(request)
            return OrchestrationResponse(
                status=TaskStatus.SUCCEEDED,
                results=[
                    TaskResult(
                        task_id=task_id,
                        status=TaskStatus.SUCCEEDED,
                        provider_id="local.rules",
                        output=output,
                        estimated_cost_eur=0.0,
                    )
                ],
                total_estimated_cost_eur=0.0,
                selected_providers=["local.rules"],
            )

    @staticmethod
    def _capability_for(task_type: str) -> str:
        mapping = {
            "classification": "classification",
            "deduplication": "deduplication",
            "metadata_extraction": "metadata_extraction",
        }
        return mapping.get(task_type, "reasoning")

    @staticmethod
    def _run_local_rule(request: TaskRequest) -> str:
        if request.task_type == "deduplication":
            return "Deduplication task accepted by deterministic local engine."
        if request.task_type == "metadata_extraction":
            return "Metadata extraction task accepted; parser adapter is the next milestone."
        if request.task_type == "classification":
            return "Classification task accepted by deterministic local rules engine."
        return ""


engine = OrchestrationEngine()
