# PRAMREKHA Coordination Report

**Checkpoint:** 2026-12-09 02:52 IST  
**Overall:** AT RISK — backend/API tests pass; integrated browser-to-database acceptance remains outstanding.  
**Scope:** Current checkout and persisted project records only. Separate T3 thread histories were not accessible through the tools available in this run; no thread was contacted or changed.

## Evidence baseline

- Device `SAKET-ROG16` is Online.
- Checkout: branch `main`, HEAD `c98d115`; README modified and project files/directories untracked. No Git cleanup, reset, staging or commit performed.
- Fresh `python -m pytest -q`: **18 passed, 1 Starlette/httpx TestClient deprecation warning** (0.59 s).
- Persisted project records report API-level CORS preflight success for `http://localhost:5182`, unrelated-origin rejection, and selected isolated mapping UI :5182 → API :8012 → `.qa-temp/pramrekha.db` / `.qa-temp/sources`. This run did not independently recheck browser interaction or persistence.
- Existing UI/integration records describe an earlier disposable browser walkthrough covering project/entity creation, CSV upload/review/comparison, missing-time abstention, PDF page-text read, and theme persistence. Those are historical reported results, not a fresh QA retest of the current CORS-fix checkout.
- No original TECHgium abstract/problem statement file was found at the expected checkout root. Current product alignment is therefore assessed against the named problem theme and architecture proposal, not a line-by-line source trace.
- No upload, database write, source-file mutation, or default-data operation was performed.

## Workstream coordination

| Workstream | Latest verified status | Completed / evidence | Pending / blocker | Next action |
|---|---|---|---|---|
| Master | Coordination records exist; thread messages unavailable | Status, task, dependency, decision and bug registers inspected; 18-test run reproduced | Fresh specialist-thread updates unavailable; some records contain stale 15/17 counts and conflicting historical browser claims | Reconcile all counts to 18 current tests; request dated owner-thread evidence; keep one QA E2E lane |
| UI / Implementation | Implemented vertical slice; production build historically reported PASS | API-backed project/entity onboarding, CSV/PDF upload, claim review, pair assessment, PDF page text; error/locator states and themes documented in `docs/ui/IMPLEMENTATION_STATUS.md` | Current visual responsive matrix and browser regression after CORS fix not verified in this run; no auth/search/audit/graph/PDF authoring/OCR | UI thread to report current commit/files, latest build, browser review and unresolved UX/API contract gaps; avoid duplicate E2E testing owned by QA |
| Testing / QA | **One active E2E workstream: QA-001** | Current backend suite 18 passed; CORS preflight HTTP evidence; older disposable E2E results documented | Current browser run against :5182→:8012 and database/source persistence not freshly verified; browser state is thread-scoped | QA owns one reproducible end-to-end matrix: browser action → API request/response → `.qa-temp` DB/source diff → refresh/reload; capture artifacts and exact build/commit |
| Research / Architecture | ORCH-001 research deliverables present; architecture proposal substantial | `ORCHESTRATION_RESEARCH.md`, `ORCHESTRATION_ARCHITECTURE.md`, domain/API contracts, PDF research, integration and security reviews exist | Framework claims are design-level; original abstract absent locally; D-15 open; no licensed evaluation corpus | Research/Architecture provide a requirement-to-feature/test matrix after source abstract supplied; identify contract gaps without creating parallel implementation |
| Documents / PDF | pypdf born-digital page text baseline implemented | Original PDF retained; SHA-256, page artifacts, 1-based page locator, extractor/version and explicit no-text/partial states described | No OCR/layout benchmark; PDF claim authoring blocked by D-15; licensed fixtures absent | Prepare benchmark only after licensed corpus and D-15 decision; do not introduce OCR or auto-claims |
| Security | Local-demo-only gate | Upload cap and route scope tests; security review documents auth gap and residual risks | No authentication/authorization; actor is fixed local-demo identity; proxy/slow upload/parser isolation/concurrency untested | Deliver reviewed auth/RBAC/project-scope/actor/audit plan; no public exposure |
| Branding | Proposal prepared, not approved | Decision sheet and SVG family present | Owner has not approved logo, palette, name derivation/pronunciation, descriptor, font/script | Owner decision; UI must keep brand marked proposed until approval |

## Alignment with project intent

The current implementation is aligned with the evidence-workspace core: source retention, source-linked structured CSV claims, registered entities, explicit review, deterministic comparison, and bounded PDF page-text retrieval. The system correctly keeps PDF page text separate from canonical claims and abstains when identity/time is unknown.

Alignment is **partial**, not fully demonstrated against the original TECHgium abstract: that source is absent from this checkout and cannot be cited or mapped requirement-by-requirement. Current implementation does not yet provide OCR/image/drawing understanding, PDF claim authoring, graph projection, audit UI, search, multi-user identity, or production security. Do not pitch these as implemented multimodal capabilities.

## Concrete improvement backlog

