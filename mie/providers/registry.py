from __future__ import annotations

from mie.providers.models import Provider


class ProviderRegistry:
    """In-memory registry for the prototype; replace with persistent configuration later."""

    def __init__(self) -> None:
        self._providers: dict[str, Provider] = {}

    def register(self, provider: Provider) -> None:
        self._providers[provider.provider_id] = provider

    def list(self) -> list[Provider]:
        return list(self._providers.values())

    def get(self, provider_id: str) -> Provider | None:
        return self._providers.get(provider_id)

    def eligible(self, capability: str) -> list[Provider]:
        return [
            provider for provider in self._providers.values()
            if provider.enabled and capability in provider.capabilities
        ]


registry = ProviderRegistry()
registry.register(
    Provider(
        provider_id="local.rules",
        display_name="Local rules engine",
        kind="local",
        capabilities={"classification", "deduplication", "metadata_extraction"},
        is_local=True,
        free_tier=True,
        commercial_use_allowed=True,
        notes="Deterministic local operations; no LLM/API call.",
    )
)
registry.register(
    Provider(
        provider_id="local.model.placeholder",
        display_name="Local model adapter (not configured)",
        kind="local",
        capabilities={"summarization", "extraction", "reasoning"},
        is_local=True,
        free_tier=True,
        commercial_use_allowed=True,
        enabled=False,
        notes="Enable only after a local model runtime is configured and evaluated.",
    )
)
