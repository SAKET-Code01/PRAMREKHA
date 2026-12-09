# PRAMREKHA Domain Contracts — v0.1 proposal

**Owner:** master architecture/backend. **Consumers:** API, persistence, UI, evaluators.  
**Status:** v0.3 shared proposal with implemented project/source/page-artifact subset. Changes require dated decision-log entry and UI impact review.

## Invariants

1. Source bytes and source identity are retained; hash proves byte identity only.
2. Claims are immutable assertions. Corrections, extraction reruns and reviewer changes append new records/activities and link to prior records.
3. Extracted and inferred claims are distinct. Inference identifies all parent claims and method/version.
4. Entity resolution produces candidate or confirmed links with evidence and decision history; aliases are never destructively merged.
5. Every claim has a source reference or an explicit derived-from chain. No fabricated locator.
6. Unknown is represented explicitly; missing is not zero, normal or pass.
7. Assessment is separate from Claim and records exact policy/rule version and reasons.
8. Confidence is optional, typed by target and method; `null` means unavailable, never zero.

## Core wire/domain objects

```yaml
Project:
  id: string
  name: string
  description: string
  data_origin: synthetic_fixture|user_created|user_uploaded|unknown
  source_count: integer
  entity_count: integer
  claim_count: integer

Source:
  id: string
  project_id: string
  name: string
  media_type: string
  sha256: string
  byte_size: integer
  created_at: RFC3339 timestamp
  processing_status: queued|running|succeeded|partial|failed|unsupported
  data_origin: synthetic_fixture|user_uploaded|unknown
  content_available: boolean
  page_count: integer|null
  pages_with_text: integer|null
  retention_class: string|null

Locator: # discriminated union; all indices have declared base/convention
  kind: pdf_page|pdf_text|pdf_region|image_region|table_cell|csv_cell|timeseries_window|external_record
  source_id: string
  page_number: integer|null  # 1-based when PDF
  quote: string|null
  text_start: integer|null
  text_end: integer|null
  coordinate_space: string|null
  polygon: number[][]|null
  row_index: integer|null
  column_key: string|null
  sample_start: RFC3339|null
  sample_end: RFC3339|null
  sample_count: integer|null
  locator_status: verified|unverified|stale|unavailable

SourcePageArtifact: # immutable derived extraction output; never a ClaimRecord
  id: string
  source_id: string
  page_number: integer  # 1-based
  text: string
  extraction_status: complete|no_text|truncated|failed
  extractor_name: string
  extractor_version: string
  created_at: RFC3339 timestamp

Entity:
  id: string
  project_id: string
  type_id: string            # OntologyType ID, versioned
  label: string
  identifiers: Identifier[]
  lifecycle: active|retired|unknown

EntityLink:
  id: string
  left_entity_or_mention_id: string
  right_entity_id: string|null
  state: candidate|confirmed|rejected|ambiguous
  method: exact_id|alias_rule|probabilistic|human
  evidence_activity_id: string
  score: number|null          # only if calibrated/scoped; otherwise null

Claim:
  id: string
  subject_entity_id: string|null
  subject_mention: string|null
  predicate_id: string        # ontology term/property
  value: scalar|Quantity|Interval|Text|Boolean|StructuredValue
  claim_origin: extracted|inferred|human_asserted
  source_id: string|null
  locators: Locator[]
  activity_id: string
  valid_time: TimeInterval|null
  recorded_at: RFC3339 timestamp
  status: active|retracted|superseded
  derived_from_claim_ids: string[]
  supersedes_claim_id: string|null

Quantity:
  magnitude_raw: string
  unit_raw: string|null
  magnitude_si: decimal|null
  unit_code: string|null       # UCUM where known
  quantity_kind_id: string|null
  statistic: instant|mean|peak|rms|integral|unknown
  uncertainty: MeasurementUncertainty|null
  conversion_activity_id: string|null

TimeInterval:
  start: RFC3339|null
  end: RFC3339|null
  original_time_text: string|null
  source_timezone: string|null
  precision: year|month|day|hour|minute|second|subsecond|unknown
  clock_quality: synchronized|estimated|unknown

Assessment:
  id: string
  claim_ids: string[]
  comparability: pass|conditional|fail|unknown
  relation: contradicts|supports|compatible_nonidentical|no_direct_relation|unresolved
  reasons: Reason[]
  confidence: Confidence|null
  policy_version: string
  created_at: RFC3339 timestamp

Activity:
  id: string
  kind: ingest|extract|normalize|link|assess|review|export
  used_ids: string[]
  generated_ids: string[]
  software_name: string|null
  software_version: string|null
  model_id: string|null
  parameters_digest: string|null
  occurred_at: RFC3339 timestamp
  actor_id: string|null

Review:
  id: string
  target_id: string
  action: confirm|correct|reject|defer|reopen
  reason: string|null
  actor_id: string
  occurred_at: RFC3339 timestamp
  resulting_record_id: string|null
```

`Reason` is `{code, parameters, message_key, evidence_refs[]}`. `Confidence` is `{target, value, method, calibration_dataset_id, calibration_version}` and is omitted/null unless meaningful and validated. Never expose an uncalibrated model self-rating as calibrated confidence.

## Ontology strategy

Ontology defines versioned concepts, properties, constraints and permitted relationship types. The knowledge graph consists of project-specific instances conforming to those concepts. Ontology registry is canonical; graph visualization is a query projection.