1. **Architecture:** freeze versioned DTO/error/pagination contracts; add Alembic migrations before schema evolution; maintain explicit module boundaries; use capability discovery for unavailable processors; do not add a graph database until traversal need is measured.
2. **Evidence traceability:** retain immutable source bytes/hash and versioned extraction activities; strengthen locator replay checks; add per-field CSV locators for entity, predicate, unit and timestamp; expose verified/unverified/stale locator state and source hash in review.
3. **Claim extraction:** keep extracted candidates distinct from human assertions and derived claims; preserve raw value/text alongside normalized typed values; use schema-validated extraction drafts; no PDF auto-canonicalization.
4. **Entity linking:** exact normalized identifier matching is a safe MVP baseline; add candidate/ambiguous states, alias evidence and human confirmation before fuzzy/probabilistic linking; enforce normalized uniqueness at DB level before concurrency.
5. **Provenance:** replace fixed `local-demo-user` actor with authenticated principal before shared use; append immutable review/activity events with input/output IDs, software/version, parameters digest, timestamps and actor.
6. **Review workflow:** preserve confirm/correct/reject/defer/reopen history; require reasons for reject/defer; surface unresolved identity/time/unit/locator issues; stale source or extractor versions should trigger re-review.
7. **Assessment:** keep comparability gate separate from relation; persist rule-set version and reason parameters; keep unknown distinct from zero/pass; treat tolerance as domain-approved policy, not a universal constant; confidence remains null until calibrated.
8. **Reliability:** retain request caps but add reverse-proxy limits, slow-upload/concurrency tests, parser worker isolation/resource ceilings, DB migration/backup-restore tests, and cleanup/retry idempotency checks.
9. **Evaluation:** build a versioned, licensed synthetic/owned corpus with gold labels; measure extraction precision/recall, entity-link precision/recall, locator correctness, abstention quality, contradiction/support accuracy, reviewer agreement, latency, memory and failure rates. Split by document/source to avoid leakage; publish per-case traces and regression thresholds.

## Critical bugs and decisions for Master

- **BUG-001 / D-12:** no auth/authz; local-demo only; block shared/public exposure.
- **BUG-002:** locator-kind fallback reported fixed; visual/browser retest still needed.
- **BUG-003 / D-13:** application request cap tests pass historically; proxy and hostile parser isolation remain open.
- **BUG-004:** one TestClient deprecation warning remains in fresh 18-test run; investigate compatibility, do not blindly bump dependencies.
- **BUG-005:** CORS preflight is HTTP-level verified for :5182, but user-visible browser connectivity remains unverified; keep E2E acceptance open.
- **D-14:** decide whether CSV claim needs per-field cell locators.
- **D-15:** owner must choose PDF quote/offset, geometry, or both; no option approved.
- **D-16:** branding pending owner approval.
- **REQ-001:** original TECHgium abstract/source needed for traceability.

## Specific follow-up requests (prepared; not sent)

- **Master:** “Please provide your latest checkpoint, current blockers, and changes since the last shared status. Confirm the active QA-001 owner and prevent parallel browser E2E runs. Reconcile all test counts/status records to current evidence.”
- **UI/Implementation:** “Report latest commit/files, frontend build result, implemented vs incomplete screens, current browser availability, and any UI/API contract mismatches. Do not duplicate QA-001 end-to-end testing; focus on implementation/visual review.”
- **QA/Testing:** “Run the single QA-001 acceptance pass on UI :5182 → API :8012 using only `.qa-temp`. Capture browser console/network, API results, DB/source before-after evidence, refresh persistence, and exact test cases. If preview unavailable, mark browser cases BLOCKED with tool error; do not write to default DB/source.”
- **Research:** “Provide requirement-level traceability assumptions and evidence gaps; distinguish verified implementation from proposed future scope. Identify evaluation metrics and licensed fixture needs; do not claim abstract alignment until the original abstract is supplied.”
- **Architecture:** “Review current contracts against implemented code; list only concrete schema/migration/provenance gaps, confirm D-14/D-15 consequences, and propose a minimal ADR sequence.”
- **Documents:** “Confirm pypdf baseline behavior and proposed PDF draft/locator contract; list required licensed fixtures and acceptance metrics. Keep benchmark blocked until corpus and D-15 are resolved.”
- **Security:** “Return an actionable auth/authz design with principal, project scope, session/CSRF/CORS, audit actor, migration and tests. Separately enumerate proxy, slow-upload, concurrency and parser-isolation controls. No implementation until approval.”

## Required input to close traceability

Provide the original TECHgium abstract/problem statement file or paste its full text. To inspect actual separate-thread progress, provide exported/pasted latest messages or thread reports for Master, UI, QA, Research, Architecture, Documents and Security. The registry contains thread links and older summaries, but live thread histories were not available to this coordinator in this run.


## Original abstract located and alignment update — 2026-12-09 02:53 IST

