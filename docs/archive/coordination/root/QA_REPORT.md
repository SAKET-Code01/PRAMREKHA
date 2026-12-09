# PRAMREKHA QA Report

## Scheduled execution checkpoint — 2026-12-09 10:34 IST

- Fresh repository suite after the project-isolation regression: `python -m pytest -q` — **19 passed**, one Starlette/httpx `TestClient` deprecation warning, 0.67s.
- Added entity-link project-isolation regression in `tests/test_api_workflow.py`: matching identifier from a second project remains unlinked after entity creation in the first project. Focused test: **1 passed**; latest full suite: **19 passed**, one existing warning (0.67s). Initial test attempt failed with `CSV_INVALID` because the fixture contained literal `\\n` separators; corrected to actual CSV row breaks and reran both successfully.
- Integrated Browser `preview_status` was available. Opened an owned tab per procedure for `http://localhost:5182/`; navigation failed with `ERR_CONNECTION_REFUSED`.
- Before any QA write, attempted process mapping inspection. `Get-CimInstance Win32_Process` failed with `Access denied`; shell did not expose `PRAMREKHA_DATABASE_URL` or `PRAMREKHA_SOURCE_DIR`. `.qa-temp` and two database files exist, but presence is not proof that API :8012 targets them.
- Read the actual latest QA thread reply: it previously found an empty project list in the owned browser while `.qa-temp` contained both `pramrekha.db` and `qa.db`, so it submitted no data. Its earlier supplied launch mapping to `pramrekha.db` did not reconcile the empty list. This strengthens the isolation/mapping blocker; it does not authorize choosing either DB.
- Therefore did not write through UI/API or touch either DB/source directory. No new project/entity identifiers exist in this run.
- **QA-001 BLOCKED for this run** on stopped/unmapped services. Prior coordinator browser acceptance in the later section remains PREVIOUSLY REPORTED; this run does not independently substantiate it. Next: recover isolated service startup/mapping evidence, then use only disposable `.qa-temp` before any write.

## 2026-12-09 Master execution update

- Entity-before-upload: existing `test_user_project_entity_csv_review_and_assessment_workflow` creates entity first and asserts mixed-case CSV identifiers link.
- Entity-after-upload: `test_csv_claims_link_when_entity_is_created_after_upload` uploads two unresolved mentions, creates one matching entity, and asserts only that exact case-insensitive mention links.
- Fix stores CSV `entity_id` mention in existing locator JSON and resolves prior unlinked same-project claims on entity creation; no schema migration is required.
- `python -m pytest -q tests/test_api_workflow.py`: 9 passed. `python -m pytest -q`: 19 passed. Both show one existing Starlette/httpx TestClient deprecation warning.
- Independent browser retest blocked: Integrated Browser says `The browser access host is unavailable`; `http://127.0.0.1:8012/health` refused connection. QA thread send rejected with `runtime_mode_escalation_denied`. No browser actions or `.qa-temp` writes occurred in this attempt.
- QA-001 remains BLOCKED for independent browser acceptance. Earlier coordinator browser evidence remains separately recorded below.

Updated 2026-12-09. Current disposition: coordinator browser acceptance passes for the exercised isolated workflow after the PDF UI fix; independent QA-001 retest remains blocked on inconsistent `.qa-temp` state, and the exact entity-ID match case remains pending. This is an evidence register, not a claim that every report was independently rerun in this cycle.

