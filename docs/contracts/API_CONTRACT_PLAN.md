# API Contract Plan — `/api/v1`

**Status:** v0.3 MVP implementation slice. FastAPI OpenAPI is the wire source; typed frontend integration should consume these response shapes. Full v1 envelope, auth and pagination are not yet frozen.

## Resource surfaces

| Endpoint | Purpose | UI consumer |
|---|---|---|
| `GET/POST /api/v1/projects` | List/create case container; list returns `200 []` when empty, with `data_origin` | Dashboard, Projects |
| `GET/POST /api/v1/projects/{id}/sources` | Upload/list source metadata and processing state; unknown project returns `404 PROJECT_NOT_FOUND` | Sources |
| `GET /api/v1/sources/{id}` | Source detail, hash/status, `data_origin`, content availability, and PDF page counts | Source preview |
| `GET /api/v1/sources/{id}/content` | Retrieve original bytes when locally stored; returns explicit unavailable for synthetic source metadata | PDF/CSV preview |
| `POST /api/v1/projects/{id}/sources/upload-pdf` | Store PDF bytes and extract bounded page text without creating claims | Sources, PDF preview |
| `GET /api/v1/sources/{id}/pages` | List page locators and extraction status/version | PDF preview, processing status |
| `GET /api/v1/sources/{id}/pages/{page}` | Read derived page text with 1-based page locator | PDF preview |
| `POST /api/v1/sources/{id}/process` | Start/retry processing; returns job ID/status | Upload flow |
| `GET /api/v1/jobs/{id}` | Poll progress/errors/capabilities used | Processing UI |
| `GET /api/v1/sources/{id}/claims` | Candidate and confirmed claims with locators | Source detail |
| `GET/POST /api/v1/entities` | List/create typed entity; no matches return `200 []`; duplicate identifier in one project returns `409 ENTITY_IDENTIFIER_EXISTS` | Entities, evidence-to-asset linking |
| `GET /api/v1/entities/{id}/context` | Entity, aliases, claims, relationships, nearby assessments; unknown entity returns `404 ENTITY_NOT_FOUND` | Entity workspace/graph |
| `GET /api/v1/claims` | Filter by project/entity/predicate/time/status | Claims table |
| `GET /api/v1/claims/{id}` | Claim, source locators, derivation/activity lineage | Claim detail |
| `POST /api/v1/entity-links` | Propose/confirm/reject link, append review/activity | Ambiguous entity workflow |
| `POST /api/v1/assessments/evaluate` | Evaluate explicit claim pair under active policy | Comparison workflow |
| `POST /api/v1/claims/{id}/reviews` | Append confirm/reject/defer review event for candidate claim | Claim review |
| `GET /api/v1/assessments` | Filter/list immutable assessments | Assessments, Review Queue |
| `POST /api/v1/reviews` | Append human action and resulting record | Review workflow |
| `GET /api/v1/audit` | Paginated activity/review history | Audit & History |
| `GET /api/v1/ontology` | Versioned types, predicates, relationships, quantities | UI labels/forms/filters |
| `GET /api/v1/capabilities` | Enabled modality processors and limitations | Honest feature states |

## Implemented v0.1 subset

`GET/POST /api/v1/projects`, `GET /api/v1/projects/{id}/sources`, `GET /api/v1/sources`, `GET /api/v1/sources/{id}`, `GET /api/v1/sources/{id}/content`, `GET /api/v1/claims`, `GET/POST /api/v1/entities`, `GET /api/v1/entities/{id}/context`, `POST /api/v1/claims/{id}/reviews`, `POST /api/v1/assessments/evaluate`, `GET /api/v1/assessments`, `GET /api/v1/ontology`, and `GET /api/v1/capabilities` are wired to SQLite. Project and entity creation append activities. New project/entity names and identifiers are trimmed and bounded; project names cannot be blank, and entity identifiers are unique case-insensitively within a project at request time. CSV upload accepts 5 MiB with `entity_id,predicate_id,value` and optional `unit,timestamp`; it stores original bytes and emits pending candidate claims with row locators, linking only when an entity with the exact source identifier exists in the selected project. PDF upload accepts 10 MiB/100 pages, stores original bytes and SHA-256, and persists pypdf page text artifacts with 1-based `pdf_page` locators and extractor version. PDF text is not promoted into claims. Empty-text pages are `no_text`; the source is `partial` and the API does not imply OCR. Some list routes currently return plain lists and are subject to contract normalization. Evaluation stores a new assessment and activity; it does not return calibrated confidence and blocks unreviewed claims.

## Shared response conventions

- List response: `{items, next_cursor, total_estimate?}`; stable sort and cursor pagination for large lists.
- Mutation response includes created immutable record ID and activity/review ID.
- Errors: `{code, message, details, trace_id, retryable}`. `message` is safe for display; details must not expose secrets or source contents by default.
- Async ingestion returns `202` and a job resource; terminal states `succeeded|partial|failed|unsupported` with warnings and per-item outcomes.
- Every timestamp is RFC3339 with explicit offset; unknown source timezone is separately represented.
- Locator is a discriminated union; client must render unsupported locator kinds as unavailable with raw locator metadata preserved.
- Confidence is typed and nullable. Never assume numeric range means calibrated probability absent metadata.
- Breaking changes require `/v2` or explicit migration window and UI impact note.

