# PRAMREKHA MVP Architecture

**Status:** unified architecture proposal with implemented CSV and born-digital PDF ingestion slices, revised 9 December 2026  
**Scope:** extensible product architecture with staged delivery; user project/entity onboarding, CSV review/comparison, and bounded PDF page-text ingestion have been verified locally; no production-readiness or benchmark claim is implied.  
**Research authority:** supplied `PROJECT_2_FINAL_RESEARCH.md` and `unified_multimodal_evidence_abstract.md`. This document is a reviewable architecture proposal, not evidence that any target has been achieved.

## 1. Executive summary

Build PRAMREKHA as a local-first, single-user engineering evidence review platform. The current product slice is a React/TypeScript UI over a FastAPI modular monolith. CSV uploads create pending, source-linked claim candidates; born-digital PDF uploads preserve originals and produce versioned page-text artifacts with page locators. Deterministic comparability and review logic remains independent from extraction/model providers. PDF page text does not become a claim automatically. Uncertain identity, time, scope, unit, or measurement semantics produce a review-needed/unknown outcome.

Use React, TypeScript, Vite and selective Tailwind/shadcn UI components; use Python, FastAPI, Pydantic, SQLAlchemy and SQLite for the current local slice. pypdf is the current born-digital PDF text adapter; CSV ingestion remains deterministic. No LLM or external inference service is required. The prior Streamlit/PyMuPDF recommendation is superseded: the app has a real React/API boundary, and PyMuPDF's AGPL/commercial license path is not justified for this minimal text-only extraction stage. PostgreSQL, OCR, image understanding, drawings/BIM and general-purpose layout extraction remain staged capabilities, while the abstract's full modality scope remains the product commitment.

## 2. Problem and product boundary

The product helps engineers review whether records about an asset or condition are mutually consistent and trace each record to its source. It is not a chatbot, a truth oracle, a CMMS replacement, or an automatic maintenance decision-maker.

| Capability | MVP treatment | Why / failure if wrong |
|---|---|---|
| Ingestion | Upload bounded PDF, CSV; hash and retain original bytes | Corrupted/misidentified inputs break auditability |
| Extraction | Text layer and explicit CSV schema; user confirms extracted candidate claims | Layout/order mistakes can create false facts |
| Claim structuring | Typed, immutable assertion records; extracted vs derived | Loss of assertion context destroys disagreement |
| Provenance | Hash, filename, extractor/version, locator, activity, review history | A pointer that cannot reopen is not useful provenance |
| Entity linking | Exact asset ID/explicit alias table; ambiguous names remain unresolved | False merges create false conflicts |
| Temporal alignment | UTC instants or intervals only when timezone/precision known; preserve original string | Naive timestamps can misalign events |
| Unit handling | Explicit allowlisted compatible units, Pint conversion; retain raw value | Unknown context or quantity kind makes conversion unsafe |
| Comparability | Deterministic, reason-coded checks | LLM-only comparison can invent semantic equivalence |
| Assessment | Contradiction/compatible/unresolved only after comparable | Preserve both claims; no winner or averaging |
| Review | Single-user case screen, source locator, accept/edit/reject action as new event | Human correction must remain attributable |
| Audit/export | JSON export of claims, assessments and activities; PROV-inspired mapping | Round-trip profile remains to be validated |

## 3. Scope and deferred capabilities

**Current implemented slice:** local single-user workflow; synthetic sample pack; user project/entity onboarding; CSV upload/review/assessment; born-digital PDF original retention and page-text artifacts; source-level SHA-256; 1-based PDF page and CSV row locators; reason-coded deterministic assessment; no external model or inference charge. The UI supports the project/entity → CSV review/comparison and PDF page-read paths; a disposable browser run verified these flows on 9 December 2026.

**Planned within MVP:** manual creation/review of claims anchored to PDF page excerpts, PDF viewer integration, robust extraction fixtures, migration tooling and revised UI upload flow. PDF structure/table extraction and scanned-document OCR are not implemented by page-text extraction.

**Deferred:** scanned-document OCR, image/object interpretation, drawings/BIM, automatic NER/relationship extraction, embedding-based entity resolution, general ontology/KG database, learned anomaly detection, multi-user auth/RBAC, tenant isolation, high availability, public hosting of real industrial data, provider-based LLMs, autonomous resolution. These are product directions or conditional extensions, not removals from the submitted abstract.

## 4. Architecture and workflow

```mermaid
flowchart LR
  U[Engineer] --> UI[React + TypeScript UI]
  UI --> API[FastAPI /api/v1]
  API --> ING[Modular monolith ingestion module]
  ING --> SRC[(SQLite: source registry and original bytes path)]
  ING --> EXT[PDF page text / CSV adapters]
  EXT --> ART[PDF page artifacts or CSV claim candidates]
  ART --> CAND[Human review; only structured CSV emits claims today]
  CAND --> REVIEW[Human confirmation]
  REVIEW --> CLAIM[(SQLite: immutable claims and activities)]
  CLAIM --> NORM[Deterministic unit/time normalisation]
  NORM --> GATE[Comparability gate]
  GATE --> ASSESS[Pair relation assessment]
  ASSESS --> DB[(SQLite: assessment and review history)]
  DB --> API --> UI
```

