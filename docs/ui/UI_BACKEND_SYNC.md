# UI / Backend Synchronization

> **Current status (9 Dec 2026):** Historical notes below record earlier API/UI states. The backend and UI include project/entity onboarding, CSV review/comparison, and PDF page-text reading. Disposable browser E2E, including the unresolved-time case, has passed; current details appear in the dated checkpoint at the end. See `IMPLEMENTATION_STATUS.md`, `../architecture/INTEGRATION_STATUS.md`, and ADR-010 for the canonical current state.

**Updated:** 9 Dec 2026. Backend owner: master architecture thread. UI owner: this frontend thread.

## Coordination

I read and messaged the active backend thread [PRAMREKHA master/backend](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/8bc05365-ef6f-4104-8004-123d7fd96f74). The backend confirmed the current PDF upload/page contracts and added `data_origin`, `content_available`, `page_count`, and `pages_with_text` source fields. It confirmed empty project/entity lists return `200 []`; unknown project source listing and unknown entity context return coded 404s.

## Capability map

| Capability | Backend state | Frontend treatment |
|---|---|---|
| Project listing | Implemented; seeded demo project is `synthetic_fixture` | Hide fixture project; require explicit selection of a non-fixture project; show empty state otherwise |
| Entity/source/claim/assessment lists | Implemented | Render actual API rows; filter fixture sources and claims linked only to those sources |
| CSV upload | Implemented, bounded schema and 5 MiB cap | Upload through API; explain candidates remain pending until review |
| Claim review | Implemented: confirm/reject/defer | Expose all three actions for pending claims; reload from API after action |
| Pair assessment | Implemented, deterministic rules | Require two confirmed selected claims; display backend relation/comparability/reasons |
| PDF upload | Implemented: original bytes retained, page text extracted, no claims created | Upload PDF; show page count/text count and warnings |
| PDF page text | Implemented with `pdf_page` locator and extractor/version | Read-only page list/text view; show no-text/partial outcomes; original download only if `content_available` |
| OCR, images, drawings | Unavailable | No processing action or fabricated preview |
| Graph projection | Relationships currently empty/no projection API | Hidden; no graph visualization or empty graph placeholder |
| Search/auth/audit | Not available in current UI/backend slice | Hidden |

## Current DTO mapping and questions

UI uses backend claim list fields `value_raw`, `unit_raw`, `valid_time`, `locator_json`, `review_status` and project/source origin metadata. UI contract notes now reflect these DTOs. Page locator is 1-based `pdf_page`; page read returns text/status/extractor. Content availability is a hint only; UI still handles coded request failures.

Architecture confirmed contracts in `docs/contracts/API_CONTRACT_PLAN.md`. Remaining integration question: entity list/claim DTOs do not include `data_origin`; the UI excludes entities/claims through the project/source fixture filter. When non-fixture projects are introduced, please ensure entities/claims are scoped by those projects and source IDs or expose record-level origin where necessary. No domain contract change is requested now.

## Verification notes

Frontend production build passes with the current DTO mappings. No claims, assessment outcomes, page text, statuses or identifiers are created in client fixtures.

## Current audit — implemented-only UI and themes

The current backend source was inspected directly. Implemented routes include project list, project source list, source detail/content, CSV/PDF upload, PDF pages list/read, entities/context, claims list, capabilities, assessments list/evaluate, and claim review. There is **no project-create endpoint**, although the API contract plan currently lists `GET/POST /projects`; please align that document or implement the route before expecting new users to create an upload target. The only startup project is explicitly `synthetic_fixture`, so the UI filters it and correctly presents an empty state. Upload remains unavailable until the API provides a non-fixture project.

The attached master thread was read as background context only for this audit; no new message was sent because its attachment instructions say not to message or change that thread unless asked. The code and canonical contract docs were used for this capability check.

This pass removes the nonfunctional search control and relationship placeholder, uses the API-declared confidence calibration state, surfaces the implemented defer action, and replaces scattered light-only overrides with semantic CSS tokens applied to both themes. Theme is represented by `html[data-theme]`, persisted in local storage when available, and switched without reload. The theme button now names its action (Light mode / Dark mode) and matching sun/moon icon.

Verification: frontend production build passes; the backend API suite reports 5 passed. Browser verification covered both theme palettes, toggle action labels, theme persistence after refresh, all navigation empty states, and desktop/mobile viewports. The frontend made successful project/capability GET requests and reported no current console errors after the API started. Live CSV/PDF upload and review cannot be driven through the UI until a non-fixture project is provisioned; testing those actions against the seeded synthetic project would mix real uploads into fixture business data. Existing backend tests cover those API workflows.

## Current correction — 2026-12-09

The preceding “no project-create endpoint” statement records the prior API state and is superseded. The backend implements `POST /api/v1/projects` and `POST /api/v1/entities` (see API contract v0.4 and ADR-010), and the UI now implements project and entity onboarding forms in `apps/web/src/App.tsx` and `apps/web/src/data/adapter.ts` under `UI-ONBOARD-001`. Isolated browser E2E verification of onboarding, upload, review, and comparison against a disposable database remains pending; do not claim browser E2E until that run completes. The shared API process on port 8000 may still have an older module loaded; restart or use an isolated API instance before exercising the new routes.

## Isolated browser integration checkpoint — 9 December 2026

The project/entity onboarding and API-backed workflow were exercised through the React UI against an isolated SQLite file and isolated original-file directory (`PRAMREKHA_DATABASE_URL` + `PRAMREKHA_SOURCE_DIR`). The seeded shared database was not modified.

- Created a user project and Equipment entity using types returned by `/ontology`.
- Uploaded two CSV sources; both rows appeared as pending, linked to the registered entity, and showed source names, SHA-256, row 2 and timestamp locators. Confirming both made them selectable for comparison.
- Comparison returned and displayed `comparability=pass`, `relation=contradicts`, `VALUE_CONFLICT`; confidence remained explicitly uncalibrated.
- A third claim with no timestamp remained reviewable and, when compared after confirmation, returned `comparability=unknown`, `relation=unresolved`, `TIME_UNKNOWN`.
- Uploaded a generated one-page text PDF; the UI reported 1/1 pages with text and no claims created. Page preview showed extracted text, `pdf_page`, source ID and `pypdf 7.3.1`; original download was available with SHA-256.
- The light theme computed to `rgb(245, 247, 248)` and persisted across refresh; dark theme computed to `rgb(10, 13, 20)`. Browser console had no errors.

This is a disposable local prototype workflow check, not security, extraction-quality or performance evidence. The frontend thread should still review the shared UI changes independently; it has been sent a focused review task.
