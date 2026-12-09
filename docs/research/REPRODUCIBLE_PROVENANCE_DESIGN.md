# Reproducible Provenance and Assessment Snapshot Design

Status: additive design only; no model/migration changes made. Current schema: `sources` stores project, filename/media type, SHA-256/path/status; `source_page_artifacts` stores extracted page text and extractor/version; `claims` stores source FK, raw value/unit/time, locator JSON, origin and review status; `assessments` stores claim IDs, relation, comparability, reasons JSON, policy version and creation timestamp; `activities` stores kind, used/generated ID lists, occurred time and actor string; `reviews` stores target/action/reason/actor/time. Assessments do not snapshot claim/source content or extractor config, so reevaluation after claim edits or policy changes cannot reconstruct prior inputs reliably.

## Minimal additive model

Add one `assessment_runs` (or migrate/extend `assessments` through a new revision) immutable record containing:

- `id` UUID PK; existing claim A/B IDs remain FK references (nullable only if deletion policy later requires retained archival snapshots).
- `snapshot_schema_version` string; `inputs_json` canonical UTF-8 JSON with ordered claim snapshots: claim ID, project/entity IDs, predicate, raw value/unit/time, context subset, review status, `source_id`, source SHA-256, source version ID if available, locator JSON, claim `created_at` and version number.
- `extraction_config_json` + `extraction_config_hash`; references extractor/provider name, model/version, prompt/schema digest, parser version, OCR state—not credentials or source content.
- `policy_version`, `policy_config_json`, `policy_hash`; policy configuration includes explicit unit registry/version and any configured tolerance provenance. No inferred tolerance.
- `result_json` canonical comparability/relation/reason codes/explanation, deterministic engine version.
- `actor_id` nullable/string with actor kind (`local_unverified`, `authenticated_user`, `system`); do not turn current demo actor into verified identity.
- `created_at` UTC-aware timestamp normalized on persistence; preserve input-reported time separately.
- `derivation_ids_json` or normalized `assessment_derivations` rows linking run to source artifact/claim IDs, relation role (`input_claim`, `source_artifact`, `reassessment_of`), immutable content hashes.

For strict relational derivations, use `assessment_derivations(assessment_id FK, target_type, target_id, target_sha256, role)` with index `(assessment_id,role)`. `target_type` is constrained to enumerated internal types. Source version references should be nullable until source versioning exists; hash is authoritative content identity. Existing `assessments` can remain API projection while runs table stores immutable snapshot; avoid replacing current endpoint contract.

## Canonicalization and reproducibility

Canonical JSON: UTF-8, sorted object keys, stable list ordering, no NaN/Infinity, explicit nulls, decimal lexical strings preserved for reported numbers, timestamps retain original text plus parsed normalized instant where parseable. Hash canonical bytes with SHA-256. Snapshot at assessment transaction time after loading claims and source hashes under one transaction; calculate result from that exact in-memory snapshot, then persist result+snapshot atomically. Reproduction means rerun a named engine/policy/config against stored snapshot; it does not promise bitwise identity across changed runtime/library versions unless engine/package versions and unit data are pinned. Store both original result and any replay result; never rewrite history.

## Migration and compatibility risks

- Additive nullable table/columns; no backfill is required for historical rows. Mark pre-snapshot assessments `snapshot_status=legacy_unreproducible`; do not fabricate snapshots from mutable current claims.
- SQLite migration uses Alembic; test fresh DB and populated copy only. SQLite DDL/index behavior and FK enforcement must be tested. Existing rows remain readable through current response model.
- Snapshot payload duplicates limited claim metadata and hashes, increasing DB size but improving auditability. Do not copy source bytes into DB.
- Actor fields remain untrusted local context unless authentication is implemented.
- Policy JSON must be schema-versioned and size-bounded; do not permit arbitrary executable rule expressions.

## Acceptance criteria

1. Existing assessments serialize as before.
2. New assessment atomically stores immutable input snapshot, hash, policy/engine version and result.
3. Mutating a claim/source later does not alter stored snapshot/result.
4. Snapshot hash verifies after DB reload.
5. Legacy assessments are labeled unreproducible; no backfilled assumptions.
6. Reassessment creates a new record linked to prior run.
7. Failed transaction leaves neither half-run nor misleading activity.
8. Disposable migration tests preserve project/claim/source/activity/review counts.

## Sources

- [SQLite JSON functions](https://www.sqlite.org/json1.html): JSON is stored as ordinary text; preserve portable canonical JSON rather than SQLite-specific JSONB.
- Current project schema inspected at `backend/infrastructure/persistence/models.py` and migrations `0001`–`0003`; the design intentionally keeps current API records compatible.

Open decisions: whether snapshot table is separate or assessment columns; retention/privacy schedule; actor identity model; pin exact code artifact via release commit/container digest. Recommendation: separate immutable run and derivation tables; retain existing assessments as compatibility projection until API migration is independently reviewed.
