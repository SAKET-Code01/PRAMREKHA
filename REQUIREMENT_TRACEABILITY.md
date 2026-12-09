# Requirement Traceability — 2026-12-09

The original TECHgium statement/abstract has not been directly inspected in this workspace. Project records conflict about a Library copy; do not treat that report as verified source. The table below maps only requirements explicitly stated in the user-provided project context; it is not a substitute for the original submission.

| Requirement | Implementation | Evidence/test | Gap | Status |
|---|---|---|---|---|
| Create projects/entities | FastAPI projects/entities APIs and UI forms | API workflow tests; previous coordinator browser report | Independent browser retest pending | Implemented; browser acceptance pending |
| Upload CSV and generate claims | CSV parser, original retention/hash, row/value locator | `tests/test_api_workflow.py`; 24-test suite | Per-field source cell coordinates incomplete (D-14) | Implemented; partial provenance |
| Link claims to entities | Casefold exact ID before upload; retroactive link after entity creation | Existing and new API workflow regression tests | Browser validation pending | Automated verified |
| Human claim review | Confirm/reject/defer API and UI | API tests; prior coordinator browser report | Independent browser persistence retest pending | Implemented; browser acceptance pending |
| Compare evidence; preserve contradictions/unknowns | Deterministic assessment API | API tests for contradiction and unknown time | Policy tolerance is demo-only; not calibrated | Implemented, scoped demo policy |
| PDF source provenance | Retain original/hash and extract born-digital page text | API tests and prior coordinator browser report | No OCR/layout/table extraction or PDF claim creation; D-15 open | Partial |
| Local development access without login | FastAPI API routes and React frontend use no authentication; services should bind to loopback | `tests/test_local_access.py`; isolated browser run on 2026-12-09 | No protection from other local processes; no LAN/public deployment | Implemented and locally verified; deployment intentionally limited |
| Independent end-to-end workflow | Earlier coordinator run only | QA report | Current process DB mapping ambiguous; no current independent browser pass | Blocked/pending |
