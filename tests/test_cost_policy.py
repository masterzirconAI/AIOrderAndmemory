from mie.core.models import ExecutionMode
from mie.cost.policy import CostPolicy
from mie.providers.models import Provider


def test_eco_prefers_local_provider():
    providers = [
        Provider(provider_id="paid", display_name="Paid", capabilities={"summary"},
                 input_cost_per_million_tokens_eur=1),
        Provider(provider_id="local", display_name="Local", capabilities={"summary"}, is_local=True),
    ]
    decision = CostPolicy().select(
        providers, capability="summary", input_tokens=1000, output_tokens=500,
        max_cost_eur=1, mode=ExecutionMode.ECO, allow_paid=True,
    )
    assert decision.provider is not None
    assert decision.provider.provider_id == "local"


def test_paid_provider_respects_hard_budget():
    providers = [Provider(
        provider_id="paid", display_name="Paid", capabilities={"summary"},
        input_cost_per_million_tokens_eur=10, output_cost_per_million_tokens_eur=10,
    )]
    decision = CostPolicy().select(
        providers, capability="summary", input_tokens=100_000, output_tokens=100_000,
        max_cost_eur=0.01, mode=ExecutionMode.BALANCED, allow_paid=True,
    )
    assert decision.provider is None
