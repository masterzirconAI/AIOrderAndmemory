# MIE — Product Vision (V1)

MIE (Memory Intelligence Engine), powered by ZirconAI, is a provider-agnostic intelligence layer between AI assistants, models, tools, data and durable project memory.

## Product pillars

1. **Memory intelligence** — durable, project-scoped knowledge with source provenance.
2. **Document intelligence** — safe ingestion, extraction, semantic segmentation and incremental updates.
3. **Native multi-agent orchestration** — master orchestrator, adaptive router, resource scheduler, workers, shared working memory and result aggregator.
4. **Multi-channel intelligence gateway** — model providers, search APIs, databases, document repositories and MCP/REST connectors.
5. **Cost intelligence** — local-first and eligible free-tier-first routing, hard per-task budgets, quotas, fallback and usage analytics.
6. **Context dispatch** — minimum relevant evidence prepared for the target assistant within its token budget.

## Operating principles

- A consumer chat subscription does not automatically grant API access.
- Do not automate consumer chat interfaces to evade provider API limits.
- Free-tier use must comply with provider terms, regional limits and commercial-use restrictions.
- Paid calls are disabled by default in the prototype and require a budget check.
- Avoid needless multi-provider fan-out; parallel retrieval must have a measurable benefit.
- Preserve source evidence and provenance; model-generated claims require validation.
- Treat documents, archive entries, web pages and tool outputs as untrusted data.

## Initial product plans (commercial hypotheses)

FREE / STARTER / PRO / BUSINESS / ENTERPRISE are proposed tiers. Illustrative prices and quotas are not commitments. Limits must be recalibrated using workload benchmarks, provider pricing and gross-margin targets.

Billing recommendation: subscription allowance plus optional top-up credits; support managed provider billing and BYOK; enforce hard spending caps and explicit opt-in for paid overages.