| Check | Result | Evidence source | Limit / next action |
|---|---|---|---|
| Backend suite | PASS: 15 passed, one deprecation warning | QA Security independently ran `python -m pytest -q` after route/method regression tests were added | Re-run after backend changes |
| Frontend build | Reported PASS by master | Architecture thread | Prior QA attempt had a Windows access error; re-run needed to reconcile |
| Main CSV/PDF browser flow | PASS in coordinator retest after PDF UI fix | QA-001 reconciliation below; isolated UI :5182 → API :8012 → `.qa-temp` | Dedicated QA thread must independently reconcile its observed empty project list with two `.qa-temp` DB files before writes |
| Upload request cap | PASS for application scope: declared/streamed over-limit, exact limit, both upload routes, unrelated route, extra segment, GET/PUT | Middleware/tests inspected; QA Security independently ran 15 tests | No proxy, slow-upload, concurrency or hostile-parser test |
| Locator-kind fallback | QA reports fixed | QA Security thread | Browser rendering not independently checked in this cycle |
| Integrated Browser availability | PASS in coordinator/Architecture session; QA has a separate owned tab | T3 preview is thread-scoped; `preview_open` loaded port 5182 in coordinator/Architecture; QA latest run opened its own tab | QA browser actions remain blocked until active DB/source mapping is reconciled |
| Isolated service reachability | PASS (terminal only) | APIs :8011/:8012 returned HTTP 200 `/health`; UIs :5181/:5182 returned HTTP 200 HTML | Does not alone prove mapping or workflow persistence |
| Selected UI/API/DB mapping | PASS for coordinator retest; QA-thread state discrepancy unresolved | Coordinator run verified UI `localhost:5182` → API `127.0.0.1:8012` → `.qa-temp/pramrekha.db` and `.qa-temp/sources`, with created records and file hashes persisted. QA latest run saw no user-created projects while `.qa-temp` contained two DBs (`pramrekha.db`, `qa.db`). | Master must identify the API process's active DB and reconcile the QA tab/API target before further QA writes |
| CORS preflight :5182 | PASS (HTTP and exercised browser path) | API preflight allows `http://localhost:5182`, rejects unrelated origin; coordinator browser loaded projects and exercised writes without CORS/runtime errors | Keep browser evidence distinct from the preflight test |
| QA browser workflow | Coordinator path PASS; independent QA retest BLOCKED | Coordinator acceptance below; latest independent QA attempt observed empty user-created projects and conflicting DB files, submitted no data | Reconcile the QA thread's active API/database before continuing; exact-ID CSV case is still pending |
| UI-to-API connectivity | PASS on coordinator target after CORS fix | Browser network shows UI :5182 → API :8012 successful project requests and upload/review actions | The older “Backend unavailable” failure is historical and superseded for the coordinator's tested target; QA-thread target still needs reconciliation |
| Auth/authorization | FAIL for shared/public exposure | Security review/source report | Keep loopback/local-only; design required before deployment |
| Brand responsive matrix | BLOCKED | UI thread reports browser host unavailable | Static review only; rendered sizes/theme remain unverified |

## Required end-to-end path

For each test: user action → visible UI response → API response → persisted DB/source state → refresh persistence. Use disposable project/database/source directory. Never use seeded operational/demo claims for state-changing checks.


Watchdog 2026-12-09 17:30 IST: python -m pytest -q rerun against current checkout: **17 passed**, one Starlette/httpx deprecation warning. This verifies current API/test suite only; integrated browser flow and .qa-temp persistence remain unverified. CORS implementation and regression tests now include explicit localhost/127.0.0.1 origins for ports 5181 and 5182 with no wildcard; QA browser retest remains required.

Watchdog 2026-12-09 17:40 IST: current checkout records CORS preflight PASS for localhost:5182 and unrelated-origin rejection, but no new browser test was run in coordinator session. QA-001 remains blocked on QA-thread browser execution; .qa-temp persistence remains unverified. Counts across prior reports conflict (15/17/18), schedule fresh pytest reconciliation.


Watchdog 2026-12-09 02:50 IST: fresh checkout test run **18 passed, 1 Starlette/httpx deprecation warning**. API :8012 /health returned HTTP 200. Live CORS preflight for `http://localhost:5182` returned HTTP 200 and exact ACAO header; unrelated origin returned HTTP 400 with no ACAO. This independently confirms the API CORS configuration at HTTP level. **Does not verify browser runtime connectivity, UI interactions, upload/review flow, or persistence in .qa-temp.** Those remain pending QA-owned Integrated Browser execution. No upload was performed and no database/source data was changed.


