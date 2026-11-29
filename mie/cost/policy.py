from dataclasses import dataclass

from mie.core.models import ExecutionMode
from mie.providers.models import Provider


@dataclass(frozen=True)
class RoutingDecision:
    provider: Provider | None
    estimated_cost_eur: float
    reason: str


class BudgetExceededError(ValueError):
    pass


class CostPolicy:
    """Select eligible providers without silently exceeding the task budget."""

    def select(
        self,
        providers: list[Provider],
        *,
        capability: str,
        input_tokens: int,
        output_tokens: int,
        max_cost_eur: float,
        mode: ExecutionMode,
        allow_paid: bool,
    ) -> RoutingDecision:
        candidates = [
            p for p in providers
            if p.enabled
            and capability in p.capabilities
            and (p.is_local or (p.free_tier and p.commercial_use_allowed) or allow_paid)
        ]
        if mode == ExecutionMode.ECO:
            candidates.sort(key=lambda p: (not p.is_local, not p.free_tier, p.estimate_cost(input_tokens, output_tokens)))
        elif mode == ExecutionMode.BALANCED:
            candidates.sort(key=lambda p: (p.estimate_cost(input_tokens, output_tokens), not p.is_local))
        else:
            candidates.sort(key=lambda p: (not ("reasoning" in p.capabilities), p.estimate_cost(input_tokens, output_tokens)))

        for provider in candidates:
            cost = provider.estimate_cost(input_tokens, output_tokens)
            if cost <= max_cost_eur:
                return RoutingDecision(provider, cost, "Selected within budget using configured policy.")
        if not candidates:
            return RoutingDecision(None, 0.0, "No enabled, compliant provider supports this capability.")
        return RoutingDecision(None, 0.0, "No eligible provider fits the configured budget.")
