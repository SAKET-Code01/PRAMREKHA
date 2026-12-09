# Architecture and UI/Backend Integration Status

**Updated:** 9 December 2026  
**Source of truth:** [`../../PRAMREKHA_MVP_ARCHITECTURE.md`](../../PRAMREKHA_MVP_ARCHITECTURE.md). This file tracks implementation and integration state, not the full product roadmap.

## Status

| Area | State | Owner | Dependency / next gate |
|---|---|---|---|
| Research master/abstract | Supplied as external source; not stored in repo | Architecture | Keep external; verify claims before implementation decisions |
| Architecture | React + FastAPI modular monolith; local SQLite; pypdf born-digital page extraction recorded in ADR-007–009 | Architecture | Continue compatibility checks and fixture evaluation before layout/OCR selection |
| Domain contracts | Project/source/entity/claim/assessment/activity plus persisted PDF source-page artifacts | Architecture | Add explicit lifecycle/review rows, Alembic, locator status and schema alignment |
| API contract | `/api/v1` includes project/entity creation, source/claim/assessment routes, CSV/PDF ingestion and PDF page reads | Architecture | Align response envelopes/reason schema and freeze error/pagination contract |
| Ontology | Minimal `industrial-profile-v0.1` endpoint for Equipment/Sensor/temperature/relationships | Architecture | Expand only with domain-reviewed terms; graph relationships currently not populated |
| UI planning/implementation | API-only views and themes; fixture data excluded; project/entity onboarding forms; CSV/PDF upload, claim review and assessment | UI thread + architecture | Continue product screens only after domain/API capability exists; current API adapter stays canonical |
| Backend implementation | FastAPI local API, project/entity create, bounded CSV workflow, PDF original retention/page text, source locators, review and deterministic assessment | Architecture | Entity-link ambiguity UI, PDF authoring, OCR/layout/image, migration tooling, auth and production security remain unimplemented |
| Frontend implementation | API-only frontend in `apps/web`; onboarding, CSV/PDF workflow, semantic error/locator states, sidebar emblem implemented; Vite build passes | UI thread + architecture | Visual browser review of proposed mark at 16/24/32/48 px and both theme surfaces; UI thread reports browser host unavailable |
| Integration verification | Backend suite: 8 passed; frontend build passes; isolated browser verified onboarding, CSV review/comparison, unresolved time, PDF page read, theme persistence and error states; independent QA confirms locator fallback fixed | Shared | Resume brand rendering checks when browser host is available; continue remaining security/deployment gates |
| Deployment | Not selected | Architecture | Depends on demo audience, sensitive-data boundary and hosting decision |

## PDF phase checkpoint — 8 December 2026

- Research/decision: pypdf 7.3.1, BSD-3-Clause, is the bounded born-digital page-text adapter. Docling is a fixture-evaluated layout/table alternative; OCRmyPDF/Tesseract is a next-stage scanned-page candidate; PyMuPDF needs a conscious AGPL/commercial license decision. Evidence and limitations: [`PDF_EXTRACTION_RESEARCH.md`](../research/PDF_EXTRACTION_RESEARCH.md).
- API: `POST /api/v1/projects/{id}/sources/upload-pdf`, `GET /api/v1/sources/{id}/pages`, and `GET /api/v1/sources/{id}/pages/{page}` are implemented. Original bytes remain retrievable via `/content`; source hash is SHA-256.
- Provenance: one derived `SourcePageArtifact` per page, extractor name/version, 1-based `pdf_page` locator; PDF text does not create claims.

## JSON phase checkpoint — 9 December 2026

