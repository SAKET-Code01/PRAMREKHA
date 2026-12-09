# Module Responsibilities

The normative architecture and contracts live in [`../../PRAMREKHA_MVP_ARCHITECTURE.md`](../../PRAMREKHA_MVP_ARCHITECTURE.md). This index clarifies ownership; it does not create independent decisions.

| Module | Owns | Must not own |
|---|---|---|
| `packages/domain` | Typed source, locator, entity, claim, measurement, assessment, activity and review records; pure policy/value objects | FastAPI, ORM, UI, cloud/model SDKs |
| `apps/api` | HTTP routing, auth boundary, request validation, API versioning, composition/wiring | Comparability business rules or extraction implementation |
| `backend/modules/sources` | File intake, hashes, source metadata, access checks, source retrieval | Claim truth or model prompts |
| `backend/modules/extraction` | Processor interface, dispatch, job state and normalized extraction result envelope | Entity merge or conflict verdict |
| `backend/modules/extraction/<modality>` | Format-specific parsing and modality locators | Cross-modality policy |
| `backend/modules/entities` | Alias candidates, confirmed identity links, link history | Destructive source/claim merges |
| `backend/modules/temporal` | Timestamp parsing, timezone/precision and interval relations | Guessing missing timezone or domain relevance |
| `backend/modules/quantities` | Unit registry, dimensional compatibility, conversion activities | Inferring measurement scope/tolerance without policy |
| `backend/modules/assessment` | Gate order, pair relation, reason codes, versioned policy | LLM/provider dependency or claim mutation |
| `backend/modules/provenance` | Processing/reviewer activities, audit append, PROV export mapping | Authorship/truth claims based on file hash alone |
| `backend/modules/review` | Review queue state and attributable user decisions | Automatic operational action |
| `backend/infrastructure/persistence` | SQLAlchemy mappings, repositories, migrations, transaction boundary | Domain rules in ORM hooks |
| `backend/infrastructure/storage` | Local/private object storage adapter and future object-store adapter | Public static file serving |
| `backend/infrastructure/providers` | Optional model clients, retries, budgets, version metadata | Core gate/assessment decisions |
| `apps/web` | Screen hierarchy, accessible interactions, evidence visualization, API client | Canonical domain decision logic |
| `packages/contracts` | Generated API types and stable shared wire schemas | Duplicate hand-authored domain model |
| `tests` / `eval` | Synthetic correctness fixtures, integration and workflow tests, locked evaluation data/metrics | Product runtime behavior |

Dependency direction: web -> versioned API -> application services -> domain; infrastructure adapters implement ports required by application services. Domain depends on none of these outer layers. Modality additions implement the extraction result contract and locator union before UI integration.

## Current implementation mapping — 8 December 2026

The present repository is a compact first vertical slice, not yet the full planned module tree. `backend/modules/projects/api.py` currently composes project/source routes and CSV/PDF upload routes; `backend/modules/projects/pdf_extraction.py` is the pypdf adapter; `backend/modules/projects/source_metadata.py` reports safe original-content availability and PDF artifact counts. Persisted `SourcePageArtifactRow` lives beside current SQLAlchemy records. Keep extraction output separate from `ClaimRow`. As additional formats arrive, extract adapter and application-service boundaries into `backend/modules/extraction/` only when a second modality or job workflow makes that boundary useful; do not introduce a queue/microservice just for this first PDF parser.
