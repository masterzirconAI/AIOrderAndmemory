from pydantic import BaseModel, Field


class Provider(BaseModel):
    provider_id: str
    display_name: str
    kind: str = "llm"
    capabilities: set[str] = Field(default_factory=set)
    enabled: bool = True
    is_local: bool = False
    free_tier: bool = False
    commercial_use_allowed: bool = False
    input_cost_per_million_tokens_eur: float = 0.0
    output_cost_per_million_tokens_eur: float = 0.0
    max_input_tokens: int = 8_000
    requests_per_minute: int | None = None
    notes: str | None = None

    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        return (
            input_tokens * self.input_cost_per_million_tokens_eur
            + output_tokens * self.output_cost_per_million_tokens_eur
        ) / 1_000_000
