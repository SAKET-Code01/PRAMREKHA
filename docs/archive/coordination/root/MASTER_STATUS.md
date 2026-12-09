# PRAMREKHA Master Status

## Latest owner-directed execution ? 2026-12-09

**Local development status: VERIFIED on isolated stack.** Owner chose direct access with no authentication. API owner-token middleware and CLI, frontend token gate/injection, auth-only test fixtures, and auth modules are removed. `localhost:5173` now opens the dashboard and targets isolated `127.0.0.1:8013`; full browser workflow passed (project/entity, CSV/claims/linking, reviews, contradiction assessment, PDF page text, source download, reload). `python -m pytest -q`: 24 passed, one TestClient deprecation warning. Frontend build: passed, 2,228 modules. Root `pramrekha.db` was read-only inspected and its audit counts/size/mtime remained unchanged. Existing :8000 backend was deliberately not restarted because it may use root DB and runs migrations/seeding on startup; it can still have stale auth middleware in memory. Services remain local-only; do not expose over LAN/public network. Separate QA-thread sign-off remains pending.


Updated: 2026-12-09 10:34 IST | Health: **AT RISK**

Latest scheduled execution 2026-12-09 10:34 IST: added entity-link project-isolation regression; focused test **1 passed**, full `python -m pytest -q` **19 passed**, one existing Starlette/httpx deprecation warning. Integrated Browser tools are available; owned navigation to `localhost:5182` failed `ERR_CONNECTION_REFUSED`. Process inspection was denied and shell did not expose `PRAMREKHA_DATABASE_URL` / `PRAMREKHA_SOURCE_DIR`; `.qa-temp` cannot be verified as the active service target. No browser/API/database writes were made. Independent QA-001 is BLOCKED in this run. Created the missing capability-level dashboard and completion matrix. See dashboard, matrix, and QA checkpoint.

Prior checkpoint (superseded by the 10:34 IST update above): LINK-001 implemented and automated-verified; the then-current pytest count was 19. Browser/process availability and thread access have since been rechecked; see this run's QA and coordination evidence.

Watchdog: enabled every 5 minutes and bound to Master thread; scheduled task `scheduled-task:5fff1742-a2ed-4bdc-9356-f19b36c2a05e`. Each interval starts a run; it is not a continuously running process.

## Current milestone

Local MVP hardening and independent end-to-end acceptance. Product slice: user projects/entities, source-linked CSV claim review and deterministic assessment, original PDF retention and bounded born-digital page-text artifacts. This is not production-ready.

## Execution update — 2026-12-09

- Entity-link lifecycle reproduced by API regression: entity-before-upload exact case-insensitive linking is covered by `test_user_project_entity_csv_review_and_assessment_workflow`; entity-after-upload previously remained unlinked because CSV locator discarded the mention. Fixed by persisting `entity_mention` in the CSV cell locator and linking only matching unlinked claims when an entity is created. `python -m pytest -q`: **19 passed**, one existing Starlette/httpx TestClient deprecation warning.
- Independent browser retest is **BLOCKED** in this Master session: Integrated Browser `cua.getState()` reports `The browser access host is unavailable`; no browser acceptance is claimed. QA assignment attempt was rejected with `runtime_mode_escalation_denied` because the QA thread requires full-access beyond this caller.
- Security design request was delivered to Security; Architecture request failed because the recorded thread ID is no longer available (`thread_not_found`).
- Requirement source status remains **unverified/conflicting**: COORDINATION_REPORT says a file was found in Library, but the actual file is outside this session's accessible workspace and cannot be inspected. No recovered source or traceability matrix is claimed.
- D-15 technical note: current API persists born-digital extracted text by page and exposes a 1-based `pdf_page` locator; no passage offsets or geometric boxes exist, and no licensed fixture benchmark has been run. Quote/offset supports deterministic text replay but can drift with extractor version; geometry supports rendered-page navigation but adds coordinate/version complexity and weakens under OCR/layout changes. Combined page + text quote/offset now, with geometry optional later, is a recommendation for owner review only; D-15 remains OPEN.

## Verified versus reported

