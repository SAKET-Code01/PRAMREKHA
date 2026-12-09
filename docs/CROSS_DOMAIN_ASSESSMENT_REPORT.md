# Cross-Domain Assessment Remediation Report

Date: 2026-12-09

## 1. Original Four Failures

Before remediation, `python -m pytest -q` reported **77 passed, 4 failed** (1 `StarletteDeprecationWarning`), with all 4 failures in `tests/test_scenario_assessments.py`:

| Scenario ID | Domain | Previous Failure | Root Cause |
|---|---|---|---|
| `MECH-MATCH-001` | mechanical | Expected `compatible_nonidentical` (`VALUE_EQUIVALENT`), got `no_direct_relation` (`DUPLICATE_EVIDENCE`) | `tests/test_scenario_assessments.py` uploaded both matching observations in a single CSV file (`source_id` matched on both rows), causing `backend/modules/assessment/service.py` to classify them as single-source duplicate evidence rather than two independent corroborating sources; `tests/scenarios/domain_scenarios.json` also omitted distinct `source` labels on `MECH-MATCH-001`. |
| `MECH-OPERATING-001` | mechanical | Expected `unresolved` (`OPERATING_CONTEXT_MISMATCH`), got `contradicts` (`VALUE_CONFLICT`) | `upload_csv` in `backend/modules/projects/api.py` only extracted `entity_id, predicate_id, value, unit, timestamp` and did not parse or persist `operating_conditions` into `locator_json`, and the scenario test CSV omitted the `conditions` column. |
| `ENERGY-CONTEXT-001` | energy_utilities | Expected `unresolved` (`OPERATING_CONTEXT_MISMATCH`), got `contradicts` (`VALUE_CONFLICT`) | Same ingestion gap: `operating_conditions` (`irradiance: 500 W/m2` vs `900 W/m2`) were discarded during CSV ingestion, so `evaluate_pair` saw `{}` on both claims and compared values directly. |
| `CROSS-FORMAT-001` | energy_utilities | Expected `("unresolved", "TIME_UNKNOWN")`, got `("contradicts", "VALUE_CONFLICT")`, and test used CSV+CSV instead of CSV+PDF | `tests/test_scenario_assessments.py` had an incorrect expectation (`TIME_UNKNOWN` even though both `CROSS-FORMAT-001` inputs carry `2026-01-01T00:00:00Z`) and uploaded both rows in one CSV instead of exercising real CSV (`synthetic.csv`) and PDF (`synthetic.pdf`) ingestion and locators. |

## 2. Files Changed

- `backend/modules/projects/api.py`:
  - Added `_parse_operating_conditions` to validate and normalize `dict`, JSON object strings, and `key=value` / text conditions.
  - Preserved `operating_conditions` (and `conditions` / `condition:*` / `condition_*`) in `upload_csv`, `create_xlsx_claims`, `create_json_claims`, `PdfEvidenceClaimIn` (`create_pdf_evidence_claim`), `TextEvidenceClaimIn` (`create_text_evidence_claim`), and `DocxEvidenceClaimIn` (`create_docx_claim`).
  - Updated `/api/v1/capabilities` to report `POLICY_VERSION` (`comparability-v2`) from `backend/modules/assessment/service.py` instead of hardcoded `"comparability-v1"`.
- `backend/modules/assessment/service.py`:
  - Normalized keys and scalar values in `_contexts(claim)` (case-insensitive, trimmed, skipping empty/`None` entries) before equality comparison in `evaluate_pair`.
- `tests/scenarios/domain_scenarios.json`:
  - Added explicit distinct sources `"sensor-a.csv"` and `"sensor-b.csv"` to `MECH-MATCH-001` to distinguish independent corroboration from single-source duplication (`MFG-DUPLICATE-001`).