Watchdog 2026-12-09 02:52 IST: fresh current-checkout `python -m pytest -q` **18 passed, 1 Starlette/httpx TestClient deprecation warning** (0.59s). This supersedes older 15/17 counts for this checkout snapshot. CORS preflight HTTP evidence for :5182 is recorded in the prior 02:50 checkpoint; no browser interaction or .qa-temp persistence test was performed in this run. Keep QA-001 IN PROGRESS and UI-to-API browser acceptance unverified.


## QA-001 Integrated Browser run ? 2026-12-09

**Environment:** UI `localhost:5182`; API `127.0.0.1:8012`; DB `.qa-temp/pramrekha.db`; originals `.qa-temp/sources`. Isolated stack only.

| Acceptance step | Result | Browser/API/DB evidence |
|---|---|---|
| Refresh frontend | PASS | `http://localhost:5182/` loaded PRAMREKHA; refreshed page reloaded GET `/api/v1/projects`, `/ontology`, `/capabilities` successfully. |
| `/api/v1/projects` without CORS errors | PASS | Browser network shows GET `http://127.0.0.1:8012/api/v1/projects` status 200; console has only Vite debug entries, no CORS/fetch errors. |
| Create disposable project | PASS | UI success state; POST `/api/v1/projects` returned 201; project UUID `a60367b1-7842-4686-94b2-0f3dca58a751`. |
| Create entity | PASS | UI success state; POST `/api/v1/entities` returned 201; entity UUID `85babbb0-b2fb-4cde-8f5f-0a4ac82ad85f`, identifier `QA-PUMP-001`. |
| Upload CSV and generate claims | PASS | Sources-page upload displayed 2 candidate claims; POST `/projects/{id}/sources/upload-csv` returned 201. Source SHA-256 `10821397cbd0483d503591397d8920c1ba0d6f6181c82991516da19119a7c823`; browser review queue showed values 20 and 25 degC with source row locators. This fixture uses entity ID `UI-101`, so claims were correctly unlinked from the created QA-PUMP-001 entity; exact identifier linking was not accepted as PASS. |
| Review claims | PASS | Clicked Confirm for both claims; browser showed each review receipt; both POST `/claims/{claim_id}/reviews` returned 201. SQLite claim status persisted as `confirmed`. |
| Refresh and saved state | PASS | Ctrl+R reloaded app. Project list returned the QA project and displayed 1 source, 1 entity, 2 claims. |
| Upload/inspect PDF through browser | FAIL | Attempt from both Workspace quick upload and Sources upload produced UI message `Choose a file with the .csv extension.`; browser network contains no `/upload-pdf` request; console has no runtime exception. Root cause is client-side `.csv`-only validation in `apps/web/src/App.tsx`; PDF picker also only exposed CSV on Sources page. |
| Verify PDF provenance persistence | BLOCKED | PDF never reached the API, so there is no PDF source/page artifact in the isolated DB to inspect. Backend investigation requested; UI implementation/fix assigned. |
| Operational data untouched | PASS | SQLite counts show QA objects in `.qa-temp`; original `pramrekha.db` and `data` timestamps predate this test; no writes were made to those paths. |

**Database evidence:** `.qa-temp/pramrekha.db` contains 2 projects including the pre-existing synthetic demo, 2 entities, 4 sources including 1 QA CSV, and 5 claims including 2 QA claims. QA source bytes exist under `.qa-temp/sources`. Original operational DB/source tree were not modified by the browser steps.

**Backend server log evidence:** API log records OPTIONS+POST 201 for project creation, entity creation, CSV upload, and both review actions, followed by successful GET refreshes. No PDF endpoint request was logged.

