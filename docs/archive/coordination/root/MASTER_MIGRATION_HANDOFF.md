# PRAMREKHA Master Migration Handoff

**Prepared:** 2026-12-09 (Asia/Kolkata)  
**Purpose:** Move coordination to a fresh `Master` T3 thread without resetting work.  
**Persistent source of truth:** this handoff plus `MASTER_STATUS.md`, `TASK_BOARD.md`, `THREAD_REGISTRY.md`, `NEXT_ACTIONS.md`, `BUG_TRACKER.md`, `QA_REPORT.md`, and `DECISION_LOG.md`.

## 1. Project identity and objective

### Original problem statement and abstract

The original TECHgium problem statement and exact submitted abstract are **not present in the repository**. `README.md` explicitly says the supplied abstract and full research master are external; architecture materials reference `PROJECT_2_FINAL_RESEARCH.md` and `unified_multimodal_evidence_abstract.md` as external source documents. Do not recreate or quote them from memory. Project-owner action REQ-001 is to provide the original source or a stable accessible link.

The best available project summary, which must be treated as a summary rather than the authoritative abstract: PRAMREKHA is intended to help engineers review whether evidence about an asset or condition is mutually consistent across engineering documents and structured records, preserve source provenance, align claims to entities and time, identify comparable/conflicting/unresolved evidence, and support human review. The long-term commitment described by current architecture includes multimodal inputs; the current MVP handles CSV and born-digital PDF text only.

### Intended solution and current boundary

A local-first engineering evidence review workspace. Preserve immutable source originals and hashes; extract typed, source-linked candidate claims from structured CSV; extract bounded page text from PDFs without automatically creating canonical claims; require human review; use deterministic identity/time/unit/comparability checks that abstain when prerequisites are unknown; display traceable provenance and review history. It is not a truth oracle, chatbot, CMMS replacement, or automatic maintenance decision-maker.

### Architecture / stack

- Frontend: React + TypeScript + Vite (`apps/web`).
- API: FastAPI + Pydantic + SQLAlchemy modular monolith (`apps/api`).
- Local persistence: SQLite; uploaded originals are stored outside static serving under a configured source directory.
- PDF extraction: pypdf, born-digital page text, versioned page artifacts and page locator; OCR/layout/table extraction is not implemented.
- CSV: deterministic schema (`entity_id,predicate_id,value`; optional `unit,timestamp`); extracted rows become candidates needing review.
- Entity linking: casefold-normalized exact identifier only; ambiguity/unmatched identity remains unresolved.
- Assessment/comparability: deterministic and model-independent; unknown identity/time/scope/unit abstains.
- API: `/api/v1`; explicit CORS allowlist, no wildcard; upload cap is restricted to exact POST CSV/PDF source upload paths.
- Security: local-demo only. No authentication, authorization, tenancy, migration tooling, or production security boundary. Documented backend bind is loopback only.

### Implemented / deferred scope

Implemented locally: project/entity onboarding; CSV source retention, candidate claim generation, pending review and confirm/reject/defer actions; deterministic assessment paths; PDF original retention, pypdf page text/read API; source hashes and locators; CORS configuration and exact-origin regression; route-scoped upload size middleware; UI theme/navigation/API views.

Not implemented / future: authentication/RBAC/tenant isolation; Alembic migrations; PostgreSQL deployment operations; OCR/scanned pages, layout/tables, images/drawings/BIM; PDF-to-claim authoring; calibrated confidence; populated general knowledge graph; background processing; production deployment and security controls.

## 2. Current state (verified checkpoint)

### Phase and health

Current milestone: local MVP integration hardening and independent end-to-end acceptance. Overall health remains **AT RISK** for any shared/public use because auth/authz and deployment controls are absent, the exact source abstract is missing, dedicated QA has not signed off, and several owner decisions remain open. The isolated core browser workflow now passes in the coordinator session after the UI PDF fix; QA thread retest is still pending.

### Current QA-001 browser evidence