- `tests/test_scenario_assessments.py`:
  - Updated scenario runner to group only rows sharing the same explicit `source` into one upload, and to ingest `.pdf`, `.txt`, and `.json` observations through their actual API endpoints (`upload-pdf` + `evidence-claims`, `upload-txt` + `text-claims`, `upload-json` + `json-claims`) while verifying source SHA-256 hashes, `/content` bytes, and format-specific locators (`csv_cell`, `pdf_text_span`, `txt_text_span`, `json_pointer`).
  - Passed `operating_conditions` in CSV/PDF/TXT/JSON scenario ingestion and verified preservation in `locator_json`.
  - Updated `CROSS-FORMAT-001` expectation to `("contradicts", "VALUE_CONFLICT")` and verified review-gating (`CLAIM_NOT_REVIEWED`) prior to confirmation.
  - Added `test_matching_operating_conditions_allow_comparison_while_missing_context_abstains` covering matching normalized conditions, one-sided missing context (`OPERATING_CONTEXT_MISMATCH`), and malformed `operating_conditions` JSON rejection (`422 CSV_INVALID`).
- `apps/web/src/data/types.ts` and `apps/web/src/App.tsx`:
  - Added `operating_conditions` to `Claim['locator']` and rendered `Conditions: ...` in `ClaimCard` when present.

## 3. Implementation Decisions

- **Preserving duplicate protection:** `DUPLICATE_EVIDENCE` (`no_direct_relation`) remains enforced when two claims share the same `source_id`, value, unit, time, entity, predicate, and operating conditions; `MECH-MATCH-001` uses two distinct source files (`sensor-a.csv`, `sensor-b.csv`).
- **Conservative context alignment:** `_contexts(left) != _contexts(right)` abstains as `comparability="unknown"`, `relation="unresolved"`, `code="OPERATING_CONTEXT_MISMATCH"` whenever conditions differ or are present on only one side. No condition-normalization curves or tolerances are guessed.
- **Cross-format verification:** Scenarios naming `.csv`, `.pdf`, `.txt`, or `.json` files in `tests/scenarios/domain_scenarios.json` now exercise those actual upload/claim endpoints rather than flattening everything into CSV.

## 4. Before / After Test Results

| Suite | Before | After |
|---|---|---|
| Scenario suite (`python -m pytest tests/test_scenario_assessments.py -v`) | 18 passed, 4 failed | 22 passed, 0 failed |
| Backend full suite (`python -m pytest -q`) | 77 passed, 4 failed (1 warning) | 82 passed, 0 failed (1 `StarletteDeprecationWarning`) |
| Frontend tests (`apps/web`: `npm test -- --run`) | 9 passed, 0 failed | 9 passed, 0 failed |
| Frontend production build (`apps/web`: `npm run build`) | Passed | Passed |

## 5. Remaining Limitations & Unsupported Scenarios

- **Non-aligned time intervals & missing timestamps:** `CIVIL-TIME-001`, `CIVIL-MISSING-TIME-001`, `CORRECTION-LATER-001`, `VERSION-CHANGE-001`, `TRANS-NAME-ALIAS-001`, `TABLE-NARRATIVE-CONFLICT-001` abstain as `unresolved` (`TIME_NOT_ALIGNED` or `TIME_UNKNOWN`) because interval reasoning and correction lineage are not implemented.
- **Unregistered property semantics & non-numeric values:** `IT-INCIDENT-001` (`incident_state`) abstains as `PROPERTY_SEMANTICS_UNKNOWN`; properties outside `PROPERTY_DIMENSIONS` are not inferred.
- **Corrupt, unsupported, and image-region inputs:** `SOURCE-CORRUPT-001` (`broken.pdf`) is rejected at upload (`422`), `FORMAT-UNSUPPORTED-001` (`drawing.dwg`) is rejected (`415`), and `IMAGE-UNSUPPORTED-001` retains image bytes only without geometric/region extraction.
- **Live Gemini extraction & auth:** Live Gemini API calls remain unverified without accepted credentials; authentication and project-level authorization are not implemented (keep loopback-only).