- Current owner-directed run supersedes the older :5182/:8012 QA status below: local no-auth workflow is verified on isolated UI `localhost:5173` → API `127.0.0.1:8013`; see the latest execution update and `NEXT_ACTIONS.md`. The QA thread's independent sign-off remains pending.
- QA-001 coordinator browser workflow on :5182 → :8012 previously passed project/entity creation, CSV review/refresh, PDF page provenance/refresh and isolated DB/source persistence after the PDF UI fix. Do not merge this coordinator result with the independent QA thread's later blocked attempt, which observed an empty projects list and two DB files and made no writes.
- Exact entity linking was subsequently covered by API regression tests (19-test checkpoint) and by the owner-directed isolated browser flow on :5173/:8013. A separate QA-thread retest remains outstanding.
- D-15 remains OPEN and owner-only: no PDF locator option has been approved.

- Repository README/architecture/contracts/security/research documents inspected in this cycle.
- Git branch `main`; working tree contains substantial untracked project directories and modified README. No cleanup/reset performed.
- QA Security independently reran `python -m pytest -q`: **15 passed**, one existing Starlette/httpx deprecation warning.
- Architecture reports isolated browser checks for main CSV/PDF workflows; dedicated QA audit is still assigned for broader reproduction.
- Browser availability is thread-scoped: coordinator preview status had no initialized tab (`available=false`), while Architecture successfully opened :5182 with `preview_open` and verified the app title. QA was given exact preview-open steps for its own session.
- Selected test mapping is verified from process launch configuration: UI PID 58668, Vite `VITE_API_BASE_URL=http://127.0.0.1:8012`; API PID 53996 launched with DB `.qa-temp/pramrekha.db` and source `.qa-temp/sources`. HTTP checks pass, but no browser workflow or persistence action has yet been verified. Separate :8011/:5181 stack will not be used for this QA run.
- CORS fix is implemented and loaded after API restart (PID 49260). Actual preflight from `http://localhost:5182` returns exact `Access-Control-Allow-Origin`; unrelated origin returns HTTP 400 without ACAO. Added regression coverage; `python -m pytest -q`: **18 passed**, one existing TestClient deprecation warning. This is not resolution of the user-visible issue until QA confirms browser connection and full workflow.
- Upload scope concern resolved by current code/tests: only POST project paths shaped as `{project_id}/sources/upload-csv` or `upload-pdf` are limited; unrelated route, extra segment, GET and PUT are tested as unaffected. QA Security independently reran all 15 tests. Proxy, slow-upload, concurrency and hostile parser isolation remain untested.
- API has no authentication/authorization; security review marks it local-demo only. README setup now explicitly binds uvicorn to `127.0.0.1` and warns against LAN/public exposure. This reduces accidental network exposure for the documented command but does not add authentication or prove firewall isolation.
- PDF extractor remains pypdf page text; no OCR/layout engine or automatic PDF claim authoring.
- Brand choices are pending project-owner approval.

## Main risks/blockers

1. No authentication/authorization: documented run is loopback-only; do not expose beyond trusted local use.
2. Upload cap needs independent QA against current source and tests; proxy limits and hostile parser isolation remain open.
3. QA browser verification is pending; Architecture proved the T3 preview works when initialized in that thread. QA must initialize its own preview session.
4. Original TECHgium statement/abstract are external and absent in checkout; requirement traceability is incomplete.
5. PDF locator D-15 and branding are owner decisions.

## Next actions

1. Master: keep upload route/method boundary tests current with API route changes.
2. QA: initialize preview on :5182 in its own thread, confirm UI runtime calls :8012, then verify full UI/API/DB workflow.
3. Backend: investigate TestClient warning while preserving 15 passing tests.
4. Security: complete auth/authz plan; Architecture to review before implementation.
4. UI: complete static/reproducible logo review; browser review when available, no unapproved identity changes.
5. Documents: benchmark only after licensed fixtures and locator target are agreed; pypdf remains baseline.
6. Research: **complete** ? [ORCHESTRATION_RESEARCH.md](ORCHESTRATION_RESEARCH.md) and [ORCHESTRATION_ARCHITECTURE.md](ORCHESTRATION_ARCHITECTURE.md) deliver the comparison, recommendations, citations and PRAMREKHA mapping. Evidence: checked-in docs. Gaps: preview unavailable; shared checkout has no guaranteed per-thread isolation; framework details are not version-pinned or runtime-validated.
7. Owner: decide PDF locator D-15 and brand decision sheet; provide original abstract/problem statement for traceability when convenient.