- Backend: `POST /api/v1/projects/{project_id}/sources/upload-json` stores the original UTF-8 JSON and hash; `GET /api/v1/sources/{source_id}/json-preview` returns nested candidate records and JSON Pointers; `POST /api/v1/sources/{source_id}/json-claims` creates claims from explicitly selected eligible records.
- Locator: `json_pointer` includes source ID/hash, record pointer and field-level member pointers. Duplicate keys, malformed/non-finite JSON and scalar roots are rejected. Repeated record submission returns 409. Upload is capped at 5 MiB; preview caps at 1000 candidates and reports truncation.
- UI: Sources page supports JSON upload, preview, record selection, claim creation, generated-claim display, Review Queue navigation and source provenance. Handoff sent to [UI](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:4bac146a-3048-4c9c-8a2b-f5aaba19bf80); requested review without concurrent App/CSS edits while next modality work proceeds.
- Verification: backend 44 passed (one Starlette/httpx deprecation warning); frontend 8 passed; production build passed. Browser at `localhost:5176` / `127.0.0.1:8002` verified project/entity creation, upload, record selection, two pending claims, pointer/hash provenance, claim confirmation and refreshed empty queue. Data isolated at `.qa-temp/json-browser/e2e.db` and `.qa-temp/json-browser/sources`.
- Limitations: direct canonical field names only; synthetic QA fixture; 1000 candidate preview cap without pagination.
- Source DTO: `data_origin`, `content_available`, and PDF `page_count`/`pages_with_text` are included in source list/detail and nested entity-context source objects. Project DTO marks the seeded demo case as `synthetic_fixture`. Empty list and missing-resource behavior is documented in API contract v0.3.
- Bounds: upload <=10 MiB, <=100 pages, <=100k extracted characters/page and <=1M/document. Empty/no-text is explicit partial status; encrypted/malformed/overlimit files return coded errors.
- Verification: `python -m pytest -q` → 5 passed on Python 3.10.11 + pypdf 7.3.1. `npm.cmd run build` passes. These are functional checks, not extraction-quality, security, or performance benchmarks.
- UI dependency: add PDF upload/page preview against the shared contract. Human claim authoring from a PDF page remains a separate capability and must not be simulated.

## Project onboarding checkpoint — 9 December 2026

- Backend now exposes `POST /api/v1/projects` and `POST /api/v1/entities`; both validate bounded fields and append an activity record. Duplicate entity identifiers within a project return `409 ENTITY_IDENTIFIER_EXISTS`; unknown project returns `404 PROJECT_NOT_FOUND`.
- Project `data_origin` is `user_created` for created records; the seeded case remains `synthetic_fixture`. The UI should continue excluding the seed and must show only API records.
- CSV claim linkage is casefold-normalized exact identifier matching against explicitly registered project entities. A missing/ambiguous identity is not guessed; the claim remains unlinked and assessment comparability remains unknown. No fuzzy aliases are applied.
- Isolated backend suite: `python -m pytest -q` → 7 passed. This proves request-level vertical-slice behavior in the test database, not the running browser workflow.
- FastAPI startup now uses the official lifespan context manager instead of deprecated `on_event`; 7 tests pass with one remaining Starlette/httpx TestClient deprecation warning.
- UI impact: add project create and entity registration controls using the POST schemas below, surface validation/conflict responses, refresh project/entity selectors after success, and permit upload only after a user project is selected. See `docs/ui/UI_THREAD_HANDOFF.md`.

## Onboarding implementation correction — 9 December 2026

- The UI now implements project and entity creation forms, reads entity types from `/ontology`, selects created records after refresh, and keeps unmatched project claims visible in the review queue while scoping comparisons to the selected entity. Code is in `apps/web/src/App.tsx` and `apps/web/src/data/adapter.ts`.
- Original file storage can be isolated with `PRAMREKHA_SOURCE_DIR` alongside `PRAMREKHA_DATABASE_URL`; this enabled browser checks without writing to the shared demo database or source directory.
- Browser E2E on a disposable instance: created a project and ontology-backed Equipment entity; uploaded two distinct CSV sources; confirmed both candidate claims; compared them and observed `comparability=pass`, `relation=contradicts`, reason `VALUE_CONFLICT`, and row 2/timestamp locators linked to each source. Uploaded a third claim without a timestamp, confirmed it, and observed `comparability=unknown`, `relation=unresolved`, reason `TIME_UNKNOWN`. A generated one-page text PDF retained its original download/hash, reported 1/1 pages with text, produced no claim, and displayed extracted text with a `pdf_page` locator and `pypdf 7.3.1`. No browser console errors were observed.
- `npm.cmd run build` passes. `python -m pytest -q` passes 8 tests. Browser evidence covers CSV, PDF page retrieval and onboarding on isolated local services; it does not establish production security or load behavior.
- The frontend thread's latest run failed after its implementation work; shared code and build evidence remain present. Architecture will reconcile via the contract and integration documents; no claim is made that the UI thread has completed independent QA.
- Next integration gate: independently review UI onboarding and recheck dark/light theme persistence after the latest UI source state; then continue the security and deployment P0/P1 gates before any shared-network use.

## PDF evidence authoring and bounded upload review — 9 December 2026

