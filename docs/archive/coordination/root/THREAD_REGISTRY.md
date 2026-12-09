# PRAMREKHA Thread Registry

## Scheduled execution thread reconciliation — 2026-12-09 10:34 IST

Specialist thread replies were read with `t3_thread_list` and `t3_thread_read` this run. QA latest reply reports an empty project list in its owned browser while `.qa-temp` contains `pramrekha.db` and `qa.db`; it made no writes and requires DB reconciliation. Backend confirms PDF endpoint contract and records a differing observed project list; no PDF upload was performed. Security auth design is proposal-only pending owner choices (token lifecycle, role model, migration/backfill). Architecture preserves coordinator PASS separately from independent QA. UI reports PDF dispatcher and brand visual checks from prior runs. Documents confirms LINK-001 behavior has no blocker but notes value-cell locator does not separately locate identifier field (D-14). Research reports no new assignment; benchmark awaits owned/licensed fixtures and D-15. Fresh test count for this checkout is 19 passed; prior thread count 17 is stale for this snapshot. Current QA tool outcome and service-mapping failure are in `QA_REPORT.md`.

## Latest Master execution update — 2026-12-09

- QA browser assignment attempt rejected by T3 policy (`runtime_mode_escalation_denied`; QA requires full-access beyond caller mode). Browser host unavailable; no new browser acceptance claimed.
- Security auth/authz request delivered; response not yet observed.
- Architecture send/read with registry ID returned `thread_not_found`; availability must be re-established.
- LINK-001 fix and automated verification completed; details in task board and QA report.

Updated: 2026-12-09 (migration checkpoint). Status is based on the latest inspected thread messages; a running/completed turn is not proof that its task passed.

**Completed deliverables (ORCH-01):** [ORCHESTRATION_RESEARCH.md](ORCHESTRATION_RESEARCH.md) compares orchestration patterns and primary framework sources; [ORCHESTRATION_ARCHITECTURE.md](ORCHESTRATION_ARCHITECTURE.md) records the recommended T3 operating model and PRAMREKHA thread mapping. Evidence is the two checked-in documents. Gaps: browser preview unavailable; T3 shared checkout lacks guaranteed per-thread worktree isolation; framework capabilities are design-level and not version-pinned/runtime-validated.

| Thread | Role / scope | Current assignment and verified work | Dependencies / tools | Activity |
|---|---|---|---|---|
| [Master](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:a25a62ad-02ce-45c7-a92b-ad999cdad1d8) | Cross-thread control, task board, independent acceptance | New primary coordinator; migration run active/completed, watchdog binding still to verify. | T3 thread tools, shared checkout | Active |
| [Master - Archived](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/b49c5aa8-ebc3-4a86-b26f-5e3bd38cbf1d) | Archived historical Master | Source history preserved; renamed after new Master creation. No longer primary authority. | Read-only historical context | Archived |
| [Backend](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/c8dbe8ad-fde6-4cb5-859f-7cf7839df6d7) | API/backend implementation and integration | Upload cap implemented; 15 tests reported and independently rerun by Security. | Shared checkout, pytest | Active implementation owner |
| [QA](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:792ff649-c0ad-404a-8589-08b38fc2bcb0) | Independent integrated-browser E2E and bug loop | Test onboarding, uploads, review, persistence, errors, themes, responsive states and upload limits using disposable data. Route failures to owners; retest. | Integrated Browser, isolated DB/source directory; depends on running app | Active; browser availability uncertain |
| [UI](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:4bac146a-3048-4c9c-8a2b-f5aaba19bf80) | Frontend UX and responsive behavior | Static SVG review documented; visual browser matrix not verified. | Integrated Browser; coordinates with QA | Needs visual review |
| [Brand](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:18e0a992-930e-4f47-9fe2-d154a02322ef) | Identity research and assets | Decision sheet prepared; all identity choices remain proposed. | Project-lead approval; UI handoff | Complete pending owner decision |
| [Architecture](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/8bc05365-ef6f-4104-8004-123d7fd96f74) | Architecture decisions, integration status and master research | v0.10 records upload-cap tests (13 pass), PDF research handoff, D-15 open. | Shared checkout; owner decision for D-15 | Active |
| [Documents](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:bcb8192b-7e09-4b3d-9a38-f8a7ecf13712) | PDF extraction research and evaluation | pypdf baseline recommendation; benchmark protocol and human-reviewed PDF draft contract delivered. No benchmark run. | Licensed fixture corpus; D-15 decision | Research deliverable complete |
| [Security](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:10734359-379f-4a7d-8cb9-026d0ee65e1d) | Independent security and regression review | Auth absent; upload cap reviewed and 15 tests independently rerun. | Read-only source/test review | Active follow-up |
| [Duplicate QA (settled)](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:608847cb-fd4b-4829-8130-3e1e78389e4b) | Duplicate initial QA audit | Interrupted before final report; settled to avoid duplicate work. | None | Settled |
| [Research](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:dac20e3b-8842-44e2-bf74-a2361cf67d8e) | Agent coordination and orchestration research | ORCH-001 delivered two cited documents and registry/status handoff. | Primary-source research | Complete |