**Status:** Browser-level CORS and CSV/review persistence pass. Overall QA-001 remains **VERIFICATION FAILED** until UI PDF upload support is implemented and independently retested; do not close the integrated bug on CORS/preflight or CSV evidence alone.


## QA-001 reconciliation after UI PDF fix ? 2026-12-09

The initial PDF rejection was valid for the pre-fix UI version. UI reports a fix (`apps/web/src/data/upload.ts`, `App.tsx`, `adapter.ts`) and unit/build results; the coordinator independently reloaded the hot-updated :5182 application and repeated a PDF upload through Sources.

- Browser POST `/api/v1/projects/a60367b1-7842-4686-94b2-0f3dca58a751/sources/upload-pdf` returned **201**. UI status: `PDF stored (succeeded). 1 of 1 pages contain extractable text. No claims were created.`
- Page listing and page 1 reads returned **200**. The page displayed `QA-001 PDF provenance verification for QA-PUMP-001; inspection temperature 26 degC.`, `Page 1 ? Complete`, locator `pdf_page`, extractor `pypdf 7.3.1`. PDF source SHA-256: `b85178e394b63d7dcd301ebda97765ce546cf02d4696e41da888e0bc173c27af`.
- Ctrl+R refresh followed by project selection and Sources navigation showed both PDF source entries with `1 / 1 pages with text`, the same source hash, and `Read extracted pages`; the PDF page view was re-opened and remained readable. The duplicate is because UI smoke test and coordinator retest each uploaded the same disposable fixture.
- Read-only SQLite check: `.qa-temp/pramrekha.db` contains 2 QA claims (both CSV, confirmed; `entity_id` NULL because fixture used `UI-101`, not registered `QA-PUMP-001`) and 3 QA sources (one CSV, two PDFs). PDF upload created no claims. Both PDF originals and the CSV are present in `.qa-temp/sources` with DB hashes matching bytes. Default `pramrekha.db` contains no project with QA project name; `data/source-files` has no QA-named files; default DB/data timestamps predate the browser run.
- Browser console contains Vite debug entries only; no CORS or runtime errors. Network shows PDF POST 201 and page GETs 200. API logs show the same upload/page GETs.

**Coordinator acceptance:** browser refresh, API connectivity, project/entity create, CSV candidate generation, claim review, CSV review persistence, PDF upload, page/provenance inspection, refresh persistence, and operational-data isolation all PASS on the tested version. **Dedicated QA thread acceptance remains pending**; exact-ID entity linking remains an untested follow-up. Do not re-run the full flow absent a code change or QA discrepancy.


## Migration checkpoint ? 2026-12-09

The coordinator's post-fix Integrated Browser run verified the core isolated workflow; see `QA-001 Integrated Browser run` above and the final browser checkpoint. The migration did not alter application data. Dedicated independent QA retest remains pending, including an exact CSV entity-identifier match case. Watchdog schedule is currently disabled pending verified rebinding to the new Master.


## Owner-directed direct-access regression ? 2026-12-09

The user explicitly directed removal of owner-token authentication. Removed it and tested an isolated no-auth stack. Detailed case evidence is in `BROWSER_QA_REPORT.md`. `localhost:5173` now opens the dashboard directly and targets isolated API `127.0.0.1:8013`; project/entity creation, CSV claim extraction and exact identifier linking, review, contradiction assessment, PDF page text, CSV download, and refresh persistence all passed. Browser network requests succeeded; a clean final browser tab had no auth/CORS/runtime errors. One earlier tab records the expected historical 401 from the stale API on :8000 and a temporary CORS error before CORS was reconfigured; these were resolved by pointing :5173 to the isolated API. The existing API :8000 was not restarted because its command uses repository cwd/default SQLite and could run migrations/seeding against the root DB.

Backend suite after removal: `python -m pytest -q` ? 24 passed, one Starlette/httpx deprecation warning. Frontend `npm.cmd run build` from `apps/web` ? passed (2,228 modules). Root DB was read-only inspected; counts, size and mtime match the prior audit record.
