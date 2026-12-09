# ADR-010: Create projects and typed entities through the API

- **Date:** 2026-12-09
- **Owner:** Master architecture
- **Status:** ACCEPTED
- **Related:** API contract v0.4; `docs/ui/UI_THREAD_HANDOFF.md`

## Context

The implemented-only frontend filtered out the sole synthetic project, correctly preventing upload into fixture data. However, the API had no project-creation route. It also had no entity-creation route, so user CSV identifiers could not be linked to a real entity through the product. This left the core upload, review, comparison path inaccessible for actual user-created cases.

## Requirements and constraints

- Keep fixture records visibly separate from user records.
- Preserve unknown identity instead of guessing or merging.
- Make project/entity creation auditable.
- Reuse the current FastAPI, Pydantic, SQLAlchemy, and relational persistence stack.
- Avoid schema migration because the existing row fields already support these records.
- Preserve the current `/api/v1` route and response conventions.

## Options considered

1. **Keep the fixture-only state and defer onboarding.** Lowest effort, but the main application workflow remains unusable for non-synthetic users.
2. **Add API project creation only.** Enables file upload but does not resolve CSV asset identities or make uploaded claims visible in an entity workspace.
3. **Add project and typed-entity creation with explicit identifier matching.** Small additions to the modular monolith, enable a real CSV vertical slice, and retain abstention for non-matching identities.
4. **Create entities automatically from CSV identifiers.** Less setup for the user, but risks turning ambiguous source mentions into canonical assets without review.

## Decision

Accept option 3. `POST /api/v1/projects` and `POST /api/v1/entities` accept bounded, trimmed Pydantic inputs. Creation appends an `ActivityRow`. Project DTOs classify the seeded project as `synthetic_fixture` and newly created project records as `user_created`. Entity identifiers are checked with Unicode `casefold()` for duplicates within one project at request time. CSV ingestion links only exact identifier matches after the same casefold normalization against registered entities; unmatched rows remain claims with `entity_id = null`. It does not infer aliases or fuzzy matches.

## Trade-offs and limits

- Explicit entity registration adds a user step before CSV upload, but avoids unreviewed identity resolution. Casefolded equality tolerates identifier casing differences; it is not an alias-resolution method.
- Duplicate checking is currently an application-level Unicode `casefold()` scan of identifiers in the project (linear in that project's entity count) and does not guarantee concurrency-safe uniqueness; revisit before multi-user/high-cardinality writes and add a normalized database constraint/index plus migration then.
- Authentication is local-demo only; activity actors are not authenticated identities.
- Project origin classification relies on the reserved synthetic seed ID and the fact that project creation is currently the only other creation path. If imports or external provisioning are added, persist origin explicitly.

## Security, cost and performance

No external service or model is added. Inputs have column-aligned bounds and reject blank required strings. Project and entity operations add only one relational record plus an activity record. Authorization, tenant isolation, CSRF strategy, and concurrency-safe uniqueness remain open production requirements.

## Implementation and verification

- Implement request/response schemas and POST routes.
- Add project and entity activity records.
- Add endpoint tests for validation, missing projects, duplicate identifiers, exact CSV linking, review, and assessment.
- Coordinate UI onboarding against the shared API contract.
- Verify the browser flow only after UI forms are implemented; isolated API tests do not prove browser integration.

**Evidence:** `python -m pytest -q` on 2026-12-09: 7 passed. No production concurrency, security, latency, or cost benchmark was run.

## Research sources reviewed (2026-12-09)

- **FastAPI, “Request Body”** — https://fastapi.tiangolo.com/tutorial/body/ — official documentation supports using Pydantic request models as request bodies, with validation-derived API schemas. This supports the route contract pattern; it does not validate our domain rules.
- **Pydantic, “Validators”** — https://pydantic.dev/docs/validation/latest/concepts/validators/ — official docs for field-level normalization/validation used to trim and reject blank required strings. Field bounds are declared with Pydantic `Field` constraints.
- **SQLAlchemy 2.0, “Session Basics”** — https://docs.sqlalchemy.org/en/20/orm/session_basics.html — official guidance describes session transactions and commit/rollback framing. Current code uses bounded per-request sessions and commits record + activity together; changing to `session.begin()` framing remains a code-quality follow-up, not a new architecture choice.

These sources verify supported framework behavior, not the product need or production readiness. The product decision is driven by the observed dead-end between fixture exclusion and real uploads, and by the invariant against implicit entity merges.

## Rollback

Remove or deprecate the POST routes and frontend controls. Existing project/entity rows remain valid because no schema change was introduced. Preserve activity records as history.