Exact stack exercised: UI `http://localhost:5182/` ? API `http://127.0.0.1:8012` ? DB `.qa-temp/pramrekha.db` ? originals `.qa-temp/sources`. The Vite runtime browser requests target :8012. Alternate :5181/:8011 stack was not used.

Coordinator's T3 Integrated Browser run:

1. Refresh frontend: PASS; API-backed workspace loaded.
2. GET `/api/v1/projects`, ontology, capabilities: PASS (200); no CORS/fetch errors in browser console.
3. Create disposable project: PASS (POST 201), ID `a60367b1-7842-4686-94b2-0f3dca58a751`.
4. Create entity: PASS (POST 201), ID `85babbb0-b2fb-4cde-8f5f-0a4ac82ad85f`, identifier `QA-PUMP-001`.
5. CSV upload: PASS (POST `/sources/upload-csv` 201). UI showed 2 pending claims, source SHA-256 `10821397cbd0483d503591397d8920c1ba0d6f6181c82991516da19119a7c823`.
6. Claim review: PASS for two Confirm actions, each POST `/claims/{id}/reviews` returned 201. SQLite shows both candidate claims persisted with `review_status='confirmed'`.
7. Refresh: PASS; project/source/entity/claim data persisted. Browser project list reflected 1 CSV source, 1 entity and 2 CSV claims before PDFs were uploaded.
8. PDF upload: initial pre-fix reproduction failed client-side with `Choose a file with the .csv extension.` and no PDF request. UI fixed the shared dispatcher/picker. Coordinator then independently uploaded the disposable PDF through Sources: POST `/api/v1/projects/a60367b1-7842-4686-94b2-0f3dca58a751/sources/upload-pdf` returned 201. UI showed PDF stored/succeeded, 1/1 pages with text, and explicitly no claims created.
9. PDF inspection: PASS. Read extracted page action fetched `/sources/{id}/pages` and `/pages/1` (200); visible text: `QA-001 PDF provenance verification for QA-PUMP-001; inspection temperature 26 degC.` Page 1 complete, locator kind `pdf_page`, extractor pypdf 7.3.1.
10. Refresh after PDF: PASS. Both PDF source records and page count remained in Sources list; DB contains two PDF originals because UI owner smoke-tested once and coordinator independently uploaded once. Both carry the same fixture SHA-256 `b85178e394b63d7dcd301ebda97765ce546cf02d4696e41da888e0bc173c27af`. No PDF claims were created; QA project has two CSV claims only.
11. Operational data isolation: PASS for checks performed. Read-only query of default `pramrekha.db` finds zero project names matching this QA project; default DB counts are 3 projects / 3 entities / 6 sources / 6 claims. No `qa001-*` files exist under `data/source-files`; default DB and `data` directory modification timestamps predate this test. All QA rows/files are in `.qa-temp`.

Important test limitation: the CSV fixture contained `entity_id=UI-101`, while the created entity identifier is `QA-PUMP-001`. The system correctly stored two **unlinked** claims, which were reviewed/confirmed. Exact-identifier linkage was not tested as PASS; next QA cycle should use a matching ID fixture.

Dedicated QA thread was explicitly asked to independently retest after the UI fix. Do not mark QA-001 finally APPROVED until its report reconciles the same browser/API/DB evidence and exact-identifier linking case.

### Test suite/build evidence

After the UI fix, UI owner reported `npm.cmd test`: 5 passed; `npm.cmd run build`: exit 0; `python -m pytest -q`: 18 passed, one Starlette/httpx TestClient deprecation warning. These are worker-reported for the post-fix code snapshot; coordinator has not rerun them after the last UI edit. Prior coordinator observation: browser API traffic and exact statuses above. Existing known warning is non-blocking; no dependency upgrade authorized without compatibility evidence.

### Bugs / risks

- BUG-005 CORS origin issue: resolved for tested browser routes. Initial root cause was missing exact :5182 dev origin; CORS is not authorization.
- BUG-006 PDF UI dispatch: root cause was `.csv`-only handler/picker mismatch although `adapter.uploadPdf` and API endpoint existed. UI reports the fix; coordinator browser has now independently verified upload/read/refresh. Keep QA retest pending until QA thread reports.
- BUG-004 Starlette/httpx deprecation warning: open, non-blocking.
- BUG-001 auth/authz absent: local-demo only, do not expose beyond loopback/trusted local use.
- Upload boundary does not test proxy limits, slow uploads, concurrency, hostile parser isolation.
- PDF D-15 locator policy, brand selection, exact original TECHgium source remain owner dependencies.

