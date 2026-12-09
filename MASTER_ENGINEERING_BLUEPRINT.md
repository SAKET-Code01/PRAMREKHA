# PRAMREKHA Master Engineering Blueprint

**Product:** Unified Multimodal Evidence Intelligence Platform  
**Purpose:** single engineering reference for product boundary, architecture, contracts, comparison safety, verification, milestones and demonstration acceptance.  
**Status:** target blueprint grounded in the current repository snapshot; it is not a claim that every target capability is implemented.  
**Architecture baseline:** React + TypeScript, FastAPI, SQLAlchemy, Alembic and SQLite for local use. Retain the current stack; PostgreSQL and managed deployment are separate milestones.

## 1. Product intent and non-goals

PRAMREKHA organizes evidence from engineering sources, turns supported content into reviewable observations, compares claims only when the relevant context is comparable, identifies conflicts with explicit reasons, and lets a reviewer trace every result to source evidence and history.

The product is not a generic document summarizer, truth oracle, CMMS, automatic maintenance decision maker, or autonomous conflict resolver. A model may propose observations; deterministic policy and human review control accepted claims and assessments. Unknown or unsupported semantics remain visible as unknown, unresolved, incomparable or review required.

**Differentiator:** comparison quality and verifiable provenance work together. A numerical disagreement is not a contradiction until identity, property, units, time and material operating conditions are sufficiently aligned.

## 2. Product architecture

```mermaid
flowchart LR
  U[Engineer / reviewer] --> UI[Evidence review dashboard]
  UI --> API[FastAPI versioned API]
  API --> ING[Source ingestion adapters]
  ING --> SRC[Immutable source registry and original bytes]
  SRC --> EXT[Format-specific extraction]
  EXT --> OBS[Reviewable observations / claims]
  OBS --> ID[Entity identity and alias decisions]
  OBS --> CTX[Value, unit, time and condition normalization]
  ID --> GATE[Comparability gate]
  CTX --> GATE
  GATE --> ENG[Versioned deterministic comparison engine]
  ENG --> ASSESS[Assessment + reasons + evidence refs]
  ASSESS --> UI
  OBS --> PROV[Provenance and audit history]
  ASSESS --> PROV
  PROV --> UI
```

### Layer responsibilities

| Layer | Responsibility | Boundary |
|---|---|---|
| Evidence input | Validate, bound, retain source bytes and metadata | A retained source is not an extracted claim |
| Extraction and normalization | Produce typed, versioned candidate observations and locators | Parser/model output is fallible and reviewable |
| Unified evidence representation | Represent project, entity, claim, context, locator and provenance | Preserve raw values and original context beside normalized values |
| Evidence intelligence | Resolve identity candidates, determine comparability, detect duplicates and conflicts | Exact/confirmed semantics first; uncertain links abstain |
| Assessment and decision | Store relation, comparability, reasons, policy version and evidence refs | Never choose the “true” source automatically |
| Review dashboard | Search, compare, inspect source, review, audit, export | All metrics from API data; no fabricated counters |

## 3. Ten essential modules and current status

Status references are grounded in `PRODUCT_COMPLETION_MATRIX.md`, current backend models/services/tests and current API contracts. “Implemented” is not equivalent to every UX path being accepted.

| Module | Responsibility | Current baseline / target gap |
|---|---|---|
| Project Workspace | Project/entity organization and project context | Project/entity onboarding exists. Add enforced project authorization before shared users. |
| Source Ingestion | Upload, validate, hash, retain, identify media and processing status | CSV, TXT, XLSX, JSON, DOCX, PDF, image paths exist at differing maturity. CAD remains unsupported. |
| Extraction Engine | Parse into versioned, source-located candidate observations | Deterministic adapters and optional Gemini gateway exist; live provider path is not verified; OCR is partial. |
| Entity Resolution | Match identifiers and manage aliases/ambiguous mentions | Exact normalized identifier and explicit alias records exist. Probabilistic resolution must remain a human-reviewed candidate feature. |
| Claim Management | Create immutable assertions and append review decisions | Claim and review records exist. Corrections should link to superseding assertions rather than overwrite facts. |
| Context Engine | Normalize units, time and operating conditions | Limited unit/property rules and explicit timestamp equality exist. Interval and condition semantics are not general. |
| Comparison Engine | Gate comparability and produce relation/reasons | Deterministic pair comparison exists with policy version and reason codes. Current rule set is intentionally narrow. |
| Conflict Detection | Surface comparable contradictions and unresolved differences | Pair assessment exists; scalable candidate retrieval, grouping and conflict case lifecycle are future work. |
| Provenance Engine | Resolve claim/assessment to original source locator and extraction lineage | Hash, source retention and format-specific locators exist. Locator support varies by format; verify stale/version behavior. |
| Audit & Reporting | Record actors, actions, versions and evidence-backed exports | Activity and review rows exist. Actor is local-demo default; report/export and multi-user audit semantics need design. |