Initial profile is deliberately small and extensible:

- `Project`, `Facility`, `System`, `Equipment`, `Component`, `Location`, `Person/Organization`, `Document`, `Sensor`, `Measurement`, `Event`, `Specification`, `Inspection`.
- Asset containment: `PART_OF` (Component→Equipment→System→Facility), `LOCATED_AT` (Asset→Location), `MEASURES` (Sensor→Property/Equipment), `ALIAS_OF` (mention→entity, with link state), `CONNECTED_TO` (typed engineering relation).
- Evidence links: Source `CONTAINS` Locator; Claim `ASSERTS_ABOUT` Entity/mention; Claim `SUPPORTED_BY` Source/Locator; Claim `DERIVED_FROM` Claim; Assessment `EVALUATES` Claims; Activity `USED`/`GENERATED`; Review `ACTED_ON` record.
- Claim predicates and relationship types are ontology IDs with label, definition, domain/range, unit/quantity-kind constraints, deprecation/supersession, and version.
- Type extensions must be namespaced, reviewed, and non-breaking; data records retain ontology version. Unknown terms remain unresolved extension candidates, never silently coerced.

MVP keeps ontology definitions as versioned JSON/YAML checked by Pydantic/JSON Schema; no RDF store or graph database is required. Add RDF/OWL export only when interoperability use case is defined; PROV-O maps provenance, not all engineering semantics. A graph DB is justified only by measured traversal/query needs or a target integration requiring it.

## Status enums and lifecycle

Processing state is independent from claim validity. Link state is independent from entity identity. Comparability is independent from pair relation. Review status is independent from assessment result. UI must display these separately. Assessment reruns create a new immutable assessment under a new rule version; they do not mutate old claim records or erase reviewer decisions.

## Change log

- **2026-12-08, v0.2:** Added `SourcePageArtifact` as a derived extraction record (separate from claims), `pdf_page` as a 1-based locator kind, and explicit `complete|no_text|truncated|failed` states. UI impact: Sources page/detail, PDF preview/page navigation, capability state, and plain-text handling of untrusted source content. See `docs/ui/UI_THREAD_HANDOFF.md`.
- **2026-12-08, v0.3:** Added `data_origin` to project/source DTOs and source capability metadata (`content_available`, PDF page counts) so API consumers can label synthetic projects without labeling uploaded evidence synthetic, and can choose preview actions from API truth.
- **2026-12-09, v0.4:** Added `user_created` project origin and create request/response contracts for projects and typed entities. CSV entity linking uses casefold-normalized exact identifier equality only after an entity has been explicitly registered; no fuzzy/automatic merge is implied. Create operations append activity records.

## JSON ingestion locator contract (v0.5, 2026-12-09)

- JSON source media type: `application/json`. Original UTF-8 bytes remain in source storage and SHA-256 remains attached to source/claim records.
- Record identity uses RFC 6901 JSON Pointer. Tokens escape `~` as `~0` and `/` as `~1`; arrays use zero-based indexes. Empty pointer denotes a root object.
- Eligible record object has direct scalar non-empty `entity_id`, `predicate_id`, and `value`. Optional `unit`/`timestamp` are retained when present. Nested record objects are independently discoverable.
- Claim locator kind is `json_pointer`; locator JSON includes source ID/name/hash, record pointer, and field locators with exact member pointers and original values. Claims are pending review.
- Duplicate keys, non-finite numeric values, malformed UTF-8/JSON and scalar root values are rejected. Preview includes up to 1000 candidate records and explicit truncation; claim creation accepts only selected eligible pointers from the retained source. Repeated pointer submissions return 409.
- API routes under `/api/v1`: `POST /projects/{project_id}/sources/upload-json`, `GET /sources/{source_id}/json-preview`, and `POST /sources/{source_id}/json-claims`.
- Limit: canonical direct field names only; this is not an arbitrary-schema mapping UI. JSON Pointer locates a structural value, not a page or byte offset.
- **2026-12-09, v0.5:** Added selected-record JSON ingestion, pointer provenance, upload validation and pending-review semantics; see integration status.


## DOCX evidence locator contract (v0.6, 2026-12-09)

- Media type is `application/vnd.openxmlformats-officedocument.wordprocessingml.document`; macro-enabled `.docm` is not accepted. Original bytes and SHA-256 remain attached to source/claim.
- Preview blocks are non-empty body paragraphs and table cells in document order. Paragraph locators use zero-based `paragraph_index`; table-cell locators include zero-based `table_index`, `row_index`, and `column_index`. All include `block_index` for preview navigation.
- Claim creation verifies the complete locator and exact selected excerpt against the retained, hash-verified source. Claims are human-authored and pending review; no NLP extraction is implied.
- API routes under `/api/v1`: `POST /projects/{project_id}/sources/upload-docx`, `GET /sources/{source_id}/docx-preview`, `POST /sources/{source_id}/docx-claims`.
- Upload is limited to 10 MiB; package inspection applies 100 MiB total uncompressed and 10,000-member caps. Preview is limited to 2,000 blocks. No macro execution or external inference.
- Limits: images, headers/footers, footnotes, tracked changes, layout and OCR are outside this extractor. Paragraph and cell indexes are structural locators, not visual coordinates.
- **2026-12-09, v0.6:** Added structured DOCX preview and exact-source claim authoring to existing Sources UI; verification and limitations are recorded in `docs/IMPLEMENTATION_STATUS.md`.