```mermaid
sequenceDiagram
  actor Engineer
  participant UI
  participant Ingest
  participant Extractor
  participant Store
  participant Gate
  Engineer->>UI: Upload case bundle
  UI->>Ingest: File bytes + declared metadata
  Ingest->>Store: Original source + SHA-256 + ingest activity
  Ingest->>Extractor: Parse supported formats
  Extractor-->>UI: Candidate claims + locators + parse status
  Engineer->>UI: Confirm/correct candidates
  UI->>Store: Append claim/review activities
  Store->>Gate: Candidate claim pairs
  Gate-->>Store: Gate state + reason codes + relation
  UI-->>Engineer: Side-by-side evidence and review queue
```

The user reviews every extracted candidate before comparison. Parsing failure is visible as a failed source job, never silently interpreted as “no evidence.”

## 5. Component responsibilities and technology selection

| Component | Baseline | Alternatives / decision |
|---|---|---|
| UI and workflow | React + TypeScript + Vite; Tailwind and shadcn/ui selectively | Actual UI thread builds an assessment-first workspace. Streamlit is superseded by the implemented API/UI split. |
| Domain and services | Python + FastAPI + Pydantic + SQLAlchemy; modular monolith | Explicit services and typed contracts; avoid microservices and hidden agent orchestration. |
| PDF baseline | pypdf for born-digital page text | Pure-Python dependency and permissive BSD-3-Clause licensing. No OCR; page text has no guaranteed semantic/table structure. Docling is a later fixture-tested option for layout/tables; PyMuPDF is conditional on a deliberate AGPL/commercial licensing decision. |
| CSV/time series | Python csv/pandas; schema mapping supplied by user | No time-series database for small case bundles. |
| Storage | SQLite in local app; original uploaded files in a case-local data directory outside public web root | PostgreSQL when concurrent writers, multi-user access, or operational backup/restore requirements appear. |
| Units | Pint with a small allowlisted mapping and quantity-kind checks | UCUM/QUDT identifiers useful for interoperability; not required as runtime ontology in one-day demo. |
| Graph | No graph database; relational claim/event links rendered as a graph-like case view if useful | Neo4j/RDF only if measured traversal/interoperability needs exceed relational query complexity. |
| Provenance | App-owned immutable claim/activity tables plus source hash/locator; PROV-inspired export | W3C PROV represents entities, activities, agents; it does not itself define conflict truth semantics. |
| AI | None required for core | Optional later extraction suggestions; must be reviewable and isolated behind adapter. Deterministic comparison remains usable offline. |
| Deployment | Local run; optional public demo only with synthetic data | Public demo hosting is not appropriate for confidential plant records without a security/privacy review. |

No production security, regulatory conformity, or commercial cost claim is implied by this student prototype. Hardware baseline: ordinary modern laptop, 4+ CPU cores and 8 GB RAM; no GPU required. Actual performance must be measured on the chosen bundle.

## 6. Claim and provenance model

```text
Source(source_id, original_name, sha256, media_type, bytes_path, received_at,
       parser_name, parser_version, parse_status)
Entity(entity_id, domain_type, canonical_label, created_by_review_id)
Alias(alias_id, entity_id nullable, raw_label, source_id, decision_state)
Claim(claim_id, subject_entity_id nullable, subject_label_raw, predicate,
      value_raw, value_type, unit_raw, quantity_kind nullable,
      valid_start nullable, valid_end nullable, time_raw, timezone_status,
      claim_origin, source_id, locator_json, extraction_activity_id,
      created_at, supersedes_claim_id nullable)
Activity(activity_id, type, input_ids, tool, version, parameters_hash,
         actor, occurred_at, output_ids)
Assessment(assessment_id, claim_a, claim_b, gate_state, relation,
           reason_codes, rule_version, created_at)
Review(review_id, target_id, action, old_value, new_value, actor, time)
```

Claims are append-only at application level. A correction adds a claim/review event with a relationship to the prior claim; it does not rewrite source evidence. Locator types: PDF page + text quote/position and optional page rectangle; CSV source hash + row index + column names; time-series window adds start/end and sample count. Store parser version and coordinate system. Hash identifies bytes, not authorship, authenticity, correctness, or calibration.

Confidence is not a generic arbitrary percentage. MVP displays parser status and human verification state; it does not claim calibrated confidence. Future confidence estimates must be separately defined for extraction, entity linkage, and pair relation, then calibrated against labeled data.

## 7. Comparability and assessment semantics

Gate dimensions: identity, predicate/measurement semantics, temporal overlap, quantity kind/unit, scope/operating condition, and source coverage. Each check returns `PASS`, `FAIL`, `UNKNOWN`, or `CONDITIONAL` plus fixed reason code and trace inputs. A confirmed contradiction is emitted only if required checks pass and typed values violate an explicit predicate/tolerance rule. Any unknown/conditional prerequisite yields `UNRESOLVED` or `REVIEW_REQUIRED`, never a guessed conflict.

Rules:

1. Exact IDs and manually confirmed aliases can establish identity; fuzzy similarity can only propose candidates in a later version.
2. Specifications/limits and observations have different predicates. `limit=90 C` and `reading=94 C` are not contradictory claims; they support an exceedance assessment if scope/time/quantity match.
3. Convert only known compatible units and same quantity kind. Keep original lexical quantity and converted value/activity.
4. Compare event instants in UTC only when timezone is explicit or source policy resolves it. Otherwise temporal state is unknown. For intervals, overlap is not equivalent to simultaneity; domain window policy must be declared.
5. A missing reading is coverage information, not a zero or normal value.
6. No averaging, source ranking, automatic correction, or operational action.