- Research handoff reviewed: [Document Processing Technology Research](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:bcb8192b-7e09-4b3d-9a38-f8a7ecf13712), completed 9 December 2026. Primary-source capability notes remain in docs/research/PDF_EXTRACTION_RESEARCH.md. A benchmark protocol was prepared, but no benchmark was run; its numeric gates are proposals, not results.
- Recommendation: retain pypdf for bounded born-digital page text. Choose the next extractor after establishing the target gap: PyMuPDF/Docling for geometry/layout, OCRmyPDF + Tesseract for image-only scans, and Azure Document Intelligence Layout only if hosted processing, privacy terms, region and cost are acceptable. These are candidates, not winners.
- Benchmark plan: freeze owned/licensed fixtures and a manifest with hashes, category, language, expected text/table annotations and evidence regions; pin extractor/model/runtime versions and hardware; run a cold start plus three runs; report exact normalized digital text, OCR CER by language, table-cell precision/recall/F1, locator replay, abstention/failure rates, latency, throughput, CPU/RSS, output/install footprint, offline behavior, human correction time, and hosted-service cost/privacy where applicable. Keep malformed/encrypted/oversized PDFs in a separate robustness set. Ratify proposed gates against target hardware and reviewer workflow before evaluation.
- PDF authoring contract proposal: extraction yields a draft only. A human explicitly confirms/corrects/rejects; confirmation appends actor/time/action and revisions rather than overwriting. Drafts retain source hash, versioned page-artifact identity, raw and typed values, unresolved fields as unknown, extractor/version, and locator status. Stale or non-replayable locators require review. No automatic canonical claim creation or implied calibrated confidence.
- D-15 (OPEN / project-owner dependency; no decision made): the project lead must choose whether PDF authoring uses quote/offset, page geometry, or both. The research handoff describes trade-offs, but no locator representation has been selected or approved. This blocks freezing the PDF claim-authoring contract and implementing PDF claim authoring; it does not block the existing page-text preview. If geometry is selected, its coordinate space and replay validation must be specified. Do not treat any prior architecture recommendation as owner approval.
- Request body cap review: middleware and tests were already present in the checkout. Review found it covered all project routes; it is now scoped to POST CSV/PDF upload paths only. Declared oversize is rejected before downstream parsing; streamed/understated bodies are stopped before the chunk that exceeds the cap reaches downstream. Focused tests cover declared oversize, streamed oversize, non-upload project routes and non-POST requests. This is application protection, not a proxy/ingress limit or hostile-file process isolation.
- Authentication remains design-only; no broad deployment changes are included in this checkpoint.

## Integrated Browser access and ownership — 9 December 2026

- T3 Integrated Browser tools are thread-scoped: call `mcp__t3_code__preview_status` in the thread that will perform the browser work. An `available:false` result with no tab means that thread has no opened preview tab; it does not by itself establish that opening a preview is unsupported.
- The supported local-development entry point is `mcp__t3_code__preview_open({target:{kind:"environment-port",port:5182,protocol:"http"},open:false,reuseExistingTab:false})`. This thread successfully opened `http://localhost:5182/` as “PRAMREKHA | Evidence Workspace”; the result reported `available:true`, `owner:"agent"`, and `ownedByCaller:true`. The temporary tab was closed after this check. This confirms browser/page access, not UI-to-API mapping or an E2E workflow.
- Each thread must open and own its own tab. In the receiving QA thread: run `preview_status`; if no usable tab is listed, call `preview_open` with the isolated UI port and `reuseExistingTab:false`; retain its returned `tabId`; check `preview_status` for that ID and act only when the tab is owned by that thread or explicitly unclaimed with no human in control. Use the `preview_*` tools for navigation, snapshots and interaction; do not substitute the separate CUA native-browser host. Close the thread-owned tab when finished.
- Discrepancy explanation: QA’s earlier “browser available” report was from its own thread-local preview state. Coordinator `preview_status` returned `available:false` because no preview tab had been initialized in that thread; opening a preview there is the supported next step. The UI thread’s prior “browser host unavailable” came from a separate CUA/browser-host check, not the T3 Code `preview_*` browser. These reports describe different thread states and tool surfaces.
- Safe QA gate remains: the browser can load the isolated UI, but upload/review interactions must wait until the master confirms which UI/API pair is tied to the disposable DB and source directory. Do not use the project’s default `pramrekha.db` or `data/` for QA writes.

## Coordination protocol

1. Architecture edits the domain contract and API plan first.
2. Each contract change appends a dated change note and lists impacted UI routes/components.
3. Architecture sends a concise handoff to the UI thread; UI records acknowledgment and impact in `docs/ui/UI_THREAD_HANDOFF.md`.
4. UI requests new API capabilities as proposals; architecture classifies MVP/next/future and records acceptance/rejection with reason.
5. Frontend/backend implementation starts only after contracts have named owners and version (`v1` initial).
6. Integration status tracks implementation, not merely planned folders. Never mark a module complete because its directory exists.

