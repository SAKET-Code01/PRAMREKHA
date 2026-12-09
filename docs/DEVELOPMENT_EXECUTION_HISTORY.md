# Development Execution History

Reconstructed from checkout evidence, not hidden shell history. Unavailable details are identified rather than inferred. Root reports may contain developer/browser claims and are preserved as historical evidence.

## Audit milestone — 2026-12-09

Inspected repository inventory, README, requirements and web package manifest, API composition, ORM/database, project/entity/review/assessment modules, frontend upload tests, backend tests, architecture status/ADR and dated QA reports. Worktree branch `main`; README already modified; extensive app/backend/docs files untracked. Preserved all. Root `pramrekha.db` was not opened or modified. No application code or migrations changed. Commands executed: PowerShell `Get-ChildItem`, `git status --short --branch`, `rg --files`, `Get-Content`; directories created with `New-Item`. No tests/build/browser commands run in this documentation audit.

## CSV vertical slice — reported 2026-12-08

Root QA report records `python -m pytest -q` → 4 passed and `npm.cmd run build` pass; live browser upload/review/comparison and source SHA-256 check. Missing timestamp yielded `unknown`/`unresolved`/`TIME_UNKNOWN`. Relevant code: `backend/modules/projects/api.py`, `source_metadata.py`, `backend/modules/assessment/service.py`, `backend/modules/review/api.py`, ORM, `apps/web/src/App.tsx`, adapter. Exact historical execution ordering, screenshot paths and complete shell transcript unavailable. Historical results not rerun here.

## Project/entity onboarding — 2026-12-09

ADR-010 records alternatives and decision: API project/entity creation, activity rows, casefold duplicate checks, exact identity linking, no schema migration, unmatched identities remain unknown. ADR reports `python -m pytest -q`: 7 passed. This is recorded report evidence, not rerun in this audit. See `backend/modules/entities/api.py`, project routes and `docs/architecture/decisions/ADR-010-project-entity-onboarding.md`.

## Upload limits and cleanup — 2026-12-09

Reports describe request-body middleware for upload POST paths, declared and streamed oversize rejection, focused tests, and cleanup of uploaded CSV bytes after persistence failure. Current files: `backend/core/request_limits.py`, `tests/test_request_limits.py`. Handoff records full `python -m pytest -q` → 19 passed and one TestClient deprecation warning. No independent rerun here.

## PDF preview — 2026-12-09

Bounded pypdf born-digital page extraction, original/hash preservation, versioned page artifacts and frontend page reading are described in README and QA reports. PDF does not create claims; OCR is absent. Research benchmark protocol was prepared but not run. D-15 leaves authoring locator choice unresolved. Exact implementation command sequence unavailable.

## Browser verification and discrepancies

`BROWSER_QA_REPORT.md` records a pass with no UI workflow because process-to-disposable-DB mapping was ambiguous. Another section and `docs/archive/coordination/root/MASTER_MIGRATION_HANDOFF.md` describe an isolated :5173/:8013 browser run with onboarding, CSV/reviews/comparison, PDF provenance, download and refresh persistence; it records an initial CORS origin mismatch then correction. These are distinct historical reports; separate QA signoff was still pending. Screenshots/log artifacts were not found in inventory. `docs/archive/coordination/root/QA_REPORT.md` and handoff contain further coordinator evidence. Do not treat any historical run as current verification.

## JSON ingestion — 2026-12-09

Implemented JSON source upload, strict parsing/validation, nested candidate discovery, JSON Pointer preview, explicit selected-record claim creation, pending review, source-hash-checked provenance and duplicate pointer protection. Integrated in the existing Sources page. Added `tests/test_json_ingestion.py`; upload middleware includes JSON. Backend full suite: 44 passed (one existing deprecation warning); frontend: 8 passed; production build passed. Browser used disposable `.qa-temp/json-browser/e2e.db` and separate `sources`, created a synthetic QA project/entity, uploaded the fixture, selected two records, inspected pointer/hash provenance, confirmed both claims and observed the empty queue after API refresh. Root DB untouched. Limitations: direct canonical keys, 1000-record preview cap, no pagination or arbitrary field mapping.

## DOCX ? 2026-12-09

Added stored-source upload, ZIP safety checks, body-order paragraph/table-cell extraction, bounded preview, source-hash verification and claim creation gated by exact locator+excerpt verification. The Sources page now integrates DOCX upload, block selection, manual claim authoring, pending review navigation and exact provenance modal. Added two backend tests (valid upload/preview/claim/pending/source provenance and malformed/unsupported/size limits) and expanded frontend upload/API integration assertions.

Verification: `python -m pytest -q` ? 46 passed, one pre-existing Starlette/httpx TestClient deprecation warning; `apps/web npm.cmd test` ? 8 passed; `apps/web npm.cmd run build` ? pass. Browser E2E used disposable `.qa-temp/docx-e2e/e2e.db` and `.qa-temp/docx-e2e/sources`; verified upload, heading/paragraph/table preview, pending claim, confirmation, and reopened paragraph/hash provenance. Limits: no image/OCR/layout extraction, preview cap 2000, independent QA pending.

## Audit remediation — 2026-12-09

Current checkout verification: `python -m pytest -q --basetemp=.qa-temp/pytest-full` passed 49 tests with one Starlette/httpx deprecation warning. Frontend `npm.cmd test` passed 9 tests. `npm.cmd run build` passed after updating package script to use `vite build --configLoader runner`; the prior default loader failed resolving config due to Windows access denied outside workspace, while runner built successfully. Added ASGI upload receive-idle and total deadlines, 3-slot concurrency limit, safe 408/429 responses, and XLSX ZIP member/expanded-size checks. Added timeout regression test. Browser host unavailable; no fresh browser E2E was run. Test DB/source isolation kept root pramrekha.db untouched.

## Cross-domain scenario fixes, E2E verification, and GitHub release — 2026-12-09

Resolved all 4 failures in `tests/test_scenario_assessments.py` (`MECH-MATCH-001`, `MECH-OPERATING-001`, `ENERGY-CONTEXT-001`, `CROSS-FORMAT-001`). Added end-to-end `operating_conditions` parsing and preservation across CSV, XLSX, JSON, PDF, TXT, and DOCX claim ingestion (`backend/modules/projects/api.py`), normalized context comparison in `backend/modules/assessment/service.py`, synced `/api/v1/capabilities` to `POLICY_VERSION` (`comparability-v2`), separated distinct sources in `MECH-MATCH-001` vs single-source `DUPLICATE_EVIDENCE` (`MFG-DUPLICATE-001`), made cross-format scenarios exercise real PDF/TXT/JSON endpoints, and rendered `Conditions: ...` on `ClaimCard` in `apps/web/src/App.tsx`. Added `docs/CROSS_DOMAIN_ASSESSMENT_REPORT.md` and `docs/GITHUB_SYNC_LOG.md`, verified disposable browser QA (`:15189` / `:18029`), and configured the permanent 10-minute `PRAMREKHA — Autonomous GitHub Repository Manager` scheduled task.
