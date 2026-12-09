# PRAMREKHA Progress Dashboard

Updated: 2026-12-09 10:34 IST. Evidence labels distinguish this checkout's fresh evidence from earlier coordinator reports.

## Release position

**AT RISK; local demo only.** Authentication/authorization and tenant isolation remain release blockers for shared/public use. No public deployment or untrusted-user use is supported.

## Current work lanes

| Lane | State | Evidence / limitation | Next action |
|---|---|---|---|
| Entity linking (LINK-001) | VERIFIED in automated tests | Focused regression and fresh full suite pass: 19 passed, one Starlette/httpx deprecation warning. Tests cover before/after upload, case-insensitive match, unrelated mention, and identical mention in another project. | Preserve coverage; independent browser exact-ID scenario remains outstanding. |
| UI/API/DB acceptance (QA-001) | BLOCKED in this run | Integrated Browser is available; owned preview navigation to `http://localhost:5182/` returned `ERR_CONNECTION_REFUSED`. Process inspection returned Access denied; shell env did not expose `PRAMREKHA_DATABASE_URL` or `PRAMREKHA_SOURCE_DIR`. `.qa-temp` exists, but service-to-disposable-data mapping cannot be verified. No writes made. | Start/identify the isolated UI/API services; verify their process mappings to `.qa-temp`, then run QA. |
| CSV/PDF MVP | PREVIOUSLY REPORTED PASS for coordinator browser run | `QA_REPORT.md` records CSV review, PDF upload/page text/provenance and persistence in the coordinator's isolated browser run. This run did not reproduce it. | QA thread independently reconcile and accept; resolve exact-ID case. |
| Security | VERIFIED blocker | `docs/architecture/SECURITY_REVIEW.md` and `BUG_TRACKER.md` state authentication/authorization are absent. | Security plan and independent tests before shared/public exposure. |
| Requirement traceability | UNVERIFIED / BLOCKED | Records conflict about original abstract availability; no abstract is present in this checkout. | Provide an accessible original abstract and map requirements to evidence. |
| PDF locator D-15 / branding D-16 | OWNER DECISION REQUIRED | Decision records and handoff documents preserve these as pending. | Owner decision before expanding locator/brand scope. |
| CSV identifier field provenance D-14 | OPEN / OWNER OR ARCHITECTURE DECISION | LINK-001 stores identifier mention as supplemental locator metadata; current `csv_cell` still points to value column. Documents thread found no LINK-001 blocker but notes the identifier cell lacks its own locator. | Decide whether exact per-field CSV evidence is required; then add a separate locator without changing entity matching semantics. |

## Latest execution evidence

- `python -m pytest -q tests/test_api_workflow.py::test_csv_claims_link_when_entity_is_created_after_upload` — **1 passed**, one existing warning (2026-12-09 10:34 IST).
- `python -m pytest -q` — **19 passed**, one existing `StarletteDeprecationWarning`, 0.67s (2026-12-09 10:34 IST).
- Fixture debugging: initial regression attempt returned HTTP 422 `CSV_INVALID` because the test byte string contained literal `\\n` sequences instead of CSV line breaks. Corrected fixture; focused and full suites now pass.
- Browser `preview_status` — tool available; prior tab unclaimed. A separate owned tab was opened for port 5182; navigation failed with `ERR_CONNECTION_REFUSED`.
- `Get-CimInstance Win32_Process ...` — failed with `Access denied`; no process mapping verified.
- Current shell environment — no visible `PRAMREKHA_DATABASE_URL` or `PRAMREKHA_SOURCE_DIR`.
- No application/database/source writes or Git cleanup performed.

See [PRODUCT_COMPLETION_MATRIX.md](PRODUCT_COMPLETION_MATRIX.md), [QA_REPORT.md](QA_REPORT.md), and [NEXT_ACTIONS.md](NEXT_ACTIONS.md).
