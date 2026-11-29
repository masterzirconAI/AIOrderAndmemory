from mie.core.models import KnowledgeCapsule


class InMemoryKnowledgeStore:
    """Prototype store. Tenant/project keys are explicit to avoid global mixing."""

    def __init__(self) -> None:
        self._capsules: dict[tuple[str, str], list[KnowledgeCapsule]] = {}

    def add(self, capsule: KnowledgeCapsule) -> None:
        key = (capsule.tenant_id, capsule.project_id)
        self._capsules.setdefault(key, []).append(capsule)

    def list_for_project(self, tenant_id: str, project_id: str) -> list[KnowledgeCapsule]:
        return list(self._capsules.get((tenant_id, project_id), []))


knowledge_store = InMemoryKnowledgeStore()