### Implemented onboarding payloads (v0.4)

`POST /api/v1/projects` accepts `{ "name": "...", "description": "..." }` (description optional). Name is trimmed, non-blank, and limited to 200 characters; description is trimmed and limited to 2,000 characters. It returns `201` with the normal project DTO, zero counts, and `data_origin: "user_created"`.

`POST /api/v1/entities` accepts `{ "project_id": "...", "type_id": "industrial:Equipment", "label": "...", "identifier": "...", "description": "..." }` (description optional). Required strings are trimmed and bounded to their persistence column sizes. It returns `201` with the created entity DTO; an unknown project returns `404 PROJECT_NOT_FOUND`, and a case-insensitive duplicate identifier within the project returns `409 ENTITY_IDENTIFIER_EXISTS`. Creation writes an activity record. CSV ingestion associates claims only by exact identifier equality after Unicode `casefold()` normalization to an existing entity in the selected project; this handles case differences but does not perform fuzzy matching or alias inference. Users must register the entity first.

Open questions before freezing OpenAPI: auth identity model, project vs tenant boundary, pagination scale, upload size limits, whether assessment endpoint is synchronous in MVP, blob URL access method, and exact supported locator coordinate conventions.

## Change log

- **2026-12-08, v0.2:** Implemented PDF upload and page artifact list/read routes. UI impact and request are recorded in `docs/ui/UI_THREAD_HANDOFF.md`; OCR and claim authoring are not included by these routes.
- **2026-12-08, v0.3:** Source list/detail and nested entity-context source DTOs expose `data_origin`, `content_available`, and PDF `page_count`/`pages_with_text`. Empty project/entity lists return `200 []`; requesting unknown project sources or entity context returns a coded 404. The demo seed remains visible as a project-level `synthetic_fixture`, while file-backed uploads are `user_uploaded`.
- **2026-12-09, v0.4:** Implemented `POST /api/v1/projects` and `POST /api/v1/entities` with bounded Pydantic request contracts, coded missing-project/duplicate-identifier errors, and append-only activity records. Newly created projects are classified `user_created`; explicit entity registration lets CSV identifiers resolve to a user-created project entity using casefolded exact equality. This unblocks truthful UI onboarding and a non-fixture upload→review→assessment path. See [ADR-010](../architecture/decisions/ADR-010-project-entity-onboarding.md) and the integration-status note; UI onboarding remains a coordinated dependency until merged and verified.
- **2026-12-09, v0.5:** Aligned CSV identifier linking with duplicate validation using Unicode `casefold()` while keeping matching exact (no fuzzy aliases). Added CSV source-file cleanup if the persistence transaction fails; this is covered by a fault-injection test. Request-level multipart limits remain a deployment/security requirement.

Source metadata DTO currently includes `id`, `project_id`, `name`, `media_type`, `sha256`, `processing_status`, `description`, `data_origin`, `content_available`, `page_count`, and `pages_with_text`. Page fields are `null` for non-PDFs and PDF fixture rows without stored extraction artifacts. Projects include counts and `data_origin`; entity context claims include their source object with the same metadata, while missing source rows yield `source: null`.



## JSON source workflow ? implemented 2026-12-09

- `POST /api/v1/projects/{project_id}/sources/upload-json`: multipart `.json` upload, UTF-8, maximum 5 MiB; stores original and returns source ID/hash/candidate count.
- `GET /api/v1/sources/{source_id}/json-preview`: returns retained-source hash and nested candidate objects with RFC 6901 JSON Pointers; `preview_truncated` indicates the 1000-record limit.
- `POST /api/v1/sources/{source_id}/json-claims`: body `{ "record_pointers": ["/measurements/0"] }`; creates pending claims and returns claim IDs/processed pointers. Invalid/ineligible/repeated pointers produce typed errors.
- Records require direct canonical `entity_id`, `predicate_id`, `value`; optional `unit`, `timestamp`. Full schema mapping remains future work.

## DOCX route contract (2026-12-09)

- `POST /api/v1/projects/{project_id}/sources/upload-docx`: multipart `file`; requires `.docx` and Word OpenXML MIME (or octet-stream); responds 201 with source id/project/name/hash/size/block count/truncation/status/extractor/warnings.
- `GET /api/v1/sources/{source_id}/docx-preview`: responds with stored source ID/project/name/hash and up to 2000 ordered blocks. Paragraph and table-cell `locator` shape is defined in `DOMAIN_CONTRACTS.md` v0.6.
- `POST /api/v1/sources/{source_id}/docx-claims`: JSON entity/predicate/value, optional unit/time, selected locator and exact excerpt; responds 201 with claim ID, `review_status=pending`, and locator. Invalid/mismatched locator/excerpt is rejected; cross-project entities are rejected.
