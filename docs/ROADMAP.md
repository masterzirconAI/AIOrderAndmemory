# MIE Engineering Roadmap

## V1.0 — Prototype foundation (completed on DEV)
- FastAPI, provider registry, cost-aware planning, local task execution, capsule model, SHA-256 fingerprint and initial CI.

## V1.1 — Supabase + hybrid deployment foundation (in progress)

**Decisions**
- Supabase PostgreSQL 17 and Supabase Auth in the EU.
- Hybrid runtime: managed database/Auth/storage; API and workers as containers in a private runtime.
- Redis-compatible queue/cache; local Redis for development.
- GitHub repository intended to be private.

**Prepared**
- Supabase Auth gateway verifies caller access tokens using Auth /user.
- Environment-based Supabase config; no service-role key in application configuration.
- Tenant schema and RLS baseline: tenant, membership, project, source, document, version, chunk, capsule, job, provider-reference, usage and audit tables.
- Owner bootstrap trigger and private Storage bucket/path policies.
- Dockerfile, Compose API + Redis, setup/security/deployment runbooks.

**V1.1 exit criteria**
- Confirm dedicated Supabase DEV project; inspect current schema/migrations.
- Generate migration with Supabase CLI; run locally, review advisors, deploy to DEV.
- Implement tenant-scoped repositories/CRUD and two-user, two-tenant isolation tests.
- Implement secure invitations and role management.
- Implement durable worker, leases, retries, idempotency and authenticated worker API.
- Implement private storage upload/download, signed URLs and deletion workflows.
- Change GitHub visibility to private and protect DEV/main.

## V1.2 — Provider adapters and cost intelligence
- Common provider contract, API key/BYOK support, free-tier quota monitor, timeouts, retries, circuit breaker, idempotency and provider policy metadata.
- Secret-manager references and rotation.

## V1.3 — Document intelligence
- Safe MIME inspection, PDF and Office parsers, archive controls, OCR, logical segmentation, IKR and incremental change detection.

## V1.4 — Multi-agent execution
- Distributed queue, adaptive task sizing, worker pools, checkpoints, shared working memory, aggregation and contradiction tracking.

## V1.5 — Memory and context
- Hybrid retrieval, embedding profile selection, vector index, capsule lifecycle and token-budgeted context packaging.

## V1.6 — MCP and external assistants
- MCP server, REST API, platform integration tests and permission model.

## V1.7 — Commercial readiness
- Entitlements, credit ledger, BYOK/managed billing, metering, dashboards, compliance review, backups, SLOs and penetration testing.