See `TASK_BOARD.md`, `THREAD_REGISTRY.md`, `DEPENDENCY_MAP.md`, `DECISION_LOG.md`, `BUG_TRACKER.md`, `QA_REPORT.md`, and `NEXT_ACTIONS.md`.

- Watchdog 2026-12-09 17:30 IST: current python -m pytest -q result **17 passed**, one Starlette/httpx deprecation warning. Source inspection confirms explicit local CORS origins for 5181/5182 and configurable override; QA browser retest and .qa-temp persistence remain pending.

- Watchdog 2026-12-09 17:35 IST: inspected all seven project registers and git status. Browser E2E remains pending; QA's own latest report was not available in this checkout cycle. No additional implementation action authorized by evidence; preserve isolated .qa-temp requirement. Verified project record inconsistencies (17 vs 18 test counts and stale CORS bug status) require source/report reconciliation next cycle.

- Watchdog 2026-12-09 17:40 IST: reviewed seven registers and git status; thread reports were not retrieved in this run. Coordinator browser unavailable per last recorded evidence; QA-001 remains IN PROGRESS and no browser result is claimed. CORS BUG-005 status is stale against documented implementation/preflight evidence; independent browser retest is still pending. Test suite count is inconsistent across records (15/17/18); reconcile with a fresh run next cycle. No safe unblocked code action identified; no source/data mutations performed.


- Watchdog 2026-12-09 02:50 IST: device SAKET-ROG16 reconnected and checkout inspected. Fresh `python -m pytest -q`: **18 passed, 1 Starlette/httpx deprecation warning** (0.61s). API :8012 health returned HTTP 200. Actual OPTIONS preflight to /api/v1/projects from `http://localhost:5182` returned HTTP 200 with exact `Access-Control-Allow-Origin: http://localhost:5182`; unrelated origin `https://unrelated.example` returned HTTP 400 and no allow-origin header. This confirms API-level CORS behavior only; integrated-browser workflow and .qa-temp persistence remain unverified. Git: branch main, last commit c98d115; README modified and numerous project files/directories untracked. No Git cleanup/reset performed. Thread-specific latest reports could not be queried through the available coordinator tools in this run; registry and persisted reports were used. No application data or databases were modified.


- Coordination checkpoint 2026-12-09 02:52 IST: current checkout re-run `python -m pytest -q` = **18 passed, 1 Starlette/httpx TestClient deprecation warning** (0.59s). Branch main, HEAD c98d115; README modified and .gitignore, project registers, apps/backend/branding/docs/packages/tests and requirements files remain untracked. No cleanup/staging/reset performed. Separate T3 thread histories were unavailable to this coordinator; no thread contact is claimed. QA-001 remains the single active integrated E2E lane; current browser-to-database acceptance remains unverified. See `COORDINATION_REPORT.md` for workstream statuses, evidence gaps, proposed improvements and prepared follow-up requests. Original TECHgium abstract is not present in the checkout; requirement traceability remains blocked. No app data/default DB/source was changed.


- Abstract alignment update 2026-12-09 02:53 IST: located the original `unified_multimodal_evidence_abstract.md` in the user's Library. Current implementation is a provenance-aware CSV/PDF vertical slice, not the full multimodal engine. Image/OCR, sensor time-series/anomaly segmentation, general text extraction, fuzzy/contextual cross-modal entity linking, populated timeline graph, PDF claim authoring, and calibrated confidence/ECE evaluation remain unimplemented. Missing-time abstention and deterministic CSV contradiction assessment are implemented/reported. Full alignment details are in `COORDINATION_REPORT.md`.


## QA-001 browser checkpoint — 2026-12-09

