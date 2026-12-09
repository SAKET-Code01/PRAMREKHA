# Browser QA Report

## Fresh post-remediation verification - 2026-12-09

This run supersedes older "current run" notes below.

**Environment:** Frontend `http://127.0.0.1:15189`, API `http://127.0.0.1:18029` (both loopback-only, Alembic migrated at startup). Disposable QA database and source storage under `.qa-temp/qa-final-verify/qa.db` and `.qa-temp/qa-final-verify/sources`. Protected root database `C:\Users\ASUS\.t3\projects\pramrekha\pramrekha.db` remained untouched (`118,784` bytes, mtime `2026-12-09 10:45:55 AM`).

| Case | Result | Verified evidence |
|---|---|---|
| Empty state & onboarding | PASS | Initial load displayed API-only empty state (`No user-created projects are available yet`), zero console errors, zero failed network requests. Created project `Browser QA 2026-12-09` (`27435885-98e0-44c1-8298-a8d1c53dfd35`) and entity `QA Pump 01` (`QA-PUMP-01`). |
| CSV upload, operating conditions, review & comparison | PASS | Uploaded `pump-a.csv` (`SHA-256 e76ba115...`, 2 rows, `operating_conditions={"load": "nominal"}` on row 2) and `pump-b.csv` (`SHA-256 207f483a...`). UI displayed `Conditions: load=nominal` on claim cards. Confirmed 68 degC (`pump-a.csv`) and 92 degC (`pump-b.csv`), evaluated pair -> `Contradicts` / `Pass` / `VALUE_CONFLICT` (`Temperature values differ by 24.00 °C; no engineering tolerance is inferred.`). |
| CSV cell provenance modal | PASS | `Open original CSV source` verified `A2`–`E2` cell locators (`verified`) and row 2 highlight. |
| PDF upload & page text extraction | PASS | Uploaded `pump-report.pdf` (`SHA-256 b0b335e2...`, `1 / 1 pages with text`). `Read extracted pages` displayed Page 1 `pypdf 7.3.1` `complete` text: `QA-PUMP-01 bearing temperature observed at 68 degC at nominal load.`. |
| Theme & project persistence across reload | PASS | Toggled to `light` theme and reloaded `http://127.0.0.1:15189/`; `data-theme="light"` and `pramrekha-project-id` (`27435885-98e0-44c1-8298-a8d1c53dfd35`) persisted. |
| Responsive layout (`390x844`) | PASS | Measured `innerWidth=390`, `scrollWidth=375` (zero horizontal overflow). |
| Live 15-point API E2E check | PASS | Disposable API script verified health, capabilities (`comparability-v2`), project/entity creation, CSV/PDF/TXT/XLSX/JSON/DOCX upload + claim authoring + provenance, confirm/defer/reject reviews, agreement/contradiction/unresolved/incomparable assessments, invalid media/CSV rejection (`415`/`422`), and DB activity records (`create_project`, `ingest`, `create_claim`, `review`, `assess`). |

## Earlier run - 2026-12-09

This current run supersedes older "current run" notes. Historical reports continue below and are not evidence for this run.

**Environment:** Frontend `http://localhost:5182`, API `http://127.0.0.1:8000`, backend PID 67120 bound to loopback. QA database and source files were under `.qa-temp/gemini-release-fcf1af52f37947b7b12a12cdd1721510`. All test records and files were synthetic. The protected root database was not opened.

| Case | Result | Fresh evidence |
|---|---|---|
| Startup and project/entity | PASS | Health API returned `ok`. Browser created project `Final recheck 2026-12-09` (`cc088783-0819-4fbe-b589-0d9dc53d194d`) and entity `QA pump` (`806f21f1-46f0-4c39-bfd6-3963d68a926d`). |
| CSV upload, review, assessment and source navigation | PASS | Three-row upload succeeded. Two claims were confirmed; missing-time 70 degC stayed pending. Selected 68 and 92 degC claims at the same timestamp returned Contradicts / Comparability Pass / VALUE_CONFLICT. The claim Open original CSV source action displayed row 2 with verified A2-E2 field locators. |
| PDF upload, page extraction and retrieval | PASS | Upload returned 201. Source `5089091a-2816-461f-b92c-b4f546960ce0`, filename `representative-engineering-evidence.pdf`, page 1 complete via `pypdf 7.3.1`. SHA-256 `63d6f03413ef4d5eb2ac5da9f72c3e5e049cd6cbe6c7e1541da674d51f11b410` matched stored bytes. `Download original` returned a 692-byte PDF (same size as upload). |
| PNG upload and provenance | PASS | Original `representative-engineering-evidence.png` stored successfully. UI hash `124732059c136414d8a17913001aea8a5585d750096abc0c7a17086dc02cefef` matched the stored source file. |
| External AI consent | PASS for rejection only | Clicking `AI analyze (external)` displayed a confirmation naming the PNG and hash. Rejecting it produced no `ai-extract` request. No provider request was attempted because the backend reports `requires_configuration`. |
| Refresh and theme persistence | PASS | After refresh, selected project ID persisted; switching to dark mode then reloading preserved dark theme and the project selection. |
| Responsive layout | PASS at one narrow viewport | At 390x844 CSS pixels, measured document width was 375 px and main content width 375.2 px; no horizontal overflow. |
| Screenshot | CAPTURED | `C:\Users\ASUS\.t3\userdata\browser-artifacts\browser-screenshot-localhost-mxgdcs8k-312c8ff3.png` |
| Full AI workflow | BLOCKED | No live accepted Gemini credentials; no AI observations or AI-generated claims were created. |