### Repository / Git checkpoint

- Branch: `main`.
- Latest/only recorded commit: `c98d115 Initial commit` (`git log -5 --oneline` showed no later commit).
- Working tree has substantial uncommitted state: `README.md` modified and `.gitignore`, project docs, `apps/`, `backend/`, `branding/`, `tests/`, requirements, and other materials untracked. Do not reset, clean, overwrite or bulk-stage this work. No destructive Git operation was run.
- Migration document itself is a new file and will also be uncommitted.

## 3. Decisions, pending owner actions, and traceability

### Decision log summary

| ID | Decision | Status / evidence |
|---|---|---|
| D-01 | React/TS/Vite + FastAPI modular monolith + SQLite for local MVP | Implemented; recorded in `PRAMREKHA_MVP_ARCHITECTURE.md`. |
| D-02 | Keep pypdf for bounded born-digital page text | Adopted; no benchmark supports switching. |
| D-03 | Casefold-normalized exact identifier linking; no fuzzy auto-link | Adopted; unmatched/ambiguous remains unresolved. |
| D-04 | Deterministic comparability; unknown identity/time abstains | Adopted; model-independent. |
| D-05 | Upload size cap only on exact POST CSV/PDF upload routes | Implemented and regression-tested; scope evidence in `tests/`. |
| D-06 | API is local-demo only until access boundary exists | Active security gate; README loopback binding is not auth. |
| D-15 | PDF claim locator: quote/offset and optional geometry/versioning | Open owner decision; Architecture recommendation is not approval. PDF extraction page artifact currently provides page locator. |
| D-16 | Brand family, palette, tagline, pronunciation, fonts | Open owner decision; no identity asset approved. |

Other owner dependencies: supply original TECHgium statement/submitted abstract for requirement traceability; approve/revise/reject the branding decision package.

### Requirement traceability limits

`REQ-001` is blocked until the original source is provided. Do not invent requirement IDs or novelty claims. Available requirements and evidence are summarized in `PRAMREKHA_MVP_ARCHITECTURE.md`, domain/API contract documents, `MASTER_STATUS.md`, and current QA report. Implementation-to-test matrix must be completed only against the official source.

### Proposals not yet implemented

PostgreSQL operational deployment, Alembic migrations, auth/RBAC/tenancy, OCR/layout/images/BIM, PDF claim authoring, confidence calibration, generalized graph database and async worker processing are proposals/stages, not completed features. No blockchain or extra model is part of the current design.

## 4. Specialist thread registry and live assignments

Thread status was read from T3 on 2026-12-09. A completed run is not proof of task acceptance. Send migration notices only after the destination Master thread exists.

