# System Master Documentation

Updated 2026-12-09. Current source and tests take precedence over proposals; dated QA reports are historical evidence, not rerun results.

## Purpose and scope

PRAMREKHA (“Every claim has a source”) is a local engineering-evidence prototype. Its actual vertical slice covers project/entity onboarding, CSV upload into pending claims with source-cell locators, human review, deterministic pairwise temperature assessment, and born-digital PDF page-text retention/preview. PDF text does not produce claims. OCR, image/drawing/audio/video extraction, graph/timeline/search, authentication, and production multi-tenant operation are not implemented. Unified multimodal provenance is the long-term vision, not current capability.

## Architecture

React + TypeScript + Vite (`apps/web`) calls FastAPI (`apps/api/main.py`) over `/api/v1`; business routes are in `backend/modules`; SQLAlchemy/Alembic persistence is in `backend/infrastructure/persistence`. Uploads preserve original bytes under `PRAMREKHA_SOURCE_DIR` (default `data/source-files`) and record SHA-256 and metadata in SQLite by default (`./pramrekha.db`). API startup migrates to Alembic head and seeds synthetic commissioning data. Frontend adapter normalizes API payloads; README says it has no local demo fallback.

```mermaid
flowchart LR
 Browser[React/Vite] -->|HTTP JSON and multipart| API[FastAPI]
 API --> Projects[Projects and sources]
 API --> Entities[Entity registration]
 API --> Review[Claim review]
 API --> Assess[Pair assessment]
 Projects --> DB[(SQLAlchemy relational DB)]
 Entities --> DB
 Review --> DB
 Assess --> DB
 Projects --> Files[Original source files]
```

## Data model

```mermaid
erDiagram
 PROJECTS ||--o{ SOURCES : owns
 PROJECTS ||--o{ ENTITIES : contains
 PROJECTS ||--o{ CLAIMS : contains
 SOURCES ||--o{ CLAIMS : supports
 SOURCES ||--o{ SOURCE_PAGE_ARTIFACTS : derives
 ENTITIES o|--o{ CLAIMS : identifies
 CLAIMS ||--o{ REVIEWS : receives
 CLAIMS ||--o{ ASSESSMENTS : compared
```

ORM tables are `projects`, `sources`, `source_page_artifacts`, `entities`, `claims`, `assessments`, `activities`, and `reviews` (`backend/infrastructure/persistence/models.py`). Claims store source FK, nullable entity FK, predicate, raw value/unit/time, locator JSON, origin and review status. Assessments link two claims, relation/comparability/reasons/policy version; confidence is null. Review/activity records append actions, but actor defaults to `local-demo-user`, not an authenticated identity.

## Workflows

CSV upload enforces 5 MiB; preserves original and hash; strict UTF-8-sig CSV parse; requires `entity_id,predicate_id,value` (optional `unit,timestamp`); creates pending claims. Locator identifies value cell and stores entity mention. Exact casefold identifier match links an entity; later entity registration retroactively links matching unresolved claims. Preview uses stored original bytes. Claim review confirms, rejects or defers. Assessment requires same project, confirmed claims, same entity and predicate, identical explicit time, numeric values and supported temperature units. Delta <=0.05 °C is compatible; larger delta contradicts. This is demo policy, not engineering tolerance.

PDF upload is bounded (README: 10 MiB/100 pages); original retained and SHA-256 recorded; pypdf extracts versioned page text. Empty/image-only pages can yield partial processing; OCR and claim authoring are absent. See `backend/modules/projects/pdf_extraction.py`.

## API and configuration

Composition is in `apps/api/main.py`; health `/health`, Swagger `/docs`, OpenAPI `/api/v1/openapi.json`. Implemented route families cover projects/sources, entities/ontology, assessment and reviews. Key operations include `POST /api/v1/projects`, `POST /api/v1/entities`, CSV/PDF project uploads, `GET /api/v1/sources/{id}/content`, `POST /api/v1/claims/{id}/reviews`, and assessment. Configuration: `PRAMREKHA_DATABASE_URL`, `PRAMREKHA_SOURCE_DIR`, `PRAMREKHA_CORS_ORIGINS`. Python and web dependencies are declared in root requirements and `apps/web/package.json`.

## Constraints and repository map

Unauthenticated/unauthorized: loopback only. SQLite is default; PostgreSQL production path unvalidated. DB and files are separate stores. `apps/api` composition; `apps/web` UI/adapter; `backend/modules` capabilities; `backend/infrastructure/persistence` ORM/migrations; `tests`; `docs`; `branding`; `data` default source storage. Accepted decisions include modular monolith, relational persistence, deterministic assessment and exact casefold identity linking. PDF locator choice remains open (D-15). See ADR-010, root `DECISION_LOG.md`, and `docs/architecture/SECURITY_REVIEW.md`.

## Current demo-readiness checkpoint — 2026-12-09

Fresh automated checks: backend `python -m pytest -q` passed **82** tests (0 failed, 1 Starlette/httpx deprecation warning), scenario suite `tests/test_scenario_assessments.py` passed **22** tests, frontend `npm test -- --run` passed **9** tests, and `npm run build` passed (`tsc -b && vite build --configLoader runner`). Fresh browser E2E on a disposable loopback stack (`127.0.0.1:15189` -> `127.0.0.1:18029`) and a 15-point live API E2E check verified onboarding, CSV/PDF/TXT/XLSX/JSON/DOCX workflows, `operating_conditions` preservation and display, review/assessment (`comparability-v2`), CSV/PDF provenance, reload persistence, and `390x844` responsive layout. Root `pramrekha.db` remained untouched (`118,784` bytes). Authentication and project-level authorization remain unimplemented; keep loopback-only.

Current code supports CSV, born-digital PDF and optional local scanned-PDF OCR, TXT, XLSX, JSON, and DOCX evidence workflows. Image/drawing/audio/video extraction is not implemented. Temperature comparison is a deterministic demo policy, not an engineering conclusion: it requires confirmed claims, same entity and predicate, identical explicit time and supported temperature units; otherwise it abstains where needed. The 0.05 °C threshold is not an approved engineering tolerance and operating conditions are not modeled.

## AI Gateway initial vertical slice — 2026-12-09

A provider interface and Gemini implementation now support schema-validated JSON extraction from user-selected retained PDFs and PNG/JPEG/WebP images. Use `POST /api/v1/sources/{source_id}/ai-extract?external_processing_confirmed=true`; without explicit confirmation the API rejects the request. Image upload stores and hashes the original. Extracted claims preserve source/hash/name, provider/model/time, page when returned, supporting excerpt, confidence/uncertainty and operating-condition fields, and always enter pending review. Duplicate source processing is blocked through the activity record. Existing deterministic assessment is unchanged. Configuration: `GEMINI_API_KEY`, optional `GEMINI_MODEL`, `GEMINI_TIMEOUT_SECONDS`; `PRAMREKHA_AI_PROVIDER` defaults to gemini and rejects unconfigured providers. Local provider is an extension point only. No live API call was made. Drawing region geometry, dimension recognition and CAD parsing are not implemented or claimed.
