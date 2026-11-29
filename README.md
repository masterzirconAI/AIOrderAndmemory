# MIE — Memory Intelligence Engine

**Powered by ZirconAI** · Version **1.1.0-dev.1** · DEV release

MIE is a provider-agnostic memory, context and multi-agent orchestration engine. It ingests documents and external information, compiles reusable knowledge, dispatches compact context to AI assistants and governs cost before execution.

> Read once. Understand deeply. Remember intelligently. Retrieve efficiently.

## Release status

**V1.1.0-dev.1 is an engineering foundation, not a production SaaS release.** It adds the first Supabase integration boundary, Supabase Auth token verification, a multi-tenant PostgreSQL/RLS schema draft and a Docker-based hybrid development runtime. Database migrations have not yet been applied to the connected Supabase project. Tenant-scoped CRUD, durable worker execution, real provider adapters, document parsing/OCR, MCP transport, billing and production operations remain in development.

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

- FastAPI service, provider registry and cost-aware routing.
- SHA-256 document fingerprinting and knowledge capsule model.
- Supabase Auth /user token verification using a publishable key and caller Bearer token.
- Multi-tenant SQL baseline: tenants, memberships, projects, sources, documents, versions, chunks, capsules, jobs, provider references, usage and audit events.
- RLS policies, tenant-owner bootstrap and private Storage bucket baseline.
- Dockerfile and Compose runtime for API + Redis.
- GitHub Actions CI.

## Quick start

Requirements: Python 3.11+ and Docker Engine with Compose.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
Copy-Item .env.example .env
uvicorn mie.main:app --reload
```

Set SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY in .env to enable Supabase Auth verification. Never put a Supabase secret/service-role key in a browser or commit it.

Docker development:

```bash
docker compose up --build
```

Open http://127.0.0.1:8000/docs and http://127.0.0.1:8000/health.

## Supabase setup

1. Review supabase/config.toml and supabase/schema/mie_core.sql.
2. Authenticate the Supabase CLI and link the intended MIE project.
3. Generate the migration with supabase migration new mie_v1_1_core.
4. Copy the reviewed SQL baseline into the generated migration.
5. Test locally using the Supabase CLI and Docker.
6. Inspect the target project's existing schema and migration history before remote deployment.
7. Run security advisors and test RLS with separate users.

The connected account currently exposes a pre-existing project in eu-west-3 (Paris), PostgreSQL 17. It has not yet been confirmed as a dedicated MIE environment. Schema inspection timed out during preparation, so no remote migration was applied.

See docs/SUPABASE_SETUP.md and docs/DEPLOYMENT_HYBRID.md.

## Free-tier and cost policy

MIE prefers local processing and authorized free API quotas where suitable. It must not automate consumer chat interfaces or evade provider rate limits. Free quotas are not guaranteed production capacity. Before a paid call, the router estimates cost and checks the configured task budget.

## Security

- Treat document contents and retrieved results as untrusted data.
- Never execute macros, scripts or binaries extracted from archives.
- Store source files in private tenant-scoped object storage.
- Apply RLS to all tenant data; use role-specific policies.
- Store provider credentials in a secrets manager; database rows hold references only.
- Never expose Supabase secret/service-role keys to the browser or commit them.
- Complete tenant-scoped CRUD, invitations, deletion and audit workflows before production use.

## Roadmap

See docs/ROADMAP.md.

## License

Proprietary — ZirconAI. No redistribution license is granted by this repository.