## Pending decisions

- `D-01`: local-only SQLite MVP vs PostgreSQL from the start.
- `D-02`: final React UI scope and graph visualization requirement.
- `D-03`: project lead approval of the UI thread's dark-shell / assessment-first proposal and whether to support a light theme; screenshot files are attached in the UI thread but not checked into shared assets.
- `D-04`: canonical ontology vocabulary and construction/industrial profile boundary.
- `D-05`: timestamp uncertainty/clock quality policy and measurement tolerance ownership.
- `D-06`: auth/tenant needs for any public deployment.
- `D-07`: PDF extraction baseline after licensed fixture comparison.
- `D-08`: blob storage and source retention policy.
- `D-09`: representative document fixture set and comparative layout/OCR benchmark.
- `D-10`: when to introduce process-isolated ingestion workers and hardened file scanning.
- `D-11`: whether entity identifiers require database-enforced case-insensitive uniqueness before multi-user concurrency; current route checks are transaction-local application validation.
- `D-12 (P0 before shared/public deployment)`: authentication, authorization and tenant/data-access boundary. Current capability is explicitly `local-demo-only`; do not expose this write-capable API to untrusted networks.
- `D-13 (P1 before large/untrusted uploads)`: request limits now guard project upload routes before multipart parsing for declared Content-Length and cap streamed bytes when the length is absent or understated. Effective cap is the larger 10 MiB file limit plus 64 KiB multipart allowance. Focused middleware tests cover both paths. Reverse proxy/ingress limits are still required at deployment edge.
- `D-14 (P1 for broader provenance)`: CSV claim currently points to the value cell/row; decide whether the UI and audit need separate field locators for identifier, predicate, unit and timestamp.
- `D-15 (project-owner dependency; OPEN)`: project lead to choose PDF quote/offset, page geometry, or both. No option is approved. PDF claim-authoring contract and implementation remain blocked on this decision; page-text ingestion/preview continues independently.

## Change impact checklist

For a model/API change: list affected contract schema, DB migration, API response, UI routes/components, fixture/eval cases, version/migration plan, and the thread handoff. No independent frontend/backend schema copies are authoritative.

## Security and reliability findings — 9 December 2026

- **P0 for shared/public deployment:** no authentication or authorization; all API read/write endpoints are local-demo only. See [`SECURITY_REVIEW.md`](SECURITY_REVIEW.md).
- **P1 for untrusted upload exposure:** FastAPI app now rejects oversized declared bodies before multipart parsing and enforces a streamed byte cap for absent/understated Content-Length. `tests/test_request_limits.py` verifies 413 on both cases. This is not a substitute for proxy/ingress body limits; keep the API local-demo-only until auth and deployment controls are selected.
- **Fixed during this checkpoint:** CSV uploaded bytes are deleted if relational persistence fails, avoiding an orphaned file. A fault-injection test verifies cleanup.
- **Remaining:** provenance actor is `local-demo-user`, not an authenticated person; source retention and audit integrity are not production controls.

## Verified CSV workflow checkpoint — 8 December 2026

**Backend tests:** `python -m pytest -q` → 4 passed. Coverage includes all current read routes, seeded fixture/unavailable-source states, upload limits/schema validation, source-byte retrieval and SHA-256, CSV row locators, pending-review abstention, confirm/reject, unit normalization, contradiction evaluation, and missing-time unresolved assessment.

**Frontend:** `npm.cmd run build` passed with Vite 7.3.8; `npm.cmd audit` reported 0 vulnerabilities after the Vite toolchain patch update. The browser loaded API mode from the local FastAPI service without console errors.

**Live browser flow:** uploaded a timestamped CSV claim; verified its pending-review state; confirmed it; selected it with another confirmed claim; and observed the API's `contradicts` relation with `VALUE_CONFLICT`. Retrieved the uploaded original through `/api/v1/sources/{id}/content` and checked the bytes against the source SHA-256. The source-linked claim locator identifies CSV row 2 and the value column. A second confirmed row without a timestamp produced `comparability=unknown`, `relation=unresolved`, and `TIME_UNKNOWN`.

**Limits retained:** all case data is synthetic; confidence is uncalibrated and returned as null; the numeric 0.05 °C comparison tolerance is a demo policy, not an engineering tolerance; seeded fixture source bytes are unavailable; the `TIME_UNKNOWN` result is intentional abstention; PDF/image extraction, graph edges, audit UI, authentication, migration tooling, and production hardening are not implemented. The React shell is a vertical slice: several navigation items do not yet have separate data-backed pages.