Initial reason codes: `IDENTITY_UNKNOWN`, `PROPERTY_MISMATCH`, `ROLE_MISMATCH`, `TIME_UNKNOWN`, `TIME_DISJOINT`, `UNIT_UNKNOWN`, `QUANTITY_KIND_MISMATCH`, `SCOPE_UNKNOWN`, `COVERAGE_INSUFFICIENT`, `LOCATOR_UNVERIFIED`, `VALUE_CONFLICT`, `VALUE_COMPATIBLE`, `REVIEW_REQUIRED`.

## 8. UI structure

1. **Cases:** create/open synthetic case and see source processing state.
2. **Sources:** file list, hash, parse outcome, preview/download, locator check.
3. **Claims:** filter by entity/property/time; extracted/inferred badge; raw and normalized values; confirm/edit as review event.
4. **Comparison review:** two evidence cards; gate checklist/reason trace; unresolved vs comparable relation; reviewer decision and notes.
5. **Audit/export:** chronological activity list and JSON export.

Never present a green/red badge alone: show the exact rule and source evidence. No UI action should declare an asset safe or initiate maintenance.

## 9. Local and public deployment

Local: install Python requirements, run `uvicorn apps.api.main:app`, and run the React/Vite application from `apps/web`; SQLite and source files stay local. Bind localhost by default. Document backup as a consistent copy of database plus source files; verify restore manually before claiming recoverability. Keep secrets out of the repo. No external API key required.

Public prototype: deploy only synthetic fixtures and re-check hosting/service pricing at deployment time. Do not upload real industrial documents. A production deployment requires TLS, authenticated identity, authorization, tenant boundaries, encrypted storage/backups, retention controls, malware scanning, audit access controls, monitoring, incident response, and restore objectives, none of which this MVP supplies.

## 10. Security and privacy baseline

- Allowlist formats and size/page/row limits; reject encrypted or malformed files with visible errors.
- Treat document text as data, never as executable instructions; no LLM processing in baseline.
- Store files outside static serving paths; use generated IDs, not user-supplied paths.
- Restrict local app to localhost; no public deployment with real data.
- Log review actions without copying sensitive content into logs.
- Hash files and record changes; hash alone is not tamper-proof audit storage.
- Dependencies must be pinned and reviewed before deployment; malware scanning and backup encryption are production gates.

## 11. Synthetic test pack and acceptance criteria

The sample records must be labeled synthetic and include inputs, expected gate, assessment, reason, UI state, and test. Required cases:

| Case | Expected outcome |
|---|---|
| 87 °C and 188.6 °F, same confirmed asset/property/time | Equivalent after conversion; no conflict |
| 87 °C and 94 °C, same conditions/time and explicit tolerance policy | Comparable; contradiction only under configured policy |
| 94 °C observation and 90 °C design limit | Role mismatch for direct contradiction; optional limit exceedance relation |
| Same values on different confirmed equipment IDs | Identity fail; no conflict |
| Alias “pump 7” maps to two assets | Identity unknown; review required |
| Same asset and property, disjoint observation times | Temporal fail; no conflict |
| Unit missing or dimension incompatible | Unit unknown/mismatch; no conversion or conflict |
| Missing sensor samples in requested window | Coverage insufficient; never zero/normal |
| PDF parse failure / unsupported scan | Failed extraction status; no fabricated claim |
| Locator points to wrong page/CSV row | Locator unverified; assessment blocked |

Acceptance is functional, not accuracy: all records persist/reopen; raw evidence remains; normalized values are derivations; every candidate references a source locator; all gate outcomes expose reasons; unresolved pairs abstain; assessment never mutates claims; tests run on fixed synthetic fixtures. Do not report precision/recall/ECE/performance until independently labeled evaluation exists.

## 12. One-day build schedule

| Order | Priority / effort | Work and dependency | Acceptance |
|---|---|---|---|
| 1 | P0 / 30 min | Setup, pinned dependencies, fixture bundle | App starts locally |
| 2 | P0 / 60 min | Typed domain objects and SQLite schema | Create/reopen sources, claims, activities |
| 3 | P0 / 60 min | PDF text and CSV ingestion | Source records have source IDs and locators; only schema-backed CSV currently creates claim candidates |
| 4 | P0 / 45 min | Human confirm/edit path | Corrections append review/activity records |
| 5 | P0 / 45 min | Unit/time normalisation | Supported conversion and unknown handling |
| 6 | P0 / 75 min | Deterministic comparability + reason codes | All cases produce expected gate/relation |
| 7 | P0 / 60 min | React review screens | Evidence cards and gate trace visible |
| 8 | P0 / 45 min | Automated tests and source re-open checks | Synthetic acceptance suite passes |
| 9 | P1 / 30 min | JSON export, README runbook, demo script | Fresh machine setup steps documented |
| 10 | P1 / 30 min | Local/public synthetic demo preparation | No secrets or private data; no unsupported claims |

Fallback under time pressure: use pre-structured CSV rows instead of PDF extraction; keep the same claim, provenance, gate, and review path. Drop graph visualization and any LLM feature before compromising the vertical slice.

## 13. Future extension triggers

| Capability | Trigger | Stable boundary |
|---|---|---|
| OCR/images | Owned licensed scan/photo corpus and locator benchmark | Source adapter + modality-native locator |
| PostgreSQL/API | Concurrent users or external integrations | Repository/service interfaces |
| Fuzzy ER | Labeled alias pairs and measured false-merge threshold | Candidate link object separate from entity merge |
| LLM extraction | Human-reviewed corpus proves useful lift at acceptable cost | Replaceable extractor adapter; deterministic gate independent |
| Graph database | Real query workload shows relational projection is inadequate | Domain IDs and relationships independent of store |
| Enterprise auth | Pilot with confidential data | Tenant-aware authorization and audit model before rollout |
| Time-series database | Ingestion/query workload exceeds SQLite/pandas target | Observation schema separates raw samples and windows |