## 4. Core data contract

### 4.1 Existing implemented persistence

`backend/infrastructure/persistence/models.py` currently defines `ProjectRow`, `SourceRow`, `SourcePageArtifactRow`, `EntityRow`, `EntityAliasRow`, `ClaimRow`, `AssessmentRow`, `ActivityRow`, and `ReviewRow`. The current claim fields include project/entity/source IDs, predicate, raw value and unit, valid time, locator kind/JSON, origin, review status and creation time. Assessments preserve pair IDs, comparability, relation, reason JSON and policy version.

### 4.2 Target canonical objects

The target extends existing contracts; migrations are required before persistence changes. Keep raw input immutable and add normalized values as derived/versioned data.

```yaml
Project:
  id: UUID
  name: string
  description: string
  created_at: RFC3339

Source:
  id: UUID
  project_id: UUID
  filename: string
  media_type: string
  sha256: hex
  byte_size: integer
  source_version_id: UUID|null
  processing_status: queued|running|succeeded|partial|failed|unsupported
  extractor_name: string|null
  extractor_version: string|null
  created_at: RFC3339

Entity:
  id: UUID
  project_id: UUID
  type_id: string
  canonical_label: string
  identifiers: Identifier[]

EntityLinkDecision:
  id: UUID
  mention: string
  candidate_entity_id: UUID|null
  state: candidate|confirmed|rejected|ambiguous
  method: exact_identifier|approved_alias|human|model_suggestion
  evidence_refs: UUID[]
  actor_id: string
  created_at: RFC3339

Claim:
  id: UUID
  project_id: UUID
  entity_id: UUID|null
  subject_mention: string|null
  predicate_id: string
  value_raw: string
  unit_raw: string|null
  valid_time_raw: string|null
  normalized_value: number|string|null
  normalized_unit: string|null
  time_interval_start: RFC3339|null
  time_interval_end: RFC3339|null
  conditions_raw: object
  claim_origin: extracted|human|derived|ai_generated
  review_status: pending|confirmed|rejected|deferred
  source_id: UUID
  locator: Locator
  extraction_activity_id: UUID|null
  supersedes_claim_id: UUID|null

Locator:
  kind: pdf_page|pdf_text|pdf_region|image_region|table_cell|csv_cell|xlsx_cell|docx_block|json_pointer|text_block|external_record
  source_id: UUID
  locator_data: object
  status: verified|unverified|stale|unavailable

Assessment:
  id: UUID
  claim_ids: UUID[]
  comparability: pass|conditional|fail|unknown
  relation: agreement|contradiction|unresolved|incomparable|review_required|duplicate
  reason_codes: string[]
  evidence_refs: UUID[]
  policy_version: string
  created_at: RFC3339

Activity:
  id: UUID
  kind: string
  actor_id: string
  used_ids: UUID[]
  generated_ids: UUID[]
  occurred_at: RFC3339
```

### Invariants

1. Source hash verifies byte identity, not source truth.
2. Source originals and accepted claims are not overwritten; correction/rerun/review adds linked history.
3. Every claim has a source locator or an explicit derived-from chain. Never invent a locator.
4. Extracted/model-suggested claims remain pending until a human confirms them.
5. Unknown is explicit; missing is never coerced to zero, normal, agreement or pass.
6. Comparison results identify exact policy version, reason codes and claim/source references.
7. Entity aliases are decisions with provenance, not destructive merges.
8. No assessment selects a winning claim or resolves an engineering decision.

## 5. APIs and service boundaries

Use existing `/api/v1` contracts and module boundaries; expand them compatibly. Exact endpoint inventory is maintained in `docs/contracts/API_CONTRACT_PLAN.md` and source-specific sections of that document.