**Warnings:** tests pass with deprecation warnings from FastAPI's `on_event` startup hook and the installed Starlette/httpx TestClient combination. These do not fail the suite, but should be addressed during the next backend test-runtime refresh.

**Compatibility note:** frontend adapter normalizes live API response fields against the current domain proposal. This remains a deliberate boundary pending a canonical DTO/generated-client decision. Revisit the adapter and contracts together before adding another consumer or changing response schemas.


## UI integration review follow-up — 9 December 2026

Independent review found and the architecture thread corrected API-error alert semantics/colors, project-wide claim link/locator visibility, no-project-selected empty-state wording, and an unused assessment timestamp contract mismatch. The UI review thread independently reviewed the onboarding API wiring and project-wide claim scope; browser recheck covered the first three corrections. No domain or API behavior changed. `npm.cmd run build` is the next verification gate for the final wording correction.

QA follow-up fix — 9 December 2026: added a locator-kind and locator-status fallback to claim trace rendering, addressing the independent review finding. Frontend production build passes; no backend contract changed.

## Brand/UI coordination — 9 December 2026

Branding thread delivered a proposed logo family and palette under `branding/`; review and integration constraints are recorded in `docs/ui/UI_THREAD_HANDOFF.md`. Assets remain proposals; no frontend or `assets/icon.svg` update was made. Next UI action is a token-to-CSS mapping and size/theme review. Product-lead approval is required before adopting the brand system in the app.

Sidebar brand mark — 9 December 2026: implemented the proposed dark emblem in the expanded sidebar (40 px) and compact favicon mark in the responsive <=680 px sidebar (31 px). The adjacent text provides the product name; SVG is decorative to assistive technology. `assets/icon.svg`, theme palette, semantic status colors, and typography remain unchanged. Frontend build passes; token palette adoption remains proposed.


## Integrated Browser verification ? 9 December 2026

Current final browser evidence is summarized in `BROWSER_QA_REPORT.md`; the earlier QA snapshot below was superseded on 2026-12-09. The current isolated run verified project/entity, CSV review and deterministic assessment, PDF page extraction/source navigation, PNG retention, external-consent rejection, refresh/theme persistence and a 390x844 viewport. Current runtime and release gates are in `docs/FINAL_COMPLETION_MATRIX.md`. Earlier coordinator results remain in the archive and are not the current status.
# Scheduled execution reconciliation — 2026-12-09 10:34 IST

- Fresh current-checkout backend suite after project-isolation regression: focused test **1 passed**, full `python -m pytest -q` **19 passed**, one existing Starlette/httpx TestClient deprecation warning.
- LINK-001 is automated-verified for entity-before-upload and entity-after-upload exact case-insensitive linking, unrelated mentions, and an identical identifier in another project remaining unlinked. Documents review found no behavior blocker; the `csv_cell` locator still points to the value cell while identifier mention is supplemental metadata. D-14 remains open for separate field locators.
- Integrated Browser is available in the current Master thread, but a newly owned port-5182 tab failed navigation with `ERR_CONNECTION_REFUSED`. No application QA interaction was performed.
- QA thread's actual latest reply reports its browser showed no user-created projects while `.qa-temp` held two databases (`pramrekha.db`, `qa.db`); its run made no writes. Current shell process inspection returned `Access denied`, and DB/source environment variables were absent. UI/API-to-disposable-data mapping is unresolved; do not write.
- Coordinator's earlier end-to-end PASS remains PREVIOUSLY REPORTED evidence. QA-001 is not closed. Authentication/authorization remains absent and local-demo-only. D-15 and branding approval remain owner-pending.


## DOCX workflow integration ? 2026-12-09

Shared frontend/backend contract v0.6: upload, bounded body-order blocks, exact excerpt+locator validation, pending human-authored claims, and source hash. Browser test used `localhost:5177` and `127.0.0.1:8003`, with only `.qa-temp/docx-e2e/e2e.db` and `.qa-temp/docx-e2e/sources`. Verified source storage, paragraph/table preview, claim creation, review confirmation, and opening paragraph provenance. Automated baseline: backend 46 passed; frontend 8 passed; production build passed. API routes are in `docs/contracts/API_CONTRACT_PLAN.md`; locator semantics in `docs/contracts/DOMAIN_CONTRACTS.md` v0.6. Next: Pump P-101 synthetic investigation E2E; component hierarchy remains unmodeled in MVP.
