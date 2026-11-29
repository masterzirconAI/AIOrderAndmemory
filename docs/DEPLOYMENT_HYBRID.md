# MIE hybrid deployment V1.1

## Responsibility split

| Component | Target | Exposure |
| --- | --- | --- |
| PostgreSQL 17 + Auth | Supabase EU project | Managed endpoints only |
| Original files | Supabase private Storage bucket | Private/signed access only |
| FastAPI | Container host/private cloud runtime | HTTPS through reverse proxy |
| Redis | Private container/network | No public ingress |
| Extraction/OCR workers | Private on-prem/cloud pool | Outbound only where possible |
| Provider adapters | API or isolated worker | Egress allow-list and per-task budget |

## Local development

```bash
cp .env.example .env
docker compose up --build
```

On Windows PowerShell, use Copy-Item .env.example .env.

Compose runs API and Redis. It is a development stack; it does not launch a production job consumer. Worker scheduling, leases and retries remain V1.1 work.

## Cloud runtime requirements

- Run at least two API replicas behind a TLS reverse proxy for production availability.
- Configure readiness/liveness probes against /health.
- Inject environment values through the hosting platform's secret manager.
- Keep Redis private; require authentication/TLS when crossing trust boundaries.
- Use a Supabase connection strategy appropriate to the host; avoid exhausting database connections.
- Isolate workers; define CPU/memory/temp-disk/archive limits and concurrency per workload.
- Use structured logs with tenant/request/job IDs; redact tokens and document content.
- Configure backups, restore drills, alerts, retention and deletion workflows before production.

## Local/on-prem worker security

- Authenticate workers with short-lived workload identity or signed service credential.
- Pull only jobs the worker is authorized to process.
- Download approved source objects using short-lived signed URLs.
- Process documents in isolated working directories/containers with CPU, memory, file-count, recursion and decompressed-size limits.
- Never execute macros, scripts or binaries extracted from archives.
- Return artifacts/provenance through authenticated API calls.
- Apply outbound allow-lists; never place provider credentials inside source documents or job payloads.

TLS/domain/DNS, managed secrets, scaling, worker binaries, observability, restore drills, security testing and tenant CRUD are still required before production traffic.