| Capability | Existing contract family | Target additions |
|---|---|---|
| Workspace | `/projects`, `/entities` | Project summary metrics backed by scoped DB queries; authorization later |
| Ingestion | `/projects/{id}/sources/upload-*` | Uniform source status, media limits, idempotency key and structured warnings |
| Preview/extraction | `/sources/{id}/*-preview`, PDF page artifacts | Common extraction-run/observation response with extractor version and source locator |
| Claims/review | `/claims`, `/claims/{id}/reviews` | Claim lineage/supersedes; append-only review history and actor identity |
| Identity | entity registration and alias APIs | Candidate, confirm/reject and ambiguity endpoints with evidence refs |
| Assessment | `/assessments/evaluate` | Multi-claim batch/case assessment only after pair policy and retrieval are specified |
| Provenance/audit | source content, source pages, activity/reviews | Unified locator resolver, stale locator response and audit timeline query |
| Reporting | current reports are limited | Evidence-backed export endpoint with source/claim/assessment IDs and policy version |

All cross-resource references must be verified to belong to the same project. Before team use, authorization must be enforced on every resource lookup and mutation, not only hidden in the UI.

## 6. Comparison and conflict policy

### 6.1 Required evaluation order

1. Confirm both claims exist and share a project.
2. Confirm both are reviewed/eligible under policy; pending claims yield review-required/unknown.
3. Resolve entity identity. Different or ambiguous entities are incomparable/unknown; never fuzzy-merge silently.
4. Match property semantics and quantity dimension. Different properties are incomparable.
5. Normalize values using a reviewed unit registry while retaining raw value/unit. Unsupported or dimensionally invalid units abstain.
6. Align temporal semantics. Distinct times are not automatically conflict; MVP exact timestamp behavior remains narrow. Missing/ambiguous times are unresolved.
7. Align operating conditions and scope. Different or absent material conditions yield unresolved/conditional until a property-specific rule exists.
8. Detect duplicate evidence. Same source and same assertion is duplicate, not independent corroboration.
9. Apply a property-specific reviewed tolerance only when documented. Never infer engineering tolerances from numeric closeness.
10. Persist relation, comparability, reason codes, references, and policy version.

### 6.2 Result vocabulary

| Result | Meaning |
|---|---|
| Agreement | Comparable claims satisfy the reviewed property rule. |
| Contradiction | Comparable claims violate that rule; this does not identify which source is correct. |
| Unresolved | Evidence may relate, but missing/ambiguous time, conditions, units or review prevent a safe conclusion. |
| Incomparable | Identity, property or scope is demonstrably different. |
| Review required | Candidate extraction, identity, version relation or interpretation needs a person. |
| Duplicate | Repeated assertion/evidence; not independent corroboration. |

Current wire relation strings are narrower (`contradicts`, `supports`, `compatible_nonidentical`, `no_direct_relation`, `unresolved`) and comparability strings are `pass`, `conditional`, `fail`, `unknown`. Any vocabulary expansion requires coordinated API/UI migration and tests.

## 7. Generalization and evaluation strategy

Passing a fixed set of 20 scenarios is necessary evidence for those cases, not proof of universal handling. Generalization comes from explicit rule coverage, boundary tests, property-based combinations, abstention behavior and held-out examples reviewed by domain experts.

### Test levels

| Level | Coverage | Required evidence |
|---|---|---|
| Unit | Parser limits, unit normalization, temporal alignment, identity normalization, comparison reasons, locator resolution | Deterministic test results and boundary/error cases |
| Contract | API schemas, status/error codes, project scoping, migrations | API tests including invalid and cross-project references |
| Scenario corpus | Eight domains and declared category/outcome matrix | Each case has fixture, expected reason, provenance assertions and synthetic label |
| Combination/property-based | Value × unit × time × condition × identity × source/version combinations | Invariants and shrinking/reproducible seeds; unknown cases must abstain safely |
| Extraction evaluation | Labeled PDF/CSV/XLSX/DOCX/image fixtures with legal use | Field accuracy, locator correctness, abstention, resource use, version pinning |
| Integration/browser | Fresh workspace through review, assessment, provenance and refresh | Disposable storage, exact browser/network evidence and responsive checkpoints |
| Security | Upload limits, malformed files, authorization boundaries, external AI consent | Negative tests, isolated parser strategy, no secret/data leakage |
| Regression | Full backend/frontend/build on final integrated head | Command output and commit/head reference |

### Required scenario categories

At minimum include same-value agreement; comparable differing-value contradiction; verified unit conversion; different and missing times; different/missing operating conditions; confirmed alias and ambiguous identity; different entity/property; missing or invalid value/unit; exact and near-duplicate evidence; revised source version; later correction; table-versus-narrative evidence; corrupt/oversized file; unsupported image region/CAD; cross-format provenance; pending/rejected claims; cross-project access rejection.

### Combination cases (minimum examples)

