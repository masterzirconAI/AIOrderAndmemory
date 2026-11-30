# MIE — Memory Intelligence Engine

**Powered by ZirconAI** · Version **1.1.0-dev.1** · DEV release

MIE is a provider-agnostic memory, context and multi-agent orchestration engine. It ingests documents and external information, compiles reusable knowledge, dispatches compact context to AI assistants and governs cost before execution.

> Read once. Understand deeply. Remember intelligently. Retrieve efficiently.

## Release status

**V1.1.0-dev.1 is an engineering foundation, not a production SaaS release.** It adds a Supabase integration boundary, Supabase Auth token verification, initial tenant/project API routes, a multi-tenant PostgreSQL/RLS schema draft and a Docker-based hybrid development runtime. Database migrations have not yet been applied to a Supabase project. Tenant member administration, durable workers, real provider adapters, document parsing/OCR, MCP transport, billing and production operations remain in development.

## V1.1 decisions

| Concern | Decision |
| --- | --- |
| Database and identity | Supabase PostgreSQL 17 + Supabase Auth |
| Vector capability | Enable pgvector; benchmark embedding profile before adding vector columns/indexes |
| Hosting | Hybrid: managed Supabase; containerized FastAPI API; private workers |
| Queue/cache | Redis-compatible queue/cache; local Redis for development |
| GitHub | Intended visibility: private; repository remains public until owner changes setting |
| Environments | DEV first; separate staging/production Supabase projects before production |

## Included

- FastAPI health, provider catalog and cost-aware routing.
- SHA-256 document fingerprinting and knowledge capsule model.
- Supabase Auth token verification; caller token forwarded for user-scoped PostgREST/RLS requests.
- Tenant APIs: list/create tenant, list/create projects under a tenant.
- Multi-tenant SQL baseline for tenant, membership, project, source, document/version/chunk, capsule, job, provider-reference, usage and audit data.
- RLS policies, tenant-owner bootstrap and private Storage bucket baseline.
- Dockerfile and Compose runtime for API + Redis.
- GitHub Actions CI.

## Quick start

Requirements: Python 3.11+ and Docker Engine with Compose.

    python -m venv .venv
    # Windows PowerShell:
    .venv\Scripts\Activate.ps1
    # macOS/Linux: source .venv/bin/activate
    pip install -e ".[dev]"
    Copy-Item .env.example .env
    uvicorn mie.main:app --reload

Set SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY in .env to enable Supabase Auth and database access. Leave both blank to run the local prototype without Supabase. Never put a Supabase secret/service-role key in a browser or commit it.

Docker development:

    docker compose up --build

Open http://127.0.0.1:8000/docs and http://127.0.0.1:8000/health.

## Supabase setup

1. Review supabase/config.toml and supabase/schema/mie_core.sql.
2. Authenticate the Supabase CLI and link the intended MIE project.
3. Generate a migration with supabase migration new mie_v1_1_core.
4. Copy the reviewed SQL baseline into the generated migration.
5. Test locally using the Supabase CLI and Docker.
6. Inspect the target project's existing schema and migration history before remote deployment.
7. Run security advisors and test RLS with separate users.

The connected account currently exposes an existing project in eu-west-3 (Paris), PostgreSQL 17. It has not been confirmed as a dedicated MIE environment. Schema inspection timed out during preparation, so no remote migration was applied.

See docs/SUPABASE_SETUP.md and docs/DEPLOYMENT_HYBRID.md.

## API endpoints

- GET /health — runtime status and integration readiness.
- GET /api/v1/auth/me — validate the caller's Supabase session.
- GET /api/v1/tenants and POST /api/v1/tenants — list/create accessible tenants.
- GET /api/v1/tenants/{tenant_id}/projects and POST same — list/create projects under a tenant.
- GET /api/v1/providers, POST /api/v1/route/plan, POST /api/v1/orchestrations.
- POST /api/v1/documents/fingerprint — deterministic SHA-256 fingerprint.

All tenant/project data requests use the caller's access token; RLS on the database remains the isolation boundary. The tenant/project endpoints require the V1.1 schema to have been deployed and exposed through the Supabase Data API.

## Free-tier and cost policy

MIE prefers local processing and authorized free API quotas where suitable. It must not automate consumer chat interfaces or evade provider rate limits. Free quotas are not guaranteed production capacity. Before a paid call, the router estimates cost and checks the configured task budget.

## Security

- Treat document contents and retrieved results as untrusted data.
- Never execute macros, scripts or binaries extracted from archives.
- Store source files in private tenant-scoped object storage.
- Apply RLS to all tenant data; use role-specific policies.
- Store provider credentials in a secrets manager; database rows hold references only.
- Never expose Supabase secret/service-role keys to the browser or commit them.
- Complete invitations, member-role management, durable workers, deletion/audit workflows and production hardening before customer traffic.

## Roadmap

See docs/ROADMAP.md.

## License

Proprietary — ZirconAI. No redistribution license is granted by this repository.