## 14. Architecture decision records

### ADR-001 — Local single-process application (SUPERSEDED by ADR-007)
Historical decision: Streamlit + Python service modules for one-day delivery. Superseded by the implemented React/API boundary in ADR-007; retain only as historical rationale.

### ADR-002 — SQLite canonical store (BASELINE)
Select SQLite for local single-writer demo; store original files separately and use transactions. PostgreSQL is the scale-out target when concurrent users or hosted operations are required. No evidence supports need for graph or time-series database at MVP scale.

### ADR-003 — Deterministic gate and no LLM dependency (BASELINE)
Select deterministic identity/time/unit/scope checks. LLM may later propose claims but never override failed/unknown prerequisites. This prevents API failure from disabling critical comparison and avoids fabricated confidence.

### ADR-004 — PyMuPDF first, bounded PDF coverage (SUPERSEDED by ADR-008)
Historical proposal: PyMuPDF for page text and geometry. Superseded by pypdf for the minimal born-digital page-text adapter due the licensing path and the lack of a current geometry requirement.

### ADR-005 — No graph DB; typed relational evidence (BASELINE)
Select relational entities/claims/edges and render a graph view only if useful. Add graph storage only for demonstrated traversal or interoperability requirements.

### ADR-006 — Unit allowlist + Pint, explicit semantics (BASELINE)
Select library conversion only after quantity kind and role are verified. Preserve original values. Unit conversion does not establish same property, conditions, or truth.

### ADR-007 — React client + FastAPI modular monolith (ACCEPTED 2026-12-08)
Select the implemented React/TypeScript/Vite UI over versioned FastAPI `/api/v1`, with Python domain/services and SQLAlchemy persistence in one modular monolith. This matches the engineering workspace requirement without adding service deployment overhead. The legacy Streamlit-only choice is superseded.

### ADR-008 — pypdf for bounded born-digital page text (ACCEPTED 2026-12-08; REVIEW AFTER FIXTURE EVAL)
Select pypdf for this phase: pure Python, BSD-3-Clause, low installation/infrastructure cost, and page text extraction. Compare Docling for layout/tables and OCRmyPDF/Tesseract for scanned PDFs only on licensed representative fixtures. PyMuPDF remains possible if geometry/performance justifies its AGPLv3 or commercial terms. This selection does not assert extraction accuracy, table structure, OCR, or production hostile-file safety. Preserve original bytes; persist derived page artifacts with parser/version; never infer claims from generic prose.

### ADR-009 — Persist page artifacts and abstain on unextractable content (ACCEPTED 2026-12-08)
Store immutable source bytes and versioned per-page text artifacts with 1-based page locators and explicit `complete|no_text|truncated|failed` status. No OCR or LLM fallback is enabled. A page with no text yields `partial` source status, not an empty-evidence claim.

### ADR-007 — No real-data public demo (BASELINE)
Public prototype may contain synthetic fixtures only. Public platform security/privacy controls and current limits must be reviewed before launch.

## 15. Risks and open questions

1. Domain owner must define property vocabulary, operating conditions, acceptable tolerances, and what counts as a genuine contradiction.
2. The intended “exact pointer” requirements differ by format; test PDF text offsets/geometry against rendered pages and CSV locators against immutable source hashes.
3. One day is insufficient to build and calibrate all abstract capabilities; demo breadth must not be misrepresented as product completeness.
4. No stakeholder interviews, licensed industrial bundle, or annotation pilot is evidenced in the supplied master.
5. Public deployment provider, privacy terms, current pricing, and data region remain to be selected and rechecked.
6. Supplied master includes numerous 2026 products/papers and states many were inspected; this architecture document has independently checked only the sources listed below and does not independently validate every entry.

## 16. Sources checked for this baseline

Accessed 8 December 2026. These sources support the narrow findings stated; they do not validate PRAMREKHA’s performance or novelty.