- Equivalent values, different supported units, same entity/property/time/conditions → agreement with conversion reason.
- Different values, different load conditions → unresolved, not contradiction.
- Same entity and time, different properties → incomparable.
- Same source lineage, revised document with changed value → review/version comparison, not duplicate.
- Two sources with missing timestamps and different values → unresolved.
- Similar labels with different exact IDs → distinct entities unless a reviewed link exists.
- Model proposes an observation with unsupported locator → reject/unsupported; do not create a canonical claim.
- Duplicate source bytes under a new filename → identify by hash as possible duplicate while preserving source records and review decision.

The current corpus is `tests/scenarios/domain_scenarios.json`; `tests/test_scenario_assessments.py` executes selected scenarios through CSV ingestion, review, assessment and source locator checks. This is useful baseline evidence, but corpus presence and scenario execution do not establish broad generalization. Some aspirational scenarios are currently tested only for safe boundary behavior or are not yet executable end-to-end.

## 8. User experience and dashboard

Build the dashboard from backend data and explicit empty/error/loading states. Do not render fake totals or imply a capability that lacks evidence.

| Screen | Required behavior | Acceptance evidence |
|---|---|---|
| Overview | Projects, source count, claims, pending review and unresolved/conflict counts | Values reconcile with scoped API records; empty workspace is truthful |
| Evidence Explorer | Sources, processing state, preview, original download and locator navigation | Hash and source identity shown; unsupported extraction is explicit |
| Claim Comparison | Side-by-side raw/normalized value, property, entity, time, conditions, source | Comparison reason and policy version visible |
| Conflict Center | Comparable contradictions and unresolved cases separated | No red conflict badge for incomparable/unresolved evidence |
| Provenance Viewer | PDF page/text, CSV row/cell, spreadsheet cell, DOCX block, JSON pointer | Clicking evidence resolves to retained original/locator or reports unavailable/stale |
| Review Queue | Confirm/reject/defer candidate with reason and actor/time | Action appends history and changes eligible state predictably |
| Version History | Source revisions and claim supersession chain | Prior source/claim remains inspectable; changed facts are visible |
| Audit Trail | Ingestion, extraction, review, alias and assessment activities | Each entry links used/generated records and actor/time |
| Test Center | Execute supported scenario suite and display result/evidence | No static fabricated pass rate; unsupported tests are marked unsupported |
| Export Reports | Human-readable evidence-backed assessment package | Contains source hashes, locators, reasons, policy and review history |

Screens should be delivered incrementally. The immediate local demo should prioritize current real workflows (workspace, ingestion, review, comparison, provenance and refresh) rather than rendering ten empty menu destinations.

## 9. Storage, security and operational architecture

- **Local stage:** SQLite, local source storage, Alembic migrations, loopback binding, disposable QA paths.
- **Team/pilot gate:** authentication, project-level authorization, audit actor model, backup/restore, retention, secret handling and negative cross-project tests.
- **Scale stage:** PostgreSQL and object storage behind adapters; validate migration, transaction, concurrency and restore behavior before switching.
- **Extraction:** format adapters behind stable contracts. Keep model provider in backend gateway; explicit consent before external transmission. Preserve original bytes/hash and extraction versions.
- **Untrusted documents:** application caps are not a hostile-file sandbox. Production needs isolated workers with CPU, memory and time bounds, malware policy and retention controls.
- **AI:** model outputs are untrusted candidate data. Schema validation, source locator verification, safe failure, explicit human review and no secret/source-content logs are required.

Current release evidence marks authentication and project authorization absent; the platform must remain trusted-local/loopback-only and is not ready for controlled pilot or public deployment.

## 10. Milestones and acceptance gates

| Milestone | Scope | Exit gate |
|---|---|---|
| M0 — Demonstrable local evidence loop | Workspace, supported ingestion, review, deterministic compare, provenance, audit basics | Fresh disposable browser journey; backend/frontend tests/build pass; no P0 defects; limitations documented |
| M1 — Comparison correctness | Explicit property/unit/time/condition policies, broader scenario and combination matrix, duplicate/version behavior | Reviewed policy table; held-out tests; reason-code and provenance assertions; safe abstention |
| M2 — Evidence lifecycle | Source versions, claim supersession, stale locator handling, audit/report export | Migration tests; append-only history; source-to-report traceability end-to-end |
| M3 — Team pilot readiness | Identity, project authorization, actor model, operational controls | Negative cross-project tests; security review; backup/restore and deployment sign-off |
| M4 — Multimodal expansion | OCR/layout/image/CAD candidates based on validated use cases | Licensed benchmark corpus; measured extraction/locator quality, cost and safe failure; human review |