## Capability report

**Available and tested:** shared repository read/write; Git status/diff; thread history reads; direct thread messages; top-level thread creation; thread rename; preview status tool (returns browser unavailable); project web search; local shell and pytest/build commands.

**Available but not yet tested:** integrated browser interaction for this coordination thread, automated scheduled monitoring, isolated worktree binding for every project thread.

**Unavailable at audit:** T3 preview reports `available=false`; original abstract and TECHgium statement are not in this repo. Browser E2E therefore depends on browser host availability in the QA thread.

**Owner action required:** decide brand approval and PDF locator D-15. No additional permission is needed for read-only review or reversible documentation/thread organization.

## Role gaps

No dedicated Backend, Evidence, Research, or Security thread exists. Master currently owns backend implementation; Documents owns extraction research; QA Security combines independent security review. Create specialist threads only when a concrete independent assignment justifies the added coordination cost.

## Orchestration research

The [Research](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:dac20e3b-8842-44e2-bf74-a2361cf67d8e) thread completed ORCH-001. Its deliverables are `ORCHESTRATION_RESEARCH.md` and `ORCHESTRATION_ARCHITECTURE.md`; the recommended operating model is coordinator-led, artifact-first, sequential acceptance, and selective parallelism. The documents are present in the shared checkout. Framework claims are not runtime-validated here; preview remains unavailable.


## Control transfer checkpoint ? 2026-12-09

- New primary thread created: [Master](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:a25a62ad-02ce-45c7-a92b-ad999cdad1d8). Its initial migration run confirmed handoff and project records; scheduled-task transfer was not completed in that run because it reported it could not access the deferred scheduler tools. A follow-up asks it to retry directly from its own thread context.
- Source thread was renamed and retained as [Master - Archived](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/b49c5aa8-ebc3-4a86-b26f-5e3bd38cbf1d); history is intact.
- All eight active specialist threads (QA, Backend, Security, Research, Documents, Architecture, Brand, UI) received actual handoff messages and scoped follow-ups; delivery started successfully. No replacement specialist threads created.
- Watchdog record `scheduled-task:5fff1742-a2ed-4bdc-9356-f19b36c2a05e` is currently disabled, interval 300000 ms, still bound to the archived source. Replacement schedule remains unverified; do not claim continuous monitoring until new Master verifies an enabled replacement.
- QA-001 coordinator browser workflow completed; dedicated QA retest and exact-ID entity-link test remain pending.


## Owner direction supersedes earlier security assignment ? 2026-12-09

The project owner explicitly rejected token authentication for the current development stage and directed direct local access. Do not implement or assign owner-token auth. Keep any security concerns documented as deployment boundaries: bind to loopback and do not expose publicly or on LAN. Current backend suite is 24 passed; frontend build passes. Master-run browser evidence and the still-pending separate QA-thread status are recorded in `QA_REPORT.md`; no specialist reply is inferred here.
