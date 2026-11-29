# MIE 1.0.0 — DEV release

**Release channel:** DEV  
**Product:** Memory Intelligence Engine  
**Publisher:** ZirconAI

## Included in this baseline

- FastAPI service and REST routes.
- Provider registry and capability metadata.
- Initial cost-aware provider selection.
- Local deterministic routing foundation.
- SHA-256 content fingerprint helper.
- Knowledge capsule and source-provenance models.
- In-memory prototype knowledge store.
- Starter API, routing and fingerprint tests.
- GitHub Actions lint/test workflow.

## Important limitations

This is a **developer foundation release**, not a production-ready SaaS and not a stable public API contract.

The following are not yet implemented: PostgreSQL persistence, production tenant isolation, authentication, external AI provider adapters, provider quota synchronization, document parsing and OCR, safe archive extraction, distributed workers, complete multi-agent collaboration, MCP server, billing and production monitoring.

## Versioning

Package version: `1.0.0`  
Deployment branch: `DEV`  
Release designation: `MIE V1.0.0 DEV`