Recommended order: finish M0 acceptance before broadening features; then M1/M2 core intelligence and lifecycle; M3 before real company team data; M4 only after representative evidence and measurable acceptance criteria exist.

## 11. Judge demonstration (8–10 minutes)

Use synthetic, clearly labeled evidence and a disposable project. Do not use live AI unless its external processing consent and successful backend request have been freshly verified.

1. **Workspace (45 sec):** create project and register pump `P-101`.
2. **Three evidence records (90 sec):** show specification 10 bar, inspection 8 bar, and maintenance 8 bar at reduced load. Prefer currently supported PDF + XLSX + DOCX flows only if fresh browser verification confirms all three. Otherwise use verified PDF + CSV and state the format limitation.
3. **Extraction/review (90 sec):** display raw value, source locator, extracted status and pending human review; confirm only supported claims.
4. **Comparison (90 sec):** explain that values differ; conditions affect comparability. Current narrow policy should return unresolved for differing/missing context rather than assert contradiction.
5. **Provenance (90 sec):** open each original source/page/row/cell, show hash and locator resolution.
6. **Review and history (60 sec):** defer or confirm a candidate and show recorded activity/review state.
7. **Test Center (60 sec):** run only actual automated supported tests and display actual counts/results. Do not imply this is exhaustive universal coverage.
8. **Close (45 sec):** state what is verified, what abstains, and the pilot blockers (authorization, operational controls and broader extraction validation).

If condition-aware multi-format claims cannot be authored and compared in the live UI, present that as a roadmap acceptance gap; do not stage a false “working” result.

## 12. Judge questions and evidence-backed answers

| Question | Required answer/evidence |
|---|---|
| How is this different from a chatbot? | Structured claims, deterministic comparability gate, reason-coded assessment and source locators; show working path and test. |
| How does it choose the correct conflicting claim? | It does not choose a winner. It identifies comparable disagreement and preserves source evidence for a human decision. |
| How are units normalized? | Show only the reviewed supported registry and conversion tests; unsupported units abstain. |
| What if time or conditions are missing? | Show reason-coded unresolved result. Current timestamp handling is narrow; do not claim general interval reasoning. |
| What if AI extraction is wrong? | Candidate stays pending; source quote/locator is inspected; reviewer rejects/corrects through append-only action. |
| Can every result be traced? | Show supported locators and source hash; disclose unsupported/stale locator cases. |
| Does it generalize to new domains? | General rules and held-out/combinatorial evaluations provide evidence; no 100% universal claim. |
| Is it end-to-end tested? | Cite current test commands and fresh browser report with exact scope; separate independent QA from implementation run. |
| Can one project see another's data? | Current app lacks auth/project authorization; only trusted loopback demo is supported. Do not claim safe multi-user isolation. |
| Why should assessment be trusted? | Explain deterministic policy version, reason codes, source references and unknown/abstention semantics; confidence is not fabricated. |

## 13. Current gaps and source of truth

This blueprint consolidates target intent with existing contracts; it does not replace endpoint schemas or mark implementation complete. Detailed implementation references:

- [Unified MVP architecture](PRAMREKHA_MVP_ARCHITECTURE.md)
- [Domain contracts](docs/contracts/DOMAIN_CONTRACTS.md)
- [API contract plan](docs/contracts/API_CONTRACT_PLAN.md)
- [Product completion matrix](PRODUCT_COMPLETION_MATRIX.md)
- [Final completion matrix](docs/FINAL_COMPLETION_MATRIX.md)
- [Scenario corpus](tests/scenarios/domain_scenarios.json) and [scenario execution tests](tests/test_scenario_assessments.py)
- [PDF extraction research and benchmark protocol](docs/research/PDF_EXTRACTION_RESEARCH.md)
- [Security implementation report](SECURITY_IMPLEMENTATION_REPORT.md)
- [Requirement traceability](REQUIREMENT_TRACEABILITY.md)

Known decision gaps: original TECHgium abstract is absent; D-15 PDF locator decision and licensed PDF benchmark fixtures are pending; live Gemini success has not been verified; project authorization is absent; property-specific conditions/tolerance/interval policies need domain review; current scenario set is finite and partly boundary-only; pilot deployment controls are unspecified.

**Change control:** update this blueprint when a reviewed domain/API/schema decision changes. Record the decision, migration and UI/test impact in `DECISION_LOG.md` and the relevant contract. Implementation status belongs in the completion matrix and test/QA evidence, not in aspirational blueprint language.
