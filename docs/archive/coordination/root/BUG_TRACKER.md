# PRAMREKHA Bug Tracker

| ID | Severity | Bug / reproduction | Evidence | Owner | Fix | Retest status |
|---|---|---|---|---|---|---|
| BUG-001 | High before network exposure | Unauthenticated API can be reached by any process able to connect | Owner-approved direct local development; `tests/test_local_access.py`; loopback-only app command | Master | Keep all services on loopback; no LAN/public deployment | ACCEPTED FOR LOCAL DEVELOPMENT; deployment remains unsupported |
| BUG-002 | Medium | Locator metadata could be hidden when only locator kind present | Independent QA reported at `App.tsx`; later QA says fallback now shows kind/status | UI | Fallback implemented | REPORTED FIXED; QA says fixed; browser visual retest pending |
| BUG-003 | Medium | Upload body could be parsed/spooled before file-level read cap | Earlier independent QA | Backend | Route-scoped ASGI body cap plus declared/streamed limits and route/method regression tests | VERIFIED for application middleware: 15 tests pass independently; proxy limits and parser isolation remain open |
| BUG-004 | Low | Starlette/httpx TestClient deprecation warning | Latest pytest report | Backend/QA | Track compatible test client dependency update | OPEN; non-blocking |
| BUG-006 | High for PDF MVP workflow | Before fix, Sources/Workspace PDF selection yielded `Choose a file with the .csv extension.` and no PDF request; after UI fix, coordinator uploaded disposable PDF in Sources | Pre-fix UI/network reproduction; post-fix POST `/sources/upload-pdf` 201, page GETs 200, page text/hash visible and persisted on refresh; DB/source bytes match | UI | Type dispatch and PDF picker implemented using `adapter.uploadPdf`; no auto-created PDF claims | VERIFIED IN COORDINATOR BROWSER; dedicated QA thread retest pending |
| BUG-005 | High for isolated UI QA | UI :5182 CORS to API :8012 | Coordinator T3 browser: refresh and project/entity/CSV/review/PDF/page requests all successful with no CORS error | Backend | Exact dev-origin allowlist with regression coverage | VERIFIED in browser for exercised routes; retain CORS regression tests |
| BUG-007 | Medium | CSV claim remains unlinked when matching entity is registered after upload | `test_csv_claims_link_when_entity_is_created_after_upload`; full pytest 19 passed | Backend/Master | Preserve entity mention in CSV locator; on entity creation link only unlinked same-project claims with casefold exact match | FIX IMPLEMENTED; automated tests pass; independent browser retest pending |

New QA bugs must include exact steps, expected/actual, environment, logs/API/DB evidence, owner and acceptance criteria. Close only after independent retest.


## Watchdog verification addendum — 2026-12-09 02:50 IST

- **BUG-005 CORS:** API-level fix now verified on the running :8012 service: allowed origin localhost:5182 receives exact ACAO on preflight; unrelated origin is rejected without ACAO. Treat the CORS preflight portion as verified, but keep the user-visible browser issue open pending QA's Integrated Browser retest of UI :5182 → API :8012.
- **BUG-004 TestClient deprecation:** still open; warning reproduced in fresh 18-test run. Non-blocking; investigate compatibility before changing dependencies.


## Evidence reconciliation — 2026-12-09 02:52 IST

- **BUG-005:** supersede the old reproduction note that says the current allowlist only contains port 5173. Current persisted evidence and live preflight check show the API allows `http://localhost:5182` and rejects an unrelated origin. Retain the bug as **browser integration retest OPEN**, not as an unresolved CORS allowlist defect. QA-001 must confirm actual browser network requests and full workflow before closure.
- **BUG-004:** current fresh test run reproduces one Starlette/httpx TestClient deprecation warning; 18 tests pass. Non-blocking; investigate supported httpx2/TestClient compatibility in isolation before changing dependencies.

## QA-001 browser evidence ? 2026-12-09

- BUG-005 is resolved for tested browser routes: refreshed `localhost:5182` calls `127.0.0.1:8012`; project/entity/CSV/review requests succeed with no CORS errors. Do not conflate this with QA-001 overall acceptance.
- BUG-006 is the current blocking defect. The PDF rejection is entirely client-side; Backend received no PDF request. Preserve the browser message/network evidence in QA_REPORT.md.
- Isolated database and source files are in `.qa-temp`; operational DB/source timestamps unchanged.

## BUG-006 retest ? 2026-12-09

- UI reports code/tests/build; coordinator independently verified PDF POST 201, page text/locator, no claims, and refresh persistence on :5182 ? :8012. Dedicated QA retest remains assigned.
# Scheduled execution regression/status checkpoint — 2026-12-09 10:34 IST

- BUG-007/LINK-001 remains **VERIFIED by automated tests**: fresh full suite 19 passed; no browser exact-ID scenario was performed in this run.
- BUG-005 remains **VERIFIED for prior exercised coordinator browser routes**; no current CORS regression was observed because :5182 refused connection before requests.
- BUG-006 remains **VERIFIED in coordinator browser evidence after the UI fix**; this run could not retest due :5182 refusal and unverified active DB/source mapping.
- QA-001 is **BLOCKED in this run**, not because the browser tool is unavailable: tool available, navigation returned `ERR_CONNECTION_REFUSED`; process inspection was denied and environment mapping absent. No QA writes were made.



## Owner decision and direct-access retest ? 2026-12-09

BUG-001 is not a defect for the approved local-development scope: the owner explicitly requested no authentication. The API remains loopback/local-only; unauthenticated LAN/public exposure is not supported. Removed middleware and token UI. Local workflow was retested successfully on an isolated browser stack; separate QA-thread sign-off remains open.
