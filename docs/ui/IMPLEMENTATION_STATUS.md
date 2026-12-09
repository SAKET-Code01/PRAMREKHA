# Frontend Implementation Status

**Updated:** 9 Dec 2026

## Implemented

- React/TypeScript/Vite SPA with responsive dark/light theme selection persisted in local storage.
- API-only data adapter; local fixture adapter and fixture file removed.
- Project/entity selectors with explicit selection; the UI hides `synthetic_fixture` projects and sources.
- Project creation and typed entity registration via `POST /api/v1/projects` and `POST /api/v1/entities`; entity choices come from `/ontology` and newly created records are selected after refresh.
- API-backed views for projects, sources, entities, claims, assessments and pending review queue; values and counts come from API responses.
- CSV and PDF upload for a selected non-fixture project. CSV candidates are visibly pending; review controls call confirm/reject/defer endpoints.
- User-selected pair of confirmed claims; assessment relation, comparability and reason messages come from API.
- PDF page listing and read-only extracted page text with source/page locator, extraction status and extractor/version. Original bytes can be downloaded when `content_available` is true.
- Empty/error/loading states; no local demo claims or assessment fallback. Nonfunctional search and relationship placeholders are removed.
- Semantic shared theme tokens for dark/light, action-labelled theme toggle, and responsive shell/assessment layout.

## Not implemented

- Authentication/authorization, search, audit screen, multi-user controls.
- PDF visual canvas/region highlighting; current preview is extracted text only.
- Claim authoring from PDF, OCR, image/drawing extraction, graph visualization, sensor-series charts.
- Backend-backed paginated data tables or background query caching.

## Verification

- `npm.cmd run build`: passing on Vite 7.3.8 on 9 Dec 2026 after onboarding forms landed.
- Backend API suite: 8 passed on 9 Dec 2026, including isolated project/entity creation, CSV upload/review/assessment, PDF page retrieval and upload persistence cleanup. These are API tests, not browser verification.
- Browser verification on 9 Dec 2026 used a disposable SQLite database and isolated source directory. It covered project creation, ontology-backed entity registration, two CSV uploads, claim confirmation, source-linked row/timestamp locators, `VALUE_CONFLICT` assessment, and missing-time abstention (`TIME_UNKNOWN`). A generated text PDF was uploaded; it created no claim, its original remained downloadable, and page 1 text/`pdf_page` locator/extractor version appeared in the reader. No browser console errors were observed. Earlier browser checks covered API empty state, navigation, responsive layout and theme persistence.
- Operational limitations remain: API is local-demo-only without authentication/authorization; upload request-body limits must be enforced before multipart parsing for untrusted deployments. See `docs/architecture/SECURITY_REVIEW.md`.

### UI integration review correction — 9 December 2026

Independent UI review identified four contract/presentation gaps: API failures were announced as successful status messages; project-wide claims omitted entity-link and source locator/time context; an empty project selection was worded as though the selected project had no entities; and the unused assessment type required a timestamp that the API does not return. The frontend now uses danger-styled alerts, exposes link/locator context, distinguishes no selection from an empty project, and matches the actual assessment DTO. The browser recheck verified duplicate-identifier errors are announced as `alert` with danger colors and claims show entity, row and timestamp data. The empty selection wording was corrected immediately after that recheck; production build verification follows.

QA finding fix — 9 December 2026: claim trace rendering now falls back to the locator kind when display/page/row details are absent and shows non-verified locator status. `npm.cmd run build` passes after the change.
# CSV source upload

The Sources page provides an **Upload Source** control for CSV files. It requires a selected project and accepts `.csv`; client preflight checks the `entity_id`, `predicate_id`, and `value` headers, non-empty data, and required row values. Upload uses the existing `POST /api/v1/projects/{project_id}/sources/upload-csv` endpoint. The backend stores original bytes and filename, records a SHA-256, creates pending claims with CSV row locators, and emits ingestion activity. Upload progress, API errors, and completion feedback are shown, then workspace data is reloaded.

The browser validation is a usability check; backend parsing and validation remain authoritative. Keep the CSV within the API's 5 MiB limit. The quick client-side CSV check assumes simple comma-separated rows and is not a complete RFC 4180 parser; malformed/complex content is ultimately validated by the backend.