| Current name / thread link | Responsibility and latest evidence | Active / pending task, blocker | Exact next action |
|---|---|---|---|
| **Master (source/archive candidate)** [`b49c5aa8?`](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/b49c5aa8-ebc3-4a86-b26f-5e3bd38cbf1d) | Coordination authority; source repository. | Migration in progress. | New Master must read this file and project records; old thread is to be renamed `Master - Archived` only after new thread exists. |
| **UI** [`mcp:4bac?`](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:4bac146a-3048-4c9c-8a2b-f5aaba19bf80) | Frontend owner; fixed BUG-006 with file-type dispatch, PDF picker, progress/API errors, source page text preview; reported 5 unit tests and Vite build passing. | Dedicated QA acceptance pending; branding visual checks also pending. | Send changed-file/test evidence to new Master; do not duplicate PDF implementation. Later finish 16/24/32/48px two-theme sidebar review when scheduled. |
| **Backend** [`c8dbe8ad?`](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/c8dbe8ad-fde6-4cb5-859f-7cf7839df6d7) | FastAPI/CORS/upload cap; current backend thread. | Asked to confirm PDF upload API contract with `.qa-temp/qa001-provenance.pdf`; no backend edit unless a direct failure is reproduced. Deprecation investigation also remains. | Report `upload-pdf` API/schema/provenance evidence and warning recommendation; preserve passing tests. |
| **QA** [`mcp:792ff?`](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:792ff649-c0ad-404a-8589-08b38fc2bcb0) | Independent Integrated Browser E2E. Its older report was blocked at project creation before CORS fix. | Independent full retest assigned; exact matching entity identifier still untested. | Retest isolated UI/API/DB path after fix; verify PDF upload/page text/source hash/reload/no claims; test CSV matching `QA-PUMP-001`; report console/network/API/DB and operational path proof. |
| **Research** [`mcp:dac20?`](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:dac20e3b-8842-44e2-bf74-a2361cf67d8e) | Orchestration research ORCH-01 complete; documents delivered. | No active implementation; research sources not runtime/version validated. | Send migration acknowledgement and concise status; await concrete scoped research task. |
| **Documents** [`mcp:bcb?`](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:bcb8192b-7e09-4b3d-9a38-f8a7ecf13712) | PDF technology comparison, pypdf baseline, fixture benchmark protocol and human-review contract delivered. | No licensed fixture set; benchmark deferred; D-15 open. | Confirm handoff and remain idle on benchmark until corpus/license + locator decision are resolved. |
| **Security** [`mcp:107343?`](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:10734359-379f-4a7d-8cb9-026d0ee65e1d) | Independent upload-cap/security review and practical auth/authz proposal delivered. | Auth plan proposal only; no code. Local-demo-only gate remains. | Send migration acknowledgement, point to auth plan, state threats/migrations/route tests; await Architecture review before implementation. |
| **Architecture** [`8bc05365?`](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/8bc05365-ef6f-4104-8004-123d7fd96f74) | Architecture master, integration records, D-15 handoff; previously independently reran upload cap tests. | Must reconcile docs against current PDF UI/browser results; owner D-15 unresolved. | Update integration state with coordinator browser and worker report evidence; keep D-15 owner-only. |
| **Brand** [`mcp:18e0?`](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:18e0a992-930e-4f47-9fe2-d154a02322ef) | Brand brief, research register, asset family, UI token handoff, lead decision sheet delivered. | Visual review not approved; owner selection/identity decisions pending. | Confirm migration and point owner to `branding/lead-decision-sheet.md`; no app integration without owner approval. |
| **Duplicate QA (settled)** [`mcp:608?`](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:608847cb-fd4b-4829-8130-3e1e78389e4b) | Redundant initial QA audit; settled. | No assignment. | Keep settled; do not reactivate unless a distinct need is established. |

Relevant project files: `MASTER_STATUS.md`, `TASK_BOARD.md`, `THREAD_REGISTRY.md`, `NEXT_ACTIONS.md`, `BUG_TRACKER.md`, `QA_REPORT.md`, `DECISION_LOG.md`, `DEPENDENCY_MAP.md`, `PRAMREKHA_MVP_ARCHITECTURE.md`, `docs/architecture/INTEGRATION_STATUS.md`, `docs/architecture/SECURITY_REVIEW.md`, `docs/research/PDF_EXTRACTION_RESEARCH.md`, `branding/lead-decision-sheet.md`, and orchestration docs.

## 5. Active execution state and next milestone

### P0 lane: QA-001 independent acceptance

Do not start a parallel end-to-end workflow in UI or Architecture. QA thread owns its independent retest; coordinator browser evidence is already saved in `QA_REPORT.md` and this handoff. Acceptance:

