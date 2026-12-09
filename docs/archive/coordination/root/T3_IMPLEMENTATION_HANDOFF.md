# PRAMREKHA — Complete Engineering Handoff for T3 Code
Date: 2026-12-09
Repository: C:\Users\ASUS\.t3\projects\pramrekha
Branch at audit: main
Purpose: preserve implementation history, verified evidence, unresolved risks, and a safe next-work plan.

## 1. Project intent and product boundary

PRAMREKHA is an evidence workspace for organizing source documents, extracting reviewable claims, preserving provenance, and evaluating whether claims can be compared before reporting compatibility or contradiction.

Current implementation is a local single-owner MVP:
- React + TypeScript + Vite frontend.
- FastAPI backend.
- SQLAlchemy persistence.
- SQLite default local database.
- Alembic migrations.
- CSV ingestion with claim extraction and row locators.
- Born-digital PDF text extraction with page locators.
- Human claim review.
- Deterministic comparability/assessment logic.

Do not describe the product as full multimodal extraction. OCR, image/drawing understanding, general PDF claim extraction, robust contextual entity resolution, calibrated confidence, populated timeline graph, and multi-user/production security are not implemented.

## 2. Changes already present before the latest security pass

### Persistence and migrations
- Added Alembic dependency and migration scaffold.
- Migration environment resolves the database URL from PRAMREKHA_DATABASE_URL rather than relying on alembic.ini default.
- App startup calls Alembic upgrade to head before seeding.
- Initial revision creates current SQLAlchemy metadata schema.
- Fresh disposable database upgrade and downgrade had previously passed.
- Copy of .qa-temp/qa.db was upgraded with row counts preserved: projects/entities/sources/claims/activities/reviews = 1/1/3/3/0/0.
- Root pramrekha.db was accidentally reached by the first migration experiment before URL precedence was fixed. alembic_version=0001_initial was added. The root DB was preserved; its prior state is unknown. Current inspected counts at the last audit: 3 projects, 3 entities, 6 sources, 6 claims, 9 activities, 0 reviews. Do not call it untouched.

### Existing application functionality
- Create projects and entities.
- Upload CSV files; retain source bytes and SHA-256; create pending claims and row provenance.
- Exact case-insensitive entity matching works both when entity exists before CSV upload and when created after upload.
- Review claims (confirm/reject/defer).
- Compare reviewed claims with deterministic checks and abstain when comparability prerequisites are unknown.
- Upload born-digital PDF and extract page text with page provenance; no automatic claims from PDF.
- Frontend reflects API-returned statuses and reasons; it must not invent assessments.

## 3. Security implementation added

### Backend authentication
Files:
- backend/core/auth.py
- backend/core/owner_token.py
- apps/api/main.py

