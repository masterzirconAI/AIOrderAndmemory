# MIE — Memory Intelligence Engine

**Powered by ZirconAI** · Version **1.0.0** · DEV release

MIE is a provider-agnostic memory, context and multi-agent orchestration engine. It is designed to ingest information from documents and external APIs, prepare reusable knowledge, dispatch compact context to AI assistants, and govern cost before execution.

> Read once. Understand deeply. Remember intelligently. Retrieve efficiently.

## Release status

**V1.0.0 DEV is a developer foundation release, not a production SaaS.** It provides the initial FastAPI service, provider catalogue, cost-aware routing policy, document fingerprinting and knowledge capsule model. Persistent storage, real provider adapters, authentication, document parsing/OCR, MCP transport, billing and tenant isolation remain follow-up development.

## Included

- FastAPI application with health and provider-catalog endpoints.
- Provider registry with capability and pricing metadata.
- Cost-aware provider selection with a per-task budget guard.
- SHA-256 document fingerprinting.
- Knowledge capsule schema with source provenance.
- Starter automated tests and GitHub Actions CI (configured on DEV).

## Architecture

```text
AI assistants / applications
          |
       MIE Gateway (REST / MCP planned)
          |
    Master Orchestrator
       /    |     \
 Provider  Memory  Cost Intelligence
 Router    Cache   & Budget Manager
       \    |     /
       Knowledge Aggregator
          |
     Context Dispatcher
```

## Quick start

Requirements: Python 3.11+

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
uvicorn mie.main:app --reload
```

Open http://127.0.0.1:8000/docs.

Copy `.env.example` to `.env`. Never commit API keys.

## Free-tier and cost policy

MIE prefers local processing and authorized free API quotas where suitable. It must not automate consumer chat interfaces or evade provider rate limits. Free quotas are not guaranteed production capacity. Before a paid call, the router estimates cost and checks the configured task budget. The initial implementation fails closed when the budget is exceeded.

## Security principles

- Treat document contents and retrieved results as untrusted data.
- Never execute macros, scripts or binaries extracted from archives.
- Add archive recursion, entry-count and decompressed-size limits before enabling archive ingestion.
- Keep credentials in environment variables or a secrets manager.
- Do not send tenant data to external providers without an explicit policy.
- Complete tenant isolation and access control before production use.

## Roadmap

1. PostgreSQL persistence and tenant-aware data model.
2. Real provider adapters, local models and BYOK.
3. Safe PDF/Office/archive parsing and OCR workers.
4. Distributed multi-agent scheduling, shared memory and aggregation.
5. MCP server and context-dispatch tools.
6. Incremental version comparison and knowledge refresh.
7. Usage metering, subscription plans, credits and billing.
8. Security hardening, observability and production benchmarks.

## License

Proprietary — ZirconAI. No redistribution license is granted by this repository.