- Use UI `localhost:5182` ? API `127.0.0.1:8012` ? `.qa-temp` only.
- Refresh and record `GET /api/v1/projects`, with no CORS errors.
- Create/use disposable project and entity; use a CSV whose `entity_id` exactly matches `QA-PUMP-001`; verify claims/linkage and human review.
- Upload PDF using actual file picker; verify POST 201; inspect page text/source ID/page locator/extractor and original download; no canonical claim creation.
- Refresh, confirm CSV/PDF source, claim review status and PDF page text persist in isolated DB/files.
- Verify default DB/source paths remain unchanged; use read-only queries and isolated records only.
- Provide PASS/BLOCKED per acceptance item, browser console/network, API server log, DB/source evidence, and build/test revision.
- Current project contains 2 confirmed CSV claims with `entity_id=NULL` due intentional mismatch in the uploaded sample; 3 QA sources total (one CSV, two identical disposable PDFs), 2 total project entities including seeded demo entity. Keep this data in `.qa-temp`; do not clean it during migration.

### Other unblocked work

- Backend: PDF endpoint contract confirmation and deprecation warning recommendation.
- Security/Architecture: review auth/authz plan and define owner approval boundary; no implementation until design accepted.
- Architecture: update integration report and maintain D-15 as owner decision.
- Research/Docs: no duplicate benchmark work until license/corpus and D-15 are resolved.
- Branding: keep proposals unapproved pending owner decision.

### Test/environment facts

- Isolated backend PID was reported as 49260 at :8012; isolated UI PID 58668 at :5182. Both were running at last check. API launched with `PRAMREKHA_DATABASE_URL=sqlite:///C:/Users/ASUS/.t3/projects/pramrekha/.qa-temp/pramrekha.db` and `PRAMREKHA_SOURCE_DIR=C:/Users/ASUS/.t3/projects/pramrekha/.qa-temp/sources`; Vite uses `VITE_API_BASE_URL=http://127.0.0.1:8012`.
- Do not assume port pairs. Verify active process/env config and browser runtime requests before any new test.
- Backend regression command: `python -m pytest -q` (UI owner most recently reports 18 passed, one warning; do not treat as Master rerun post-fix).
- Frontend tests: from `apps/web`, `npm.cmd test` (UI reports 5 passed).
- Frontend production build: from `apps/web`, `npm.cmd run build` (UI reports exit 0).

### Watchdog schedule and transfer gate

Existing task: `scheduled-task:5fff1742-a2ed-4bdc-9356-f19b36c2a05e`, title `PRAMREKHA watchdog (5 min)`, interval 300000 ms, enabled, `freshSession=true`, currently bound to the old Master thread. Its prompt is the autonomous engineering execution controller: inspect records/repo, then implement authorized work, run tests, preserve data, update persistent records, and do not stop at reports. Last recorded status was `failed`; inspect the reason. Keep it enabled while the new Master creates and verifies an equivalent task bound to itself. Only after new task status is confirmed enabled and bound to new thread may the old task be disabled. Do not run duplicate enabled watchdogs longer than necessary.

## 6. Operational authority and rules to inherit

The new Master inherits full project control and Supreme Authority responsibilities; project owner retains ultimate control. The new Master must coordinate roadmap/workstreams, issue measurable tasks, resolve authorized bugs, independently inspect/reproduce important results, approve/reject/return work with evidence, and maintain persistent records. Implementation, independent verification, and final acceptance remain distinct.

- No evidence, no approval; worker completion report is not approval.
- Inspect source/diff/API response/DB behavior appropriate to the claim. UI acceptance requires Integrated Browser interaction; persistence requires read-only DB/source verification; bug fixes require retest/regression.
- Keep statuses exact: BACKLOG, READY, ASSIGNED, IN PROGRESS, BLOCKED, IMPLEMENTED, VERIFICATION PENDING, VERIFICATION FAILED, REVISION REQUIRED, VERIFIED, APPROVED, REJECTED.
- Every task has one accountable owner, dependencies, expected output, acceptance criteria, actual verification, next action.
- Continue after a milestone; do not wait for user to say ?continue? when work is authorized. Do not claim background activity outside the real 5-minute schedule.
- Protect working tree and user data. Inspect Git status/diff first. Never reset/clean/overwrite unrelated work. Use `.qa-temp`; no destructive DB cleanup, production writes, public deployment, or irreversible actions without owner approval.
- Do not present proposed branding, research recommendations, or external abstracts as approved/implemented. Do not decide D-15 or brand selections for owner.
- Report only actual messages sent, thread actions, command output and browser evidence. If direct thread communication becomes unavailable, provide copy-ready tasks and continue independent work.