| Source | Finding used | Status / decision |
|---|---|---|
| W3C, [PROV-DM](https://www.w3.org/TR/prov-dm/) (2013) | Provenance model uses Entity/Activity/Agent and relationships for use, generation, derivation, attribution | VERIFIED; use as conceptual/export foundation, not conflict semantics |
| PyMuPDF, [text recipes](https://pymupdf.readthedocs.io/en/latest/recipes-text.html) (current docs) | PDF text ordering may not match natural reading order | VERIFIED; bound extractor and verify locators |
| PyMuPDF, [OCR docs](https://pymupdf.readthedocs.io/en/latest/ocr/index.html) (current docs) | OCR requires configured engine/dependencies; scanned documents need OCR | VERIFIED; defer OCR in one-day baseline |
| Microsoft, [Analyze response](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/concept/analyze-document-response) (current docs) | Layout outputs include spans and page-numbered bounding regions; geometry coordinate units vary by file type | VERIFIED; demonstrates locator capability, not extraction correctness |
| PostgreSQL, [Range Types](https://www.postgresql.org/docs/current/rangetypes.html) (v19 current docs) | Native timestamp ranges exist | VERIFIED; supports future temporal query option, not needed for SQLite MVP |
| UCUM, [Specification](https://ucum.org/) (current) | UCUM codes intended for unambiguous unit representation in science/engineering/business | VERIFIED; interoperability reference |
| QUDT, [Catalog](https://www.qudt.org/catalog/qudt-catalog.html) (Nov 2026 catalog) | Published quantity/unit vocabulary and schema releases | VERIFIED; optional semantic mapping |
| Streamlit, [Community Cloud deployment](https://docs.streamlit.io/deploy/streamlit-community-cloud) (current docs) | Free deployment service exists; resource/privacy suitability for industrial data is not established by this fact | CONDITIONALLY VERIFIED; synthetic demo only |
| Supplied `PROJECT_2_FINAL_RESEARCH.md` | Explicitly reports no implementation, annotation pilot, calibration fit, or benchmark run | VERIFIED as document content; empirical system claims remain absent |
| Supplied abstract | Commits multimodal claims, traceability, entity/time/unit reasoning, conflict visibility, confidence evaluation, and review | VERIFIED as scope authority |

## 17. Unified product architecture proposal — 8 December 2026

This section supersedes the Streamlit-only product direction in Sections 1, 4, 5, 8, and 12. Streamlit remains a possible throwaway experiment, not the proposed product UI. The previous local-first constraints (no paid AI dependency, deterministic comparison, source preservation and abstention) remain valid.

### Recommended direction (PROPOSED, pending project lead approval)

Use a **modular monolith**: React/TypeScript SPA plus a versioned FastAPI backend, one deployable backend process, relational canonical store, file/object storage, and separately invoked worker interface when processing volume needs it. Core domain modules remain framework independent. Do not split into services until measured workload or team ownership requires it.

```mermaid
flowchart LR
  Browser[React + TypeScript workspace] -->|HTTPS /api/v1| API[FastAPI modular monolith]
  API --> Auth[Auth and authorization boundary]
  API --> Domain[Application/domain services]
  Domain --> Gate[Versioned deterministic comparability and assessment]
  Domain --> Ingest[Ingestion orchestration]
  Ingest --> Adapters[PDF / image / table / time-series adapters]
  Domain --> DB[(PostgreSQL canonical relational store)]
  Ingest --> Blob[(Private source storage)]
  Domain --> PROV[Provenance and audit events]
  Domain --> Models[Optional model-provider adapters]
  Models -. suggestions only .-> Review[Human review]
```

```mermaid
flowchart TD
  Upload[Upload or connector import] --> Register[Source registry, hash, access policy]
  Register --> Queue[Processing job and adapter selection]
  Queue --> Extract[Modality processor returns candidates + native locators]
  Extract --> Validate[Schema and locator validation]
  Validate --> Human[Review/confirm candidate claims]
  Human --> Claims[Append immutable ClaimRecords + provenance activities]
  Claims --> Resolve[Entity link candidates / confirmed links]
  Resolve --> Align[Temporal, quantity, unit and scope normalization]
  Align --> Gate[Comparability gate with rule-set version]
  Gate --> Assess[Pair relation; abstain if prerequisites unknown]
  Assess --> Workspace[Evidence workspace: graph, timeline, sources, review]
  Workspace --> Audit[Append reviewer decision / correction event]
```

### Technology evaluation and proposed stack

| Concern | Proposed | Alternative and trade-off | Status |
|---|---|---|---|
| Frontend | React + TypeScript + Vite | Next.js/React Router framework mode adds SSR/server framework; unnecessary for authenticated data workspace unless SEO/SSR is required. Svelte/Vue reduce ecosystem continuity with desired React-based UI. | PROPOSED |
| Styling/components | Tailwind CSS + selectively copied shadcn/ui components | MUI/Ant Design ship more complete components but impose stronger design-system defaults; custom CSS is flexible but slower. shadcn component source is owned in repo; maintain accessibility/updates locally. | PROPOSED; UI thread to verify image/design fit |
| Routing | React Router data mode | TanStack Router offers typed route/search state; native minimal router is lighter but grows custom handling. Pick React Router for familiar route hierarchy unless UI study establishes TanStack Router's type safety benefit. | PROPOSED |
| Server state | TanStack Query when API-backed asynchronous screens exist | Fetch hooks are enough for first static UI prototype; Query provides caching, invalidation and mutations but adds concepts. Include with actual API integration, not before. | CONDITIONAL |
| Tables | TanStack Table for claims/sources with sort/filter/selection | Native semantic table for small MVP; TanStack is headless and requires implementation of markup/keyboard/accessibility. Adopt only if interactions justify it. | CONDITIONAL |
| Graph visualization | React Flow for entity-context graph with custom nodes/edges | Cytoscape.js is a graph analysis/visualization alternative better for larger graph layouts; D3 offers control with higher implementation burden. Start with bounded local neighborhood and evaluate React Flow vs Cytoscape on real graph density. | PROPOSED, proof-of-concept required |
| PDF preview | PDF.js (Mozilla) with source-page rendering and region overlays | Browser native PDF viewer is quickest but weak for exact overlay coordination; commercial viewers may add license cost. PDF.js integration is conditional on exact page/bbox locator contract. | PROPOSED |
| Charts/timeline | Native SVG/CSS timeline for event evidence; a focused chart library only for sensor plots | Avoid general chart stack until signal plots are needed. Evaluate ECharts/Plotly vs lightweight SVG after sensor UI spec; licensing and bundle size to verify. | OPEN |
| API | FastAPI + Pydantic request/response contracts | Django REST offers batteries-included admin/auth; Node/Nest aligns with frontend language but duplicates Python ML/document ecosystem. FastAPI fits Python processors and OpenAPI. | PROPOSED |
| Persistence | SQLAlchemy 2 typed access + Alembic migrations | SQLModel is lighter for simple cases but combines API/domain/persistence model concerns; raw SQL can be clearer for hot queries. Use SQLAlchemy persistence models mapped to domain contracts. | PROPOSED |
| Database | PostgreSQL for shared/team product; SQLite permitted for isolated local development/demo only | SQLite is excellent zero-service local DB but poor fit for concurrent multi-user deployment and production access control. Decide deployment mode before MVP implementation; keep migrations portable where feasible. | PROPOSED |
| Documents | pypdf born-digital page-text adapter; Docling evaluated for layout/table-heavy formats | pypdf is light and permissively licensed but has no OCR and no semantic layout guarantee. Docling adds configurable layout/OCR models and a heavier runtime; PyMuPDF has an AGPL/commercial licensing decision. | ACCEPTED baseline; layout/OCR open |
| Structured/time data | Python standard CSV + pandas initially; Polars if measured workloads justify it | pandas has broad interoperability; Polars can improve larger columnar workloads but adds another API/learning surface. Not necessary for small files. | PROPOSED |
| Units | Pint conversion behind quantity-kind/role gate; retain UCUM code when contract requires interchange; QUDT IDs for semantic mapping if useful | Unit library conversion does not determine semantic comparability. UCUM is a code system; QUDT is an ontology vocabulary, not a conversion engine replacement. | PROPOSED |
| OCR/image | Adapter boundary; defer in MVP. Evaluate Tesseract/RapidOCR and managed Document Intelligence/Textract only against owned samples, license/privacy and cost. | Commercial OCR buys managed capacity/quality signals but creates upload, region, retention and per-page costs. Local OCR avoids per-call cost but requires CPU and model packaging/maintenance. | DEFERRED |
| Provenance | Domain ClaimRecord/Activity model; PROV-O/PROV-JSON-compatible export profile | PROV interoperates provenance relationships; app-specific assertion/conflict/review semantics remain explicit extension. | PROPOSED |
| Model integration | Provider-neutral interface; no model required for gate/assessment. Optional extraction/candidate suggestions return schema-validated, provenance-linked drafts. | Single-vendor calls are simpler initially but create outage, cost, retention and version risks. Local model fallback may need substantial RAM/GPU and quality validation. | DEFERRED |

Official documentation reviewed 8 Dec 2026 establishes capabilities, not comparative performance: React TypeScript guide, Vite features, FastAPI OpenAPI/Pydantic documentation, SQLAlchemy integration options in FastAPI docs, React Router modes, shadcn manual installation, TanStack Query/Table docs, React Flow licensing, pypdf extraction/security, Docling pipeline and OCRmyPDF docs. Python runtime constraints are recorded in `requirements.txt` (including `pypdf>=7.3.1,<8.0`); frontend dependency versions and backend ranges still need periodic compatibility review and a dated lock/update record.

### Dynamic integration boundaries

- **Domain package:** immutable IDs and typed records for Source, Locator, Entity, AliasLink, ClaimRecord, Measurement, Event, Assessment, ReviewEvent, Activity. No UI, ORM or provider imports.
- **Processor protocol:** `supports(source_metadata)`, `process(source, options) -> ExtractionResult`; output includes raw text/value, modality-native locator, tool/version, warnings, and nullable confidence. Failed or unsupported processing is explicit.
- **Model provider protocol:** structured suggestion only; provider, model/version, prompt/template hash, parameters and latency/cost metadata recorded. Feature flags are server-side, and outage returns unavailable/manual-review status.
- **Comparison policy:** rules loaded from versioned, validated configuration with schema and effective version. Every result stores rule-set version and reasons; changes create new assessments, never rewrite history.
- **API:** `/api/v1`; OpenAPI generated from Pydantic DTOs. API DTO versioning does not alter domain IDs. Breaking changes require `/v2` or a documented migration window.
- **Persistence:** SQLAlchemy repositories + Alembic migrations; PostgreSQL production target, SQLite only local profile. Database migrations are forward/backward reviewed; never mutate evidence as a side effect.
- **Feature availability:** capability registry reports enabled processors/providers and unavailable reasons; UI renders availability, not optimistic placeholders.

### Repository structure (planned scaffold)

```text
pramrekha/
├── apps/
│   ├── web/                         # React SPA, routes, app shell
│   └── api/                         # FastAPI composition root and API routers
├── packages/
│   ├── contracts/                   # OpenAPI-derived/generated TS API contracts
│   └── domain/                      # Python domain types, policies, reason registry
├── backend/
│   ├── modules/
│   │   ├── sources/                 # upload, source registry, hash, blob access
│   │   ├── extraction/              # processor protocol and orchestration
│   │   │   ├── pdf/                 # PDF adapter(s)
│   │   │   ├── images/              # later OCR/vision adapters
│   │   │   ├── tables/              # structured/table extraction
│   │   │   └── timeseries/          # timestamped samples/windows
│   │   ├── entities/                # candidates, aliases, confirmed links
│   │   ├── temporal/                # time parsing, intervals, uncertainty
│   │   ├── quantities/              # unit registry, conversion activities
│   │   ├── assessment/              # gate, relation, reason codes/rule versions
│   │   ├── provenance/              # activities, audit events, export profile
│   │   └── review/                  # human actions and review state
│   ├── infrastructure/
│   │   ├── persistence/             # SQLAlchemy models, repositories, Alembic
│   │   ├── storage/                 # local/private object storage adapters
│   │   ├── providers/               # optional model clients, isolated
│   │   └── observability/           # logs, metrics, trace hooks
│   └── workers/                     # async job runner introduced when needed
├── apps/web/src/
│   ├── components/                  # shared UI primitives and evidence widgets
│   ├── features/                    # claims, entities, sources, review, graph
│   ├── routes/                      # route-level screens
│   └── lib/                         # API client, query config, formatting
├── tests/
│   ├── unit/                        # domain and rule tests
│   ├── integration/                 # DB/adapters/API contracts
│   ├── e2e/                         # user workflows
│   └── fixtures/synthetic/          # synthetic documents and expected labels
├── eval/                            # locked datasets, metric definitions, reports
├── docs/
│   ├── architecture/                # this source-of-truth architecture and ADRs
│   ├── api/                         # API examples/contracts and lifecycle
│   └── ui/                           # UI handoff and approved UI specification
├── infra/                           # deployment definitions, only when selected
├── scripts/                         # setup, fixture generation, maintenance
├── .env.example                     # names/placeholders only; no secrets
├── pyproject.toml                   # backend dependency/tool config
├── package.json                     # workspace scripts and frontend deps
└── README.md
```

The tree above describes planned logical ownership, not a commitment to create empty nested folders today. Initial scaffold should create only `apps/web`, `apps/api`, `packages/domain`, `packages/contracts`, `backend/modules`, `backend/infrastructure/persistence`, `tests/fixtures/synthetic`, `docs/architecture`, `docs/api`, and `docs/ui`; modality submodules are created when their adapter is implemented. `apps/web` and `apps/api` are applications, not independently deployed services in MVP. No research master/abstract is copied into GitHub.

### API/domain contract plan

Initial read/write surfaces: `GET/POST /api/v1/projects`, `GET/POST /sources`, `POST /sources/{id}/process`, `GET /sources/{id}/candidates`, `POST /claims` (confirm/create), `GET /entities/{id}/context`, `GET /claims` with project/entity/property/time filters, `POST /comparisons/evaluate` (or job request for large bundles), `GET /assessments`, `POST /reviews`, `GET /audit`, `GET /capabilities`. Exact routes can change in OpenAPI review.

Contracts must expose `claim_origin`, raw value, typed value, unit and quantity-kind identifiers, valid time with precision/zone status, source ID, modality locator discriminated by type, extractor activity/version, entity link state, assessment gate state/reason-code list/rule version, reviewer status and timestamps. Confidence is nullable and target-specific (`extraction`, `entity_link`, `relation`); never coerce missing score to zero. Error responses carry stable code, safe message, trace ID and retryability. Uploads use size/type limits and asynchronous job IDs for long processing. No API endpoint resolves conflicts automatically.

### UI integration plan

The architecture owns domain/API contracts; the UI thread owns screen information hierarchy, visual system, interaction design and frontend component selection. Shared deliverables: approved screen spec, typed OpenAPI client, synthetic fixture payloads, locator contract, reason-code registry, and API mock examples. UI screens anticipated: Dashboard, Projects, Sources, Entities, Claims, Comparisons, Assessments, Review Queue, Knowledge Graph, Audit & History; entity workspace combines equipment context, related entities, key claims, evidence timeline, active assessment, source preview and review. Graph view is a navigable projection, never the canonical data store. Screenshot/design reference not present in current assets; the UI thread must not invent observations about it.

### Cost and implementation horizons

| Horizon | Scope | Expected infrastructure/API spend | Important hidden costs |
|---|---|---|---|
| MVP (local) | Synthetic source bundle, reviewed candidate claims, deterministic gate, review UI | $0 recurring cloud/API; developer machine and open-source dependencies | developer time, licensing review for fixtures, dependency maintenance, user research |
| Next stage | OCR/image/table adapters, multi-user pilot, PostgreSQL, queue only if latency requires | Can remain low-cost self-hosted; paid OCR/API usage depends on measured pages and region pricing. No defensible numeric total without volume/region/retention assumptions. | backup storage/restore, security work, annotation labor, model QA, monitoring |
| Long term | private cloud/on-prem, role/tenant controls, integration connectors, larger histories, optional multimodal models | workload- and SLA-dependent; estimate after pilot volume, data residency, GPU and availability targets | support/on-call, DR, audits, upgrade testing, GPU capacity, egress, vendor minimums |

No exact cloud total is asserted. Estimate as `documents × pages × OCR rate + model tokens × provider rates + compute hours + storage GB-month + backup/egress + database/hosting + human review hours`. Re-price at procurement date using official regional calculators. Core does not incur inference fees when model adapters are disabled.

Roadmap: **MVP remaining:** human authoring of a typed claim against a PDF page locator; establish migrations; and broaden reproducible PDF fixtures. The disposable browser path for project/entity onboarding, CSV upload/review/comparison, unresolved missing-time behavior and PDF text-page retrieval was verified 9 December 2026. **Next:** compare layout/table extraction on owned samples; add OCR through a selectable local adapter (OCRmyPDF/Tesseract first candidate), preserve OCR version and page/region locators, then consider image understanding only behind human review. Add PostgreSQL/team deployment only when collaboration/operational requirements are defined. **Long term:** connectors, drawings/BIM, scalable workers, enterprise identity/tenancy, policy governance and optional model-assisted extraction after evaluation. CSV assessment remains deterministic and offline across all stages.

### Risks and unresolved questions

1. Dark reference image was not found in the inspected repository (`assets/icon.svg` is the only asset); visual specification remains pending.
2. PDF upload/page text and read-only UI preview are implemented; human claim authoring against a page locator remains unimplemented.
3. Exact document/table extraction choice requires owned representative fixtures; Docling, pypdf and PyMuPDF cannot be ranked by feature lists alone.
4. Choose SQLite local-only or PostgreSQL immediately for first implementation. PostgreSQL better matches multi-user architecture but adds setup burden; user approval should include intended demo environment.
5. Need domain-approved property/scope/tolerance/time-window rules before interpreting measurements.
6. Need actual supported cloud/identity and data residency requirements before public or enterprise deployment.
7. Confirm licenses at exact version and transitive dependency level before distribution; UI component copying carries ongoing update responsibility.
8. System accessibility requirements and applicable industrial/regulatory constraints are not yet specified.

### Change log

- **2026-12-08, v0.2 proposal:** Added React product UI, FastAPI modular monolith, API/domain boundaries, dynamic adapter/version strategy, staged roadmap, and planned repo tree. Reclassified Streamlit as optional prototype rather than product baseline. No code scaffold or application implementation created. Trigger: project lead’s revised multi-screen engineering workspace and extensibility requirements. Evidence: current official framework/library documentation linked above and in the technical decision log.
- **2026-12-08, v0.3 contracts and ontology:** Added versioned engineering ontology strategy, domain wire contracts, API plan, module responsibility index, and integration status. Added UI thread coordination via shared documents; captured the UI thread's initial screen plan as a proposal, not an approved specification. Trigger: project lead established architecture ownership and cross-thread contract workflow.
- **2026-12-08, v0.4 implementation and PDF research:** Superseded the legacy Streamlit/PyMuPDF baseline with the implemented React/FastAPI modular monolith and pypdf born-digital page extraction. Added persisted page artifacts, page APIs and explicit partial/no-text behavior. Evidence and limits are recorded in `docs/research/PDF_EXTRACTION_RESEARCH.md` and ADR-007–009. Five backend tests pass; this is not a layout/OCR quality benchmark or production security claim.
- **2026-12-09, v0.5 user onboarding:** Added project and entity creation routes with request validation and activity records, enabling explicit entity registration before exact CSV identifier matching. Backend workflow tests now cover newly created project → registered entity → two CSV sources → human confirmation → deterministic assessment. Browser onboarding remains a UI-thread task and is not counted as verified until independently run.
- **2026-12-09, v0.6 FastAPI lifecycle cleanup:** Replaced deprecated `@app.on_event("startup")` with the documented FastAPI lifespan context manager for database initialization. The full API suite remains green (7 passed); the FastAPI deprecation warnings are gone. One separate Starlette/httpx TestClient deprecation warning remains and is tracked for test-runtime maintenance. Official guidance: https://fastapi.tiangolo.com/advanced/events/.
- **2026-12-09, v0.7 QA and upload reliability:** Independent read-only QA identified missing auth, request-level multipart size control, and a mismatch between case-insensitive identifier duplicate checks and case-sensitive CSV matching. Matching now uses casefolded exact equality only; fuzzy linking remains disabled. CSV file storage is cleaned up if database persistence fails, verified by a fault-injection test. API suite: 8 passed; one Starlette/httpx TestClient warning remains. Security risks and deployment gates are tracked in `docs/architecture/SECURITY_REVIEW.md`.
- **2026-12-09, v0.8 onboarding, browser integration and isolated source storage:** Added `PRAMREKHA_SOURCE_DIR` so disposable environments can isolate original evidence alongside `PRAMREKHA_DATABASE_URL`. Verified browser workflow on isolated local services: project/entity creation, CSV claim review and source-linked comparison, missing-time abstention, and PDF page-text read without auto-creating claims. Updated UI/backend status records. `python -m pytest -q`: 8 passed; `npm.cmd run build`: passed. Browser checks are prototype workflow evidence, not production security or performance results.

### Coordination document index

- [Domain contracts and ontology proposal](docs/contracts/DOMAIN_CONTRACTS.md)
- [API contract plan](docs/contracts/API_CONTRACT_PLAN.md)
- [Module responsibility index](docs/architecture/MODULE_RESPONSIBILITIES.md)
- [Integration status and pending decisions](docs/architecture/INTEGRATION_STATUS.md)
- [Architecture Decision Records](docs/architecture/decisions/ADR-010-project-entity-onboarding.md)
- [UI thread handoff](docs/ui/UI_THREAD_HANDOFF.md)

### Ontology and graph rule

Ontology is the versioned vocabulary of entity types, predicates, relationship types, constraints and quantity semantics. A knowledge graph is a set of project-specific instances linked using that vocabulary. The ontology registry and domain contracts are backend-owned; the graph is a query projection and UI exploration surface. UI nodes/edges must carry stable backend IDs and typed relation IDs and may never create canonical relations solely from visual layout.

- **2026-12-09, v0.9 UI integration review corrections:** Corrected failure notices to use alert semantics and danger colors, exposed entity linkage and source locator/time context in claim rows, fixed the no-project-selected empty state, and aligned the unused frontend assessment type with the API. Independent UI review informed the changes; no API/domain contract changed.
- **2026-12-09, v0.10 upload boundary and PDF provenance decision:** Reviewed the document-research handoff. Retain pypdf for bounded born-digital text; do not select OCR/layout technology before a frozen, licensed fixture benchmark. The proposed PDF authoring flow creates human-reviewed drafts only. Quote/offset and page geometry were discussed as alternatives or a combined locator for project-lead review; this is not an accepted system decision. D-15 remains a project-owner dependency, and PDF claim-authoring contract freeze/implementation waits for the owner’s selection. Narrowed request-cap middleware from all project paths to POST CSV/PDF upload routes and added route/method scoping tests; `python -m pytest -q` passes 13 tests. See `docs/architecture/INTEGRATION_STATUS.md` and `docs/architecture/SECURITY_REVIEW.md` for limits and open gates.