Browser console contained only Vite connection diagnostics during the reviewed interactions. Fresh browser/network evidence showed successful project, CSV, review, assessment and PDF upload API calls; user rejected image external processing before any AI call. This run verifies a synthetic local workflow, not AI extraction or public deployment security.

## Historical browser reports
## Direct local access and workflow run - 2026-12-09

**Purpose:** verify the owner-requested no-auth local workflow after removing auth.

**Environment:** frontend `http://localhost:5173`; API `http://127.0.0.1:8013`; database `.qa-temp/direct-access-qa-2026-12-09/qa.db`; originals `.qa-temp/direct-access-qa-2026-12-09/sources`. Both services bound to loopback. A fresh API process was started with explicit DB/source/CORS settings; the existing :8000 API was left running because it had no disposable DB override and startup can migrate/seed its configured DB.

| Case | Result | Evidence |
|---|---|---|
| Dashboard direct access | PASS | Fresh browser tab at `localhost:5173` opened the dashboard without token entry. Network requests to API `:8013` returned 200. Clean tab console contained only Vite connection debug. |
| Project and entity | PASS | Browser created project `Direct Access Verification` (id `6f5c5b64-f885-434c-8da8-738c2fd60b69`) and entity `Pump QA-01` / `QA-PUMP-01` (id `ad46047c-5567-41c8-b7fb-8ae60ff9d7c2`); both POSTs returned 201. |
| CSV and linking | PASS | `two-claims.csv` uploaded with HTTP 201 and generated claims 80 and 100 degC. Both exact `QA-PUMP-01` identifiers linked to the registered entity. |
| Claim review | PASS | Confirmed both claims in browser; each review POST returned 201 and the pending queue emptied. After page reload and project/entity re-selection, both remained confirmed. |
| Comparison | PASS | Browser POST returned 200; result `contradicts`, comparability `pass`, explanation states 20.00 ?C difference and no inferred engineering tolerance. |
| PDF and page provenance | PASS | `provenance.pdf` upload returned 201; browser showed one extractable page and no generated claims. Page 1 read returned 200 and displayed `Direct local access verification...80 degC`, locator `pdf_page`, extractor `pypdf 7.3.1`. |
| Source download | PASS | Browser downloaded `two-claims.csv`; download record size was 181 bytes. |
| Refresh persistence | PASS | Forced navigation/reload dropped in-memory selection; project/entity could be re-selected and confirmed claims, sources, PDF page metadata were present from API. |
| Operational DB isolation | PASS | QA actions used only the new `.qa-temp` DB/source directory. Root `pramrekha.db` was opened read-only after the run: 3 projects, 3 entities, 6 sources, 6 claims, 9 activities, 0 reviews, 2 assessments; 118,784 bytes; mtime remained `2026-12-09 10:45:55.540421` local. This matches the recorded prior audit metadata/counts. |

**Isolated DB after workflow:** 2 projects (one synthetic fixture, one QA project), 2 entities, 5 sources, 5 claims, 7 activities, 2 reviews, 1 assessment, 1 PDF page artifact; Alembic revision `0001_initial`.

**CORS setup note:** the first temporary 5183 browser attempt failed because the custom CORS list omitted that origin. The isolated API was restarted with explicit `localhost:5173` and `127.0.0.1:5173` origins. Fresh `localhost:5173` browser run then loaded the dashboard with no auth/CORS errors. The old API at :8000 remains untouched and may still have stale auth middleware in memory; the running requested frontend now targets the isolated no-auth API at :8013.

**Scope limit:** this is a Master-run acceptance, not a separate QA-thread sign-off. Do not label a separate QA assignment complete without its response.