Behavior:
- HTTP Bearer token required for all /api/v1/* requests except CORS OPTIONS preflight.
- /health remains public.
- Missing, malformed, invalid or revoked token returns 401 with code AUTH_REQUIRED.
- OpenAPI JSON route remains inside protected /api/v1/openapi.json.
- Swagger and ReDoc interactive docs disabled.
- CORS allows Authorization header; CORS middleware is intentionally outermost to expose auth error responses to browser code.
- Auth token is not stored in the repository.
- Default auth hash path: %LOCALAPPDATA%\PRAMREKHA\owner-auth.json; override with PRAMREKHA_AUTH_FILE.
- Raw token is generated with secrets.token_urlsafe(48); only SHA-256 hash is stored.
- Hash comparison uses hmac.compare_digest.
- On Windows, token file ACL is restricted to current account using icacls; provisioning fails closed if ACL setup fails.
- No token is currently provisioned for the real application.

CLI from repository root:
- python -m backend.core.owner_token provision
- python -m backend.core.owner_token rotate
- python -m backend.core.owner_token revoke

Provision prints token once. Copy it securely. Rotation invalidates old token immediately. Revocation removes auth file and disables protected API access until a new token is provisioned.

### Actor attribution
- backend/core/auth.py uses a ContextVar for current actor.
- Auth middleware sets actor to owner during authenticated request and resets context after request.
- ActivityRow and ReviewRow actor_id defaults now call current_actor_id instead of hardcoded local-demo-user.
- Tests now cover project-creation activity actor and review actor.

### Project consistency
- backend/modules/assessment/service.py rejects claim pairs from different project IDs before any assessment is recorded.
- backend/modules/assessment/api.py maps CROSS_PROJECT_CLAIMS to HTTP 409 with an accurate message.
- Missing claims remain HTTP 404.
- apps/api/main.py checks both /api/v1 and /api/v1/... paths; actual protected routes remain under /api/v1.

### Frontend authentication
Files:
- apps/web/src/data/adapter.ts
- apps/web/src/App.tsx

Behavior:
- Password field asks for owner token.
- Token remains in JS memory only; refresh clears it.
- API fetch calls attach Authorization bearer header.
- XHR upload progress calls attach Authorization header.
- Source download now uses authenticated fetch and Blob rather than a plain anchor request.
- Lock workspace clears in-memory token and UI data.
- No localStorage/sessionStorage persistence of token.

### Test isolation
File:
- tests/conftest.py

Important latest hardening:
- Tests set PRAMREKHA_DATABASE_URL to tests/.test-pramrekha.db.
- Tests set PRAMREKHA_AUTH_FILE to tests/.test-owner-auth.json.
- Tests now also set PRAMREKHA_SOURCE_DIR to tests/.test-source-files.
- This prevents upload tests from writing to the normal application source directory.
- Fixture cleans its test DB, test auth file, and newly generated test source files after the suite.

## 4. Latest test work and evidence

Latest completed backend run:
- python -m pytest -q
- 23 passed, 1 warning, 1.00s.
- Warning: Starlette TestClient warns that httpx integration is deprecated and recommends httpx2. Do not blindly upgrade dependencies; assess compatibility first.

Latest completed frontend run:
- npm.cmd run build from apps/web
- TypeScript build passed.
- Vite transformed 2,228 modules.
- Production build passed.

Additional tests added in latest pass:
- Protected OpenAPI route rejects empty Authorization.
- CORS preflight permits Authorization from configured Vite origin.
- ReviewRow actor attribution is owner.
- Cross-project claim comparison returns 409/CROSS_PROJECT_CLAIMS.
- Tests use isolated DB/auth/source paths.

A first run of the new tests had two failures due to test mistakes:
1. /api/v1 root is not an actual registered route; test now checks protected /api/v1/openapi.json.
2. CSV fixture accidentally contained literal backslash-n sequences; corrected to actual newline escapes.
A subsequent run passed all 23 tests.

Migration recheck:
- A fresh disposable DB successfully ran Alembic upgrade to 0001_initial.
- Verification script command had PowerShell quoting errors before it could print schema metadata.
- The disposable DB .qa-temp/handoff-migration-verify.db may still exist because the verification command aborted before downgrade/cleanup. Inspect that exact file. It is disposable and created for this check; verify revision, downgrade base, then delete it. Do not confuse with user DBs.
- Prior migration verification is documented in DATABASE_MIGRATION_REPORT.md and was successful on separate disposable DBs.

## 5. Running services and database safety

At latest process audit, these loopback processes existed:
- API PID 46708: Uvicorn port 8011.
- API PID 21124: Uvicorn port 8012.
- Vite PID 39076: port 5181.
- Vite PID 61724: localhost port 5182.
- Additional Node processes also existed; inspect before taking action.

Command lines did not expose per-process environment variables. Therefore the DB and source directory used by each active API process are still unknown. Do not stop or restart them until exact environment mapping is captured.

Databases previously inspected:
- root pramrekha.db: 3 projects, 3 entities, 6 sources, 6 claims, 9 activities, 0 reviews; alembic revision 0001_initial; 118,784 bytes at audit. Prior state unknown; preserve.
- .qa-temp/pramrekha.db: 2 projects, 2 entities, 6 sources, 5 claims, 7 activities, 2 reviews.
- .qa-temp/qa.db: 1 project, 1 entity, 3 sources, 3 claims, 0 activities, 0 reviews.
- .qa-temp/migration-validation.db: 2 projects, 2 entities, 6 sources, 5 claims, 7 activities, 2 reviews.
- tests/.ui-onboard-001.db: 2 projects, 2 entities, 4 sources, 5 claims, 5 activities, 2 reviews.
- tests/.test-pramrekha.db is now the test DB and is cleaned by the test fixture.

Do not:
- git reset/clean.
- Delete or overwrite any pre-existing DB/source folder.
- Run migrations against root or an unidentified DB.
- Restart existing services before identifying their PRAMREKHA_DATABASE_URL, PRAMREKHA_SOURCE_DIR and VITE_API_BASE_URL.
- Bind Uvicorn to 0.0.0.0 or expose the app to LAN/public network.

## 6. Current limitations and honest status

- Single-owner local token only; not production-grade identity or multi-user auth.
- No per-user project tenancy/roles; the token grants access to all projects in this local instance.
- Same OS user/process can access the token file and application memory.
- No remote recovery, MFA, session expiry, CSRF model for cookie auth, or deployment hardening.
- Existing live processes have not been restarted; new auth code is not active in them.
- Independent browser acceptance has not been performed.
- Playwright and Puppeteer are not installed in apps/web node_modules at last dependency check.
- Proxy upload limits, slow uploads, concurrency/resource exhaustion, parser isolation, and resource limits remain unverified.
- CSV provenance currently does not independently record every source cell; D-14 owner decision remains.
- PDF locator strategy (page only vs text offset/geometry/combined) needs D-15 owner decision.
- Branding choice pending D-16.
- Original TECHgium abstract/source file still needs direct inspection and requirement traceability.

## 7. Next implementation plan — execute in this order

### P0 — close current verification loop
1. Inspect and safely finish cleanup of .qa-temp/handoff-migration-verify.db only if it is the disposable DB created in this pass. Verify revision then downgrade base, remove only this exact file.
2. Re-run pytest and npm build after any code edits.
3. Update SECURITY_IMPLEMENTATION_REPORT.md, NEXT_STEPS.md, DATABASE_MIGRATION_REPORT.md, BROWSER_QA_REPORT.md with current accurate status; remove stale statement that source downloads are unfinished.
4. Inspect git diff and untracked files; do not commit unless owner asks.

### P0 — prove runtime security without touching existing data
5. Create a brand-new disposable DB and source directory with unique names under .qa-temp.
6. Generate a test-only owner token using PRAMREKHA_AUTH_FILE pointing to a new disposable auth JSON file. Never print/store this token in the report.
7. Start a separate API on a free loopback port (e.g. 8025) with explicit PRAMREKHA_DATABASE_URL, PRAMREKHA_SOURCE_DIR and PRAMREKHA_AUTH_FILE.
8. Start a separate Vite dev server on a free port (e.g. 5190) with explicit VITE_API_BASE_URL pointing to that API.
9. Verify unauthenticated API request returns 401; valid token returns 200; /health returns 200; OPTIONS preflight succeeds; OpenAPI is protected.
10. Browser E2E is pending. If no browser automation is available, use a documented manual checklist and mark browser E2E as NOT RUN, not passed.
11. Test create project, create entity, upload CSV, review claim, compare claims, upload/read PDF, authenticated download, refresh persistence, and invalid token.
12. Stop only the disposable API/Vite processes created in this isolated run. Preserve all existing services.

### P1 — security design hardening
13. Add tests for token revoke/rotation against running TestClient (old token denied, new token accepted).
14. Add tests for actor attribution on assess activities.
15. Confirm every API route is under auth middleware, including future routers. Add route inventory test.
16. Add test that all project-scoped operations reject cross-project entity/source/claim references. Review all endpoints for IDOR-style project mismatch, not just assessment comparison.
17. Ensure auth configuration errors fail closed with a controlled 503 rather than leaking a traceback or turning all requests into unhandled 500s.
18. Review token-file ACL behavior on Windows; verify only current user can read it.
19. Add rate limiting / brute-force controls only if needed for local threat model; do not add complexity without justification.

### P1 — upload safety
20. Review backend/core/request_limits.py and upload handlers.
21. Add limits for streamed body size, file count, filename normalization, parser time/memory, and temp-file cleanup.
22. Test malformed/oversized CSV/PDF, slow client, concurrent uploads, duplicate filenames, and commit failure rollback using isolated source dirs.
23. Do not claim proxy limits until a reverse proxy is actually used and configured.

### P1 — migration quality
24. Add automated migration tests that create fresh DB and copy an existing disposable DB, upgrade, verify all row counts, and downgrade only the fresh test DB.
25. Ensure app startup and Alembic CLI always resolve the same explicit DB URL.
26. Avoid destructive downgrade on any user DB.

### P2 — product/requirements
27. Inspect authoritative TECHgium problem statement file directly.
28. Map each requirement to implemented / partial / not implemented / deferred evidence.
29. Obtain owner decisions D-14 CSV locator, D-15 PDF locator, D-16 branding before implementing those product decisions.
30. Prioritize user-visible evidence review and provenance before adding OCR, graph UI, or model-based extraction.

## 8. Instructions to T3 Code

Read this file fully before changing code. Then:
- Inspect the current repository state and git status.
- Treat all existing untracked files and databases as user data.
- Do not reset, clean, delete, overwrite, migrate, or seed any existing DB.
- Do not restart existing services until DB/source environment mapping is proven.
- Continue only from the prioritized plan above.
- Use disposable DB/auth/source paths for every new test.
- After each implementation slice, run backend tests and frontend production build.
- Record exact commands, outcomes, warnings, file paths, and known limitations.
- Distinguish implemented, tested, browser-verified, and production-ready; never conflate them.
- Stop and report if a change would require modifying an unidentified DB or deleting existing data.
