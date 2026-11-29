# MIE V1.1 — Architecture and deployment baseline

## Decisions

1. One provider-agnostic MIE core; assistants are clients, not orchestrators.
2. Supabase PostgreSQL is the first persistence and identity service.
3. FastAPI and workers run as containers in a private hybrid runtime.
4. Redis is a queue/cache tier, not durable system-of-record storage.
5. Original files live in a private Supabase Storage bucket or later an S3-compatible private store.
6. Tenant ownership is enforced by PostgreSQL RLS, not frontend filters.
7. Provider credentials are held outside PostgreSQL; MIE stores references and policy metadata.
8. No paid provider call without budget check and explicit paid-provider enablement.

## Logical architecture

```text
AI assistants / apps / MCP clients
             |
       MIE API Gateway
       (FastAPI containers)
             |
    Auth verification (Supabase)
             |
      Tenant authorization / RLS
             |
      Supabase PostgreSQL 17
       |         |          |
    Storage   pgvector   Audit/Usage
             |
       Redis queue/cache
             |
       Private worker pool
    (local / on-prem / cloud)
             |
   Parsers / OCR / AI providers
             |
      Knowledge Aggregator
             |
       Capsule / Memory Store
```

## Request flow

1. Client supplies a Supabase access token as Bearer token.
2. API verifies token via Supabase Auth /user; it does not trust locally decoded JWT claims.
3. Tenant/project membership is checked by RLS on each data operation.
4. Long-running ingestion is persisted as a job before a worker receives it.
5. Workers fetch source content from private storage, parse in isolation and persist evidence-backed outputs.
6. Aggregator deduplicates/reconciles capsules before committing.
7. Usage and cost events are recorded against tenant and task IDs.

## Initial database model

- mie_tenants, mie_tenant_members
- mie_projects, mie_sources
- mie_documents, mie_document_versions, mie_document_chunks
- mie_knowledge_capsules, mie_jobs
- mie_provider_connections (credential references only)
- mie_usage_events, mie_audit_events

All tenant-owned records carry tenant_id. pgvector is enabled, but the baseline deliberately does not hard-code an embedding dimension. An embedding profile must be selected and benchmarked before vector columns and ANN indexes are added.

## Current implementation boundaries

- Supabase Auth token verification is implemented.
- Tenant schema and RLS baseline are prepared, not deployed remotely.
- Tenant-scoped CRUD and durable job enqueue/worker execution are not implemented yet.
- Compose starts API + Redis for development; no production job consumer is included yet.
- The known Supabase project in eu-west-3 remains unconfirmed as the MIE DEV target.

## Hybrid deployment

- Managed cloud: PostgreSQL, Auth and private object storage.
- Private runtime: API containers behind TLS/reverse proxy; Redis and workers isolated from public ingress.
- Local/on-prem workers may process sensitive or high-volume extractions subject to worker identity and source permissions.
- Do not expose Redis or PostgreSQL directly to the public internet.