## 7. Migration execution checklist

This file is the durable handoff; repository has not been reset or committed. Before old thread is archived, the new Master must:

1. Read this document plus `MASTER_STATUS.md`, `TASK_BOARD.md`, `THREAD_REGISTRY.md`, `NEXT_ACTIONS.md`, `BUG_TRACKER.md`, `QA_REPORT.md`, `DECISION_LOG.md`, `DEPENDENCY_MAP.md`, and current `git status`.
2. Verify new thread name/link exactly `Master` and record that link in `THREAD_REGISTRY.md`.
3. Send each specialist thread its new Master link and exact next action; record messages/acknowledgements honestly.
4. Create the 5-minute watchdog bound to the new Master, verify enabled/bound/300000ms, then disable the old task.
5. Rename old source thread `Master - Archived` and leave its history intact.
6. Resume with QA retest; do not restart the already passed browser path unless code changes or QA finds a discrepancy.

At preparation time, new thread creation, old thread rename, specialist notices, and watchdog transfer are **not yet completed**. Update this section with verified T3 tool results after each action.


## 10. Migration execution update ? 2026-12-09

- New primary Master thread created: [Master](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:a25a62ad-02ce-45c7-a92b-ad999cdad1d8). It read this handoff and project records.
- Original Master source renamed to [Master - Archived](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/b49c5aa8-ebc3-4a86-b26f-5e3bd38cbf1d); its historical conversation was preserved.
- Handoff messages with scoped next steps were sent to QA, Backend, Security, Research, Documents, Architecture, Brand and UI. Delivery was accepted/started by T3.
- Watchdog discrepancy: current scheduler listing reports old task `scheduled-task:5fff1742-a2ed-4bdc-9356-f19b36c2a05e` disabled, `everyMs=300000`, `freshSession=true`, bound to old source thread. The earlier checkpoint that said enabled was inaccurate. A replacement bound to the new thread is not yet verified; no continuous execution is claimed. New Master must retry schedule creation from its own thread and verify before treating watchdog transfer complete.
- Shared checkout is unchanged by migration; branch `main`, HEAD `c98d115`, modified README and numerous untracked files remain. No reset, cleanup, staging, or data deletion occurred.
- QA-001 coordinator evidence is recorded in `QA_REPORT.md`; independent QA retest remains outstanding. Test project and all test artifacts remain under `.qa-temp`.
- Outstanding owner dependencies: original TECHgium statement/abstract (REQ-001), PDF locator choice (D-15), brand identity approval (D-16).


## 10. Migration execution update ? 2026-12-09

- New primary Master thread created: [Master](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:a25a62ad-02ce-45c7-a92b-ad999cdad1d8). It read this handoff and project records.
- Original Master source renamed to [Master - Archived](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/b49c5aa8-ebc3-4a86-b26f-5e3bd38cbf1d); its historical conversation was preserved.
- Handoff messages with scoped next steps were sent to QA, Backend, Security, Research, Documents, Architecture, Brand and UI. Delivery was accepted/started by T3.
- Watchdog discrepancy: current scheduler listing reports old task `scheduled-task:5fff1742-a2ed-4bdc-9356-f19b36c2a05e` disabled, `everyMs=300000`, `freshSession=true`, bound to old source thread. The earlier checkpoint that said enabled was inaccurate. A replacement bound to the new thread is not yet verified; no continuous execution is claimed. New Master must retry schedule creation from its own thread and verify before treating watchdog transfer complete.
- Shared checkout is unchanged by migration; branch `main`, HEAD `c98d115`, modified README and numerous untracked files remain. No reset, cleanup, staging, or data deletion occurred.
- QA-001 coordinator evidence is recorded in `QA_REPORT.md`; independent QA retest remains outstanding. Test project and all test artifacts remain under `.qa-temp`.
- Outstanding owner dependencies: original TECHgium statement/abstract (REQ-001), PDF locator choice (D-15), brand identity approval (D-16).