- Isolated stack exercised in T3 Integrated Browser: UI `http://localhost:5182/` ? API `http://127.0.0.1:8012` ? `.qa-temp/pramrekha.db` and `.qa-temp/sources`.
- PASS: refresh loaded the app; GET `/api/v1/projects`, `/ontology`, and `/capabilities` succeeded with no browser CORS errors. Project creation POST returned 201; entity registration POST returned 201.
- PASS: CSV uploaded through Sources; POST `/projects/{id}/sources/upload-csv` returned 201. UI showed 2 candidate claims pending review and source SHA-256 `10821397cbd0483d503591397d8920c1ba0d6f6181c82991516da19119a7c823`. Two confirm actions each returned 201. Refresh showed the project with 1 source, 1 entity, and 2 claims; isolated SQLite confirms both claims persisted as confirmed.
- FAIL: PDF upload through UI. Browser shows `Choose a file with the .csv extension.`; no `upload-pdf` request appears in network. This is client-side, before Backend receives a request. `apps/web/src/App.tsx` routes both file types through a handler that rejects non-CSV; Sources picker is CSV-only. The data adapter already exposes `uploadPdf`. UI fix assigned; Backend asked to verify API PDF contract only.
- Data isolation: project, entity, source, claims, and original CSV bytes are in `.qa-temp`; operational `pramrekha.db` and `data` timestamps were not changed by this run. No PDF source was persisted.
- QA-001 remains open / verification failed for the PDF acceptance path pending UI fix and browser retest. CORS browser connectivity is now verified separately from full feature acceptance.


## Master migration / final QA checkpoint ? 2026-12-09

- Durable migration package prepared at `MASTER_MIGRATION_HANDOFF.md`; new Master thread creation, source rename, specialist notices, and watchdog transfer still pending. Current schedule remains enabled every 300000 ms, bound to source Master; its last run was `failed`. Keep it active until a verified replacement is bound to the new Master.
- Coordinator independently retested the UI PDF fix using the isolated stack: upload POST 201, page list/read 200, visible source/page text/hash and no auto-created claims, refresh preserved the PDF source/page artifact. Browser console had only Vite debug messages. Full acceptance details are in `QA_REPORT.md`.
- Isolated DB has two QA CSV claims confirmed and unlinked because the uploaded CSV identifier was `UI-101`, not `QA-PUMP-001`; one CSV and two duplicate test PDF sources. Default DB has no QA-named project; no QA files under `data/source-files`; default DB/data timestamps predate QA.
- UI owner reports frontend unit tests 5 passed, production build exit 0, API suite 18 passed/one existing deprecation warning. These post-fix test results are worker-reported; coordinator browser evidence is independent.
- Overall health remains AT RISK for shared/public use: missing authentication/authorization, external original abstract unavailable, owner decisions D-15/D-16 pending. QA-001 remains VERIFICATION PENDING only for QA thread independent report and exact-ID linking case.


## Master migration checkpoint ? 2026-12-09

- Primary coordination moved to [Master](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:a25a62ad-02ce-45c7-a92b-ad999cdad1d8); source renamed [Master - Archived](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/b49c5aa8-ebc3-4a86-b26f-5e3bd38cbf1d), history preserved.
- The handoff file `MASTER_MIGRATION_HANDOFF.md` exists and was read by new Master.
- Specialist handoff messages were sent to UI, Backend, QA, Security, Research, Documents, Architecture, and Brand.
- Watchdog is **not active** at this checkpoint: old 300000 ms schedule is disabled and still bound to archived Master; replacement binding/enabled state must be verified by new Master.
- QA-001: coordinator verified the isolated browser workflow after the UI PDF fix. Independent QA report and exact entity-ID linking case remain pending.


## Master migration checkpoint ? 2026-12-09

- Primary coordination moved to [Master](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:a25a62ad-02ce-45c7-a92b-ad999cdad1d8); source renamed [Master - Archived](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/b49c5aa8-ebc3-4a86-b26f-5e3bd38cbf1d), history preserved.
- The handoff file `MASTER_MIGRATION_HANDOFF.md` exists and was read by new Master.
- Specialist handoff messages were sent to UI, Backend, QA, Security, Research, Documents, Architecture, and Brand.
- Watchdog is **not active** at this checkpoint: old 300000 ms schedule is disabled and still bound to archived Master; replacement binding/enabled state must be verified by new Master.
- QA-001: coordinator verified the isolated browser workflow after the UI PDF fix. Independent QA report and exact entity-ID linking case remain pending.
