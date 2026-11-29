# MIE V1 — Architecture baseline

## Principles

1. One provider-agnostic core; external platforms are clients, not orchestrators.
2. Local deterministic work before model calls when it can solve the task.
3. No paid call without a budget check and explicit paid-provider enablement.
4. Knowledge is project-scoped and carries provenance.
5. Content fingerprints enable incremental processing and cache identity.
6. Provider quotas and free-tier eligibility are dynamic metadata, not hard-coded promises.

## Current execution path

HTTP API -> TaskRequest validation -> CostPolicy -> ProviderRegistry -> bounded OrchestrationEngine -> structured TaskResult.

Only deterministic local operations are executable in this prototype. External provider adapters are intentionally not stubbed as successful.

## Next engineering increments

- PostgreSQL persistence and tenant/project authorization.
- Provider adapter protocol, API key/BYOK support, timeout, retry, idempotency and quota state.
- Document ingestion: MIME detection, safe archive traversal, PDF/Office parsers and OCR.
- Semantic compiler: normalized IKR and evidence-backed knowledge capsules.
- Distributed scheduler: queues, task leases, checkpoints and adaptive concurrency.
- Memory retrieval: PostgreSQL, vector search and provenance filters.
- MCP server for ingest/search/context/version/budget tools.
- Billing: entitlements, usage ledger, credits and explicit BYOK/managed provider modes.
- Security: authentication, tenant isolation, encryption, audit, PII policy and deletion workflows.