The original `unified_multimodal_evidence_abstract.md` was found in the user's Library (not in the checkout). It defines the project as a multimodal evidence engine for text, images, tables and time-series; unified entities/events/attributes/temporal context; extracted-versus-inferred ClaimRecords; exact claim-level source pointers; cross-modal entity resolution; timeline alignment; conflict detection only for same resolved entity/time/comparable terms; confidence calibration (including ECE on held-out annotations); and demonstrations for missing data, ambiguous names, unit differences and disagreement.

**Alignment assessment against the actual abstract:**
- **Aligned / implemented slice:** evidence-first workspace; original CSV/PDF retention and SHA-256; CSV row/value locators; PDF page-text artifacts with extractor/version; explicit source-linked claims; project/entity registration; human pending/confirm/reject/defer review; deterministic pair assessment; conflict remains visible; unknown time abstains with `TIME_UNKNOWN`; confidence is not fabricated (null/uncalibrated).
- **Partial:** typed entities/claims/measurements and temporal fields exist in contracts, but current implemented product slice is mostly structured CSV plus born-digital PDF page text. Entity matching is exact normalized identifier, not fuzzy/contextual cross-modal resolution. Time alignment is limited; no event timeline UI. Evidence locators are not yet full exact sentence/table-cell/sensor-index coverage. Inference ClaimRecord lifecycle is a contract direction, not a complete implemented pipeline.
- **Not implemented:** image inspection/object detection, OCR, sensor time-series ingestion/anomaly segmentation, general text NER/relation extraction, contextual/fuzzy entity resolution, populated temporal knowledge graph, PDF claim authoring, calibrated confidence/ECE evaluation, and full cross-modal disagreement demonstrations.
- **Important product framing:** current deliverable is a defensible provenance-aware CSV/PDF MVP vertical slice, not the full multimodal engine promised by the abstract. Avoid claiming image/time-series processing or calibrated confidence.

This abstract was retrieved from Library file `unified_multimodal_evidence_abstract.md`, modified 8 Dec 2026. The full requirement-by-requirement map remains to be created in the project after the owner approves requirement IDs and acceptance scope. See `COORDINATION_REPORT.md` for the implementation gap list and workstream follow-ups.
# Scheduled execution reconciliation — 2026-12-09 10:34 IST

Follow-up 10:34 IST: extended the after-upload entity-link regression to upload the same identifier mention into a second project and verify it remains unlinked. The first attempt failed `CSV_INVALID` because the test fixture encoded literal backslash-n sequences; after correcting the fixture, the focused test passed and `python -m pytest -q` passed **19 tests** with one existing deprecation warning.

- **VERIFIED:** Current code/test tree passes `python -m pytest -q`: 19 passed, one existing deprecation warning.
- **VERIFIED:** LINK-001 implementation stores the identifier mention and links only exact case-insensitive matches to unlinked same-project claims; automated coverage includes entity-before-upload and entity-after-upload plus unrelated mentions.
- **VERIFIED:** Integrated Browser tools work in this thread, but opening owned UI :5182 failed with `ERR_CONNECTION_REFUSED`.
- **BLOCKED:** Current process-to-DB/source mapping. `Get-CimInstance Win32_Process` returned Access denied; `PRAMREKHA_DATABASE_URL` and `PRAMREKHA_SOURCE_DIR` are not in this shell environment. `.qa-temp` files exist, but active service use is unverified. No browser/API write was attempted.
- **PREVIOUSLY REPORTED:** Coordinator browser acceptance after the PDF UI fix is recorded in `QA_REPORT.md`; it does not replace QA thread independent acceptance.
- **UNVERIFIED:** Original TECHgium source access and requirement traceability remain inconsistent across older records; no abstract was located in the current checkout.
- **OWNER DECISION REQUIRED:** D-15 PDF locator and D-16 branding remain open.
- **Specialist replies read this run:** QA reports the browser had an empty project list while `.qa-temp` contained `pramrekha.db` and `qa.db`; no write was made. Backend confirms the PDF API contract, says its observed project list differs from old coordinator IDs, and recommends no TestClient dependency change until `httpx2` is validated. Security's local owner-token proposal is design-only and awaits three owner choices (token lifecycle, owner-only vs roles, Alembic/backfill). Architecture confirms earlier coordinator PASS must remain distinct from blocked independent QA. UI reports the PDF dispatcher fix and brand responsive review complete in their own earlier runs. Documents finds no blocker for LINK-001 behavior but notes its `csv_cell` locator points to the value, while `entity_mention` is supplemental metadata; richer identifier-cell provenance is D-14. Research has no new assignment; PDF benchmark awaits owned/licensed fixtures and D-15.
- **Thread coordination:** Accessible specialist threads were read; no new handoff or assignment was needed. The QA thread is completed and reports a concrete DB/project-list discrepancy, not a passing independent retest.
- Durable evidence now appears in `MASTER_PROGRESS_DASHBOARD.md` and `PRODUCT_COMPLETION_MATRIX.md`; next action is isolated service recovery and mapping confirmation.

