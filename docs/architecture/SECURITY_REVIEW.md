# Security and Reliability Review

**Reviewed:** 2026-12-09  
**Scope:** Current local FastAPI/SQLite prototype and bounded CSV/PDF ingestion.  
**Status:** Findings; no production security claim.

## Findings

| Priority | Finding | Evidence / current behavior | Required control / owner |
|---|---|---|---|
| P0 before shared or public exposure | API has no authentication or authorization | `/api/v1` supports reads and writes (project/entity creation, upload, claim review, assessment). Capabilities report `authentication: local-demo-only`. | Keep bound to loopback/trusted local process. Before team or public deployment define identity, RBAC, project/tenant scoping, session/token security, rate limits and audit actor; Architecture + Backend. |
| P1 before untrusted upload exposure | Application request cap covers CSV/PDF upload routes; hostile-file isolation remains absent | Middleware rejects an oversized declared body before downstream parsing and counts streamed bytes when length is absent/understated. The cap is the 10 MiB PDF limit plus 64 KiB multipart allowance; per-file CSV/PDF checks remain. Tests exercise declared and streamed oversize and route scope. | Retain matching proxy/ingress limits, and before untrusted use evaluate slow uploads, concurrency/temp-file exhaustion, parser isolation/timeouts and resource limits. Do not treat this app cap as hostile-file isolation. Backend + Deployment. |
| P1 for audit completeness | Review/activity actor is a fixed local-demo identity | `ReviewRow` and `ActivityRow` default to `local-demo-user`; this cannot attribute changes to a real reviewer. | Populate actor from authenticated principal and retain append-only review/activity history before operational use. Backend + Security. |
| P1 for evidence audit use | CSV claim locator identifies the value column and row only | `locator_status` is `unverified`; source bytes and SHA-256 are retained, but coordinates for other input fields are not separately recorded. | Keep current locator status explicit. Evaluate per-field cell locators and verify CSV row/column indexing against parser behavior before claiming field-level audit traceability. Backend + Evaluation. |
| P1 before multi-user scale | Entity duplicate check is app-level, linear scan | Current Unicode `casefold()` duplicate validation has no race-safe database constraint and scans project identifiers on entity creation. | Introduce normalized identifier key with DB uniqueness/index and migration when concurrency/cardinality justifies it. |
| Reliability fix verified | CSV storage cleanup on DB failure | Previously, a DB error after writing the file could leave an orphan. The route now removes the stored file on transaction failure. | Fault-injection test added; keep file and DB failure paths covered. |

## Verification

- Earlier checkpoint `python -m pytest -q`: 8 passed on 2026-12-09, including a simulated CSV DB commit failure and assertion that the source file is cleaned up.
- Request-cap follow-up adds focused checks for declared oversize, streamed oversize, unrelated project route, and non-POST method. This does not verify proxy behavior or slow-upload resistance.
- Remaining warning: installed Starlette/httpx `TestClient` deprecation; no runtime dependency change was made.
- This review did not run penetration testing, malicious multipart/chunked-body tests, concurrency tests, backup/restore tests, or an external security scan.
- The independent QA thread verified code-level security findings read-only; its UI build/browser checks were not verified in that run. See the QA thread for the complete evidence report.

## Deployment rule

Treat the current API as local-demo only. Do not expose it to untrusted networks until the P0 controls exist and the P1 upload boundary has been evaluated. Authentication, authorization, rate limiting, and tenant isolation are product requirements for deployment, not claims provided by CORS or loopback defaults alone.

## Auth implementation readiness — 2026-12-09

Security thread review confirms the minimum viable direction is one local owner principal with a random revocable bearer token, provisioned outside source control, stored with user-only OS permissions, held in browser memory, sent only in the `Authorization` header, and required on every `/api/v1` data route. Keep `/health` public and non-sensitive. This is not protection from the same OS user, local malware, direct SQLite/source-file access, or deliberate network exposure; retain loopback binding.

### Route inventory to protect

| Router | Routes | Scope check required |
|---|---|---|
| Projects/sources/claims | `/projects`, `/projects/{id}/sources`, `/sources`, `/sources/{id}`, `/sources/{id}/content`, `/claims`, CSV/PDF upload, source page list/read | owner principal; resolve source/claim to project before access |
| Entities | `/entities`, `/entities/{id}/context` | owner principal; entity/project membership |
| Reviews | `/claims/{id}/reviews` | owner principal; claim/project membership; actor audit |
| Assessments | `/assessments/evaluate`, `/assessments` | owner principal; all claim IDs must be authorized in one project |
| Public operational | `/health` | no sensitive data; may remain unauthenticated |
| Configuration metadata | `/ontology`, `/capabilities` | owner must decide whether protected; default secure choice is require token for all `/api/v1` except health |

### Acceptance gates before coding enforcement

Owner approval required for: (1) token creation, delivery, storage, rotation and recovery; (2) owner-only MVP versus project roles; (3) Alembic adoption and legacy actor/backfill behavior. After approval, implement as one complete vertical slice: migration, principal dependency, route/project authorization, review/activity actor propagation, frontend token bootstrap, and isolated tests for no-token rejection, valid-token access, every-route coverage, cross-project ID rejection, audit actor persistence, token rotation/revocation, and public health behavior. Do not claim deployment readiness until those tests and a security review pass.
