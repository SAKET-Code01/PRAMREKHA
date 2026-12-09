# PRAMREKHA UI Thread Handoff

**Status:** API-only frontend implemented for current list/upload/review/assessment/PDF page capabilities. Latest implementation details are in `IMPLEMENTATION_STATUS.md`; earlier dated checkpoints below are historical and may be superseded.
**Reviewed:** 8 December 2026.
**Architecture source:** [`../../PRAMREKHA_MVP_ARCHITECTURE.md`](../../PRAMREKHA_MVP_ARCHITECTURE.md), especially Sections 17 onward.

## Reference review

Both screenshots were attached in the active conversation and reviewed. They are not in the shared repository assets; the repository currently contains `assets/icon.svg` only. Screenshot 1 is a dark entity workspace with global navigation, entity context, claims, timeline, active assessment, and source preview. Screenshot 2 is a light assessment workspace with a strong claim-to-claim comparison, visible validation checks, unresolved outcome explanation, PDF/CSV previews, and provenance details.

The dark entity view offers broad investigation context and an efficient sense of place, but its simultaneous graph, related-entity list, claims table, timeline, assessment, preview, and global navigation make the main work surface crowded. It also presents “Comparable (86%)” confidence, which conflicts with the current architecture's rule against generic/un-calibrated confidence percentages. The light assessment view has clearer evidence hierarchy and better focused comparison; the side details and dual previews use space heavily but support source verification. Its content should be adapted to the domain rule: missing time and operating conditions must result in unresolved/review-required, not a confident contradiction.

**Proposed direction:** a restrained dark shell with low-chrome content surfaces, generous separation between evidence and interpretation, and a focused assessment workspace as the default investigation pattern. Entity context is available through a compact overview and optional graph route/drawer, not as a permanently competing panel. A light theme can be supported through semantic tokens after the dark reference is confirmed as the preferred theme. Preserve the assessment screen's explanation-first hierarchy and the entity screen's navigable case context; omit decorative widgets and uncalibrated scores.

## Architecture alignment and capability truth

The updated master proposes React/TypeScript/Vite, Tailwind and selective shadcn/ui, a React SPA over versioned FastAPI `/api/v1`, immutable claim records, source locators, explicit aliases, deterministic gate checks, reason codes, review events, provenance, and capability reporting. This replaces the earlier Streamlit-only product direction. Frontend must render API capability/state and must not infer domain outcomes.

Current capability state: CSV upload/review/assessment and born-digital PDF page-text upload/read are implemented. PDF text is not automatically converted to claims. Scanned pages have `no_text` and the source reports `partial`; OCR, table reconstruction and image understanding remain unavailable. The frontend excludes records marked `synthetic_fixture`; it never substitutes fixtures or renders fabricated business content.

## PDF contract handoff — 8 December 2026

Architecture has added the following v1 endpoints and shared object contract in `docs/contracts/API_CONTRACT_PLAN.md` and `docs/contracts/DOMAIN_CONTRACTS.md`:

- `POST /api/v1/projects/{project_id}/sources/upload-pdf`: multipart field `file`; 10 MiB and 100-page limits. Response returns `source_id`, `sha256`, `processing_status`, `page_count`, `pages_with_text`, `candidate_claims: 0`, extractor name/version, warnings, and activity ID.
- `GET /api/v1/sources/{source_id}/pages`: page number (1-based), `pdf_page` locator, extraction status, character count, extractor/version.
- `GET /api/v1/sources/{source_id}/pages/{page_number}`: page text, same locator, extraction status and extractor/version.
- `GET /api/v1/sources/{source_id}/content`: original PDF bytes.

Recommended screen behavior: expose PDF upload based on `capabilities.processors.pdf.status=partial`; show an honest “page text only; scanned pages need OCR” description. On source detail, show original PDF preview alongside the extracted text page selector. Keep page text visually distinct from ClaimRecords; no candidate/assessment UI should be fabricated because PDF upload returns zero claims. Surface `partial`, `no_text`, `truncated`, `failed`, malformed, encrypted, and over-limit states. Escape/render text as plain evidence; uploaded text is untrusted data. A human claim-authoring action against the page locator is a separate proposed endpoint and is not yet implemented.

**UI implementation request:** confirm the planned source-detail/upload components that will consume these endpoints, and add the PDF upload plus read-only page text path before adding PDF-derived claim authoring. Report any contract mismatch before changing local DTOs.

### API contract confirmation — 8 December 2026

- `GET /api/v1/projects` returns a JSON array of `{id,name,description,source_count,entity_count,claim_count,data_origin}`. `data_origin` is `synthetic_fixture` only for the seeded demo project; future/unclassified project rows return `unknown`. An empty database can return `200 []` (normal local startup currently seeds the demo project).
- `GET /api/v1/entities?project_id=...` returns a JSON array of `{id,project_id,type_id,label,identifier,description}`; no matches, including a project filter with no entities, returns `200 []`. `GET /api/v1/entities/{id}/context` returns `404 ENTITY_NOT_FOUND` for an unknown entity. `GET /api/v1/projects/{id}/sources` returns `404 PROJECT_NOT_FOUND` for an unknown project.
- `GET /api/v1/sources` and `/sources/{id}` return source metadata with `{id,project_id,name,media_type,sha256,processing_status,description,data_origin,content_available,page_count,pages_with_text}`. Page counts are integers when PDF page artifacts exist and `null` for non-PDF sources or PDF fixtures without stored artifacts. Uploaded local bytes set `data_origin=user_uploaded`; seeded demo source records set `synthetic_fixture`; unclassified data is `unknown`. `content_available` is the server's current safe-path/file check. A subsequent `/content` request can still fail if the file changes or disappears; handle its coded 404.
- Entity context embeds the same source metadata in each claim's `source` object, or `null` if its source row is absent. The context currently has `relationships: []` and no entity-level project metadata beyond the entity object.
- PDF upload response is `{source_id,project_id,sha256,processing_status,page_count,pages_with_text,candidate_claims:0,extractor:{name,version},warnings,activity_id}`. `GET /sources/{id}/pages` returns an array; a page read returns `{source_id,page_number,locator:{kind:"pdf_page",source_id,page_number},text,extraction_status,extractor:{name,version}}`.

UI impact: remove hardcoded `pump-p102`/first-project selection assumptions; honor explicit selection and API empty states, display project/source origin from DTOs, use `content_available` for preview affordances, and render PDF `partial/no_text` states without inventing a claim. These changes are now documented in the API/domain contract change logs.

Ontology and knowledge graph must remain distinct in UI language. Ontology is the typed vocabulary/semantics of entity and concept types/relations; the graph is an optional exploration view over actual records and relationships. Architecture currently defers a general ontology/KG database, so ontology editing/browsing is not an MVP feature. The Knowledge Graph screen should be hidden/disabled with an explicit capability reason until a graph projection API is available.

## Proposed hierarchy and navigation

Global shell: project/case context, search only when backed by a real search endpoint, primary navigation, capability-aware status, and account/settings only when auth exists. Keep app navigation stable across screens. Main routes: Dashboard; Projects; Sources; Entities; Claims; Comparisons; Assessments; Review Queue; Knowledge Graph (conditional); Audit & History.

Entity workspace: compact entity header and identity/link state; tabs for Overview, Claims, Comparisons/Assessments, Evidence, Relationships (conditional), and History. Overview uses a key-claims list and evidence timeline. Assessment detail opens a focused comparison: two immutable claim cards; comparability checks and reason codes; assessment relation/explanation; linked source previews; provenance; review actions. On wide screens, one source preview can be open alongside the comparison; a second source is switchable or split view. On narrow screens, stack claims/checks and use a source drawer.

## Reusable component proposal

Organize components by responsibility rather than creating a component for every screenshot panel:

- `app/`: ApplicationShell, SidebarNavigation, TopNavigation, route/error boundary.
- `ui/`: accessible primitives and theme tokens; shadcn-derived components only when needed.
- `evidence/`: EvidenceCard/ClaimCard, SourceCitation, LocatorLink, ProvenancePanel, SourcePreview, CSVDataViewer, PDFViewer (conditional), EvidenceTimeline.
- `assessment/`: ComparisonPanel, GateChecklist, ReasonCodeList, AssessmentSummary, ReviewActionPanel.
- `entities/`: EntityHeader, EntityIdentityState, RelatedEntitiesList, EntityRelationshipGraph (conditional).
- `data/`: FilterToolbar, semantic DataTable, Empty/Loading/Error/Unavailable states.

Use shared state/display components with variants (status, density, modality, read-only/reviewable) and typed API DTOs. Avoid separate near-identical cards for each route. Components must render raw and normalized values distinctly and include transformation lineage when supplied.

## Data/API dependencies by screen

| Screen | Required API data | Dependency / current gap |
|---|---|---|
| Dashboard | project summary, processing jobs, review counts, recent activities | Summary endpoint/aggregation is not specified; do not derive unsupported metrics client-side. |
| Projects | project list/create and project-level case metadata | `GET/POST /projects` proposed; project schema and project/case distinction need final DTO. |
| Sources | source metadata/hash, parse status, source retrieval, processing job and candidates | `GET/POST /sources`, process and candidates proposed; preview/download authorization and locator retrieval contract required. |
| Entities | entity identity/type, aliases and link state, context/relations | `GET /entities/{id}/context` proposed; exact alias/link history and ontology semantics DTO open. |
| Claims | immutable claim fields, entity link, raw/typed value, unit/quantity-kind, valid time, source locator, origin/review status | `GET /claims` filters proposed; pagination/sort/filter contract and corrections/supersession semantics needed. |
| Comparisons | claim pair, each gate dimension state, reasons/trace inputs, relation, rule version | `POST /comparisons/evaluate` proposed; response schema and persistence/job semantics open. |
| Assessments | assessment relation, claim IDs, reasons, rule version, review state and history | `GET /assessments` proposed; filters/detail endpoint and distinction between technical relation and human decision needed. |
| Review Queue | review tasks/candidates, target, required action, status, source locator | `POST /reviews` proposed; queue read/list API and task lifecycle not specified. |
| Knowledge Graph | bounded nodes/edges with relation type, provenance, projection/version | No graph endpoint specified; capability-gated, unavailable until contract approved. |
| Audit & History | immutable activities/review events with actor/time/target/change and export | `GET /audit` proposed; pagination/filter/export contract and actor availability needed. |
| Entity workspace | entity context plus linked claims, assessments, evidence timeline, sources and activities | Context endpoint needs explicit pagination and subresource completeness; avoid making one unbounded response. |

Shared API requirements: OpenAPI-generated TypeScript DTOs; stable IDs; discriminated locator union with modality-native fields and coordinate system/version; raw value plus typed value; nullable target-specific confidence; explicit capability status; stable reason codes; safe error code/message/trace ID/retryability; asynchronous job state where processing is long-running. UI should not make identity, unit, temporal, scope, conflict, or confidence decisions locally.

## Contract changes proposed for architecture review

1. Add a `GET /api/v1/review-queue` read surface (or equivalent task query) with stable task IDs, target type/ID, queue reason, status, timestamps and permitted actions. The current `POST /reviews` alone cannot populate the review queue.
2. Define a source preview contract that supports authorized retrieval and locator resolution (page/row/window, quote/region when available), including unavailable/verification-failed outcomes. Hash and locator fields alone do not specify how the UI safely opens source bytes.
3. Define an entity-context response as bounded/paginated subresources: identity/aliases, relationships, claims, assessments and activity cursors; include relation provenance and distinguish ontology type/relationship vocabulary from observed graph edges.
4. Specify assessment read/detail and evaluation response schemas with one technical relation (`CONTRADICTION`/`COMPATIBLE`/`UNRESOLVED` per finalized enum), gate checks and reasons separate from reviewer decision/status. Avoid “confidence” percentages unless target and calibration basis are defined.
5. Define capability registry shape and status values (`enabled`, `planned`, `unavailable` plus reason/version) for OCR, image/drawing, graph projection, sensor visualization, model suggestions, export and auth. Client visibility follows this registry.
6. Define pagination, sorting, filtering, stable ordering and empty-vs-not-yet-processed semantics for claims, sources, assessments, audits and context subresources.

These are proposals only; master architecture owns approval and domain semantics.

## Technology and delivery notes

Follow the architecture's React + TypeScript + Vite + Tailwind + selective shadcn/ui proposal. Use React Router as proposed unless URL-typed filter requirements justify TanStack Router. Add TanStack Query at API integration; use native semantic tables first, adopting TanStack Table only if interactions/volume warrant it. Use PDF.js only when the source retrieval and locator contract supports secure page/bounds highlighting; otherwise a simpler preview or download link is honest. Timeline begins as accessible SVG/HTML events, not a chart dependency. Sensor plots and interactive graph remain conditional; graph-library choice requires a bounded dataset proof-of-concept. No dependency is installed in this planning phase. Open-source dependencies add no license fee by default, but version/license review and maintenance remain required; any OCR/model/provider can add compute or per-use cost and is outside the initial UI dependency set.

## Responsive/accessibility principles

Use semantic headings and tables, visible keyboard focus, keyboard-operable menus/dialogs, labeled controls, screen-reader announcements for saved review actions, and text labels/icons for every status. Never encode pass/fail/unknown only by color. Preserve contrast in dark and light themes. At tablet widths collapse navigation and stack evidence; on mobile prioritize claim/check explanation and expose source preview in a drawer, while tables become row cards or controlled horizontal scroll. Graph canvas is not the only way to access relationships; provide an equivalent list.

## Frontend milestones (pending approval)

1. Architecture contract review: settle capability, source preview/locator, queue, context pagination and assessment/reviewer separation.
2. Visual direction review: approve screenshot synthesis, palette/theme and density; then write design tokens and screen specifications.
3. Minimal scaffold: `apps/web/src/{app,components/{ui,evidence,assessment,entities,data},features,routes,lib,styles}` plus generated `packages/contracts`; create only folders with actual work.
4. Shell and static states using clearly labeled synthetic fixtures; no fake backend semantics.
5. Integrate sources/claims and locator preview against agreed contracts.
6. Integrate comparison/assessment/review and audit workflows.
7. Add entity context/timeline; add graph and sensor visualizations only after capability contracts and evidence justify them.
8. Verify accessibility, responsive layouts, errors/empty/processing/unresolved states, and real API payloads before claiming completion.

No frontend implementation has begun. The master architecture update is acknowledged; the requested screenshots were available as conversation attachments but are not present in shared `assets/`.

## Implementation checkpoint — 8 December 2026

Project lead authorized the first frontend slice. A React/TypeScript/Vite shell and assessment-first entity workspace now exist under `apps/web`; backend files were not edited. Current data is behind `src/data/adapter.ts`. Default mode is explicitly marked synthetic; setting `VITE_DATA_MODE=api` attempts the API and displays an error instead of silently falling back. The workspace currently demonstrates claim/source cards, a reason-oriented unresolved comparison state, assessment facts, and visible unavailable source preview/graph states. This is an initial UI scaffold, not a completed API integration.

### Contract alignment issues found while the backend slice landed

The live backend context endpoint shape differs from `src/data/types.ts` and the domain proposal: context currently returns `entity`, `relationships`, and claims with nested `source`, `value_raw`, `unit_raw`, string `valid_time`, `locator_json`-decoded data, plus `review_status`. `DOMAIN_CONTRACTS.md` specifies `value`, typed quantity, `locators[]`, structured valid time, and `status`. The UI adapter needs a stable agreed response DTO or an explicit normalization mapper after architecture confirms which shape is canonical. The endpoint currently returns all claims/relationships without pagination, and source preview/blob retrieval is not implemented. These are API integration dependencies, not reasons to fabricate source content.

The assessment endpoint accepts exactly two claim IDs and returns `comparability`, `relation`, `reasons[{code,message,evidence_refs}]`, nullable confidence, and policy version; it has no `created_at` in its current response despite the domain contract. The UI should show the API-provided reasons and relation, and should not invent separate per-dimension check rows without check-level trace data. The implementation intentionally uses a narrow comparison sample and does not display confidence as a percentage.

Backend capabilities currently report CSV/PDF/time-series as `planned`, images unavailable, assessment available with confidence not calibrated, and local-demo-only auth. Do not present PDF/CSV rendering, entity resolution actions, review queue writes, audit, or relationship graph as live until respective endpoints and contracts are implemented. The present “review assessment” control is visual only and should be wired only after review endpoint semantics and permitted actions are confirmed.

`npm install` did not complete in this environment; `npm run build` therefore could not run because `tsc` is unavailable. No dependency lockfile was generated. Resolve package installation/build before accepting the frontend scaffold. A dated compatible dependency lock and license review are still needed.

## Backend integration checkpoint — CSV upload and claim review

The backend follow-up added `POST /api/v1/projects/{id}/sources/upload-csv`, `GET /api/v1/sources/{id}/content` for uploaded files, and `POST /api/v1/claims/{id}/reviews` with `confirm|reject|defer`. The frontend now wires CSV upload and confirm/reject actions for pending claims. Upload success explains that created rows are candidates. Confirm/reject updates the claim and reloads context; assessment remains governed by API results. No defer button is shown because the current UI only exposes pending candidates and defer leaves their status pending.

## Handoff 2026-12-09: user-created project and entity onboarding

**Task ID:** UI-ONBOARD-001  
**Sending owner:** Master architecture  
**Receiving owner:** UI thread  
**Status:** Backend routes implemented and API-tested; frontend forms and browser integration pending.

The API now exposes the previously planned but missing create routes:

- `POST /api/v1/projects`: JSON `{ "name": "Pump inspection", "description": "Optional" }`; returns `201` with project DTO and `data_origin: "user_created"`. `name` is trimmed, required, max 200 characters; `description` max 2,000. Invalid input returns the normal FastAPI `422` validation response.
- `POST /api/v1/entities`: JSON `{ "project_id": "…", "type_id": "industrial:Equipment", "label": "Pump P-201", "identifier": "P-201", "description": "Optional" }`; returns `201` entity DTO. Missing project returns `404 PROJECT_NOT_FOUND`; duplicate case-insensitive identifier within project returns `409 ENTITY_IDENTIFIER_EXISTS`; invalid fields return `422`.
- Both successful create operations append an activity record. The local API has no authenticated actor yet.
- CSV ingestion links `entity_id` only when the source identifier matches a registered entity identifier after Unicode `casefold()` normalization in that project. No fuzzy resolution or implicit entity creation occurs; unknown identity remains null.

**UI change requested:** add a Projects create flow and an Entities create flow (type selector sourced from `/ontology` where practical; never hardcode a broader type list than the API exposes). After creation refresh the project/entity lists and select the created records. Then exercise a real browser workflow in an isolated test database or disposable local instance: create project → create entity → upload two CSVs with the exact entity identifier → confirm both claims → evaluate pair → verify result reasons and source row locators. Do not use the seeded synthetic case as a user upload target. Keep PDF upload enabled at project scope; PDF text still creates zero claims. Update UI/backend sync after verification and distinguish browser proof from isolated API tests.

**Verification evidence:** `python -m pytest -q` on 2026-12-09 passed 7 tests, including the complete isolated API workflow. The shared running app/browser was not mutated by this handoff. See `docs/contracts/API_CONTRACT_PLAN.md`, `docs/contracts/DOMAIN_CONTRACTS.md`, and ADR-010.

Earlier passages in this handoff stating that project/entity creation routes are absent are historical and superseded by UI-ONBOARD-001. The frontend dependency is now the UI onboarding implementation and isolated browser verification.

The workspace reads projects, project sources, entity context and capabilities, then evaluates the first two claims returned by context. This is a temporary vertical-slice limitation: there is no assessment selector/pair picker yet, so the evaluated pair is not user-selected and uploaded evidence may not be part of the pair. Before broadening this flow, add an explicit comparison action/pair selection and fetch evaluations for those selected IDs.

Source content endpoint returns original bytes only for uploaded CSV; seeded fixture sources have no retrievable original. The current source UI therefore accurately reports that fixture content is unavailable and does not claim to render uploaded CSV rows yet. A follow-up may add an uploaded CSV viewer by fetching `/sources/{id}/content` as text, while PDFs/images remain unavailable. Upload contract requires headers `entity_id,predicate_id,value` and optionally `unit,timestamp`; CSV cap is 5 MiB. Uploaded rows whose `entity_id` cannot map to a project identifier are still candidates with unknown entity association.

Observed API/domain mismatches remain: context DTO uses `value_raw`, `unit_raw`, `review_status`, string `valid_time`, nested singular `source`, and singular `locator`; domain proposal uses typed `value`, status, structured time and `locators[]`. Assessment response lacks a created timestamp. Current UI normalizes these shapes in `apps/web/src/data/adapter.ts`; architecture should settle a canonical DTO and generated client before this mapping becomes permanent. Capability response correctly distinguishes CSV available, PDF/image unavailable, assessment available and confidence uncalibrated. The UI makes no confidence score, graph edge, PDF/image processing, or confirmed-claim assumption.

## API-only and PDF page reader checkpoint

The project lead required removal of all synthetic frontend fixtures and misleading static business content. The local fixture adapter and fixture data file are removed. The frontend now calls live APIs only, filters projects/sources with `data_origin=synthetic_fixture`, and requires explicit project/entity selection. No project selected, empty lists, API failure, and unpopulated relationship data have honest states. Hardcoded entity/project labels, fake review counts, notification dot, fixed analyst name, and unavailable search/settings controls were removed.

Backend sync was performed directly in the master thread. It confirmed project/source `data_origin`, source `content_available`, `page_count`, `pages_with_text`; empty project/entity lists return `200 []`; and PDF upload/page read shapes. Frontend now supports CSV upload, PDF upload, read-only PDF page listing/text, page locator and extraction status display, and original download only when `content_available=true`. PDF prose is never converted into claims. Scanned/no-text pages report the API state and OCR unavailability.

The seeded demo project and its sources are excluded from the frontend because they are marked `synthetic_fixture`; an empty workspace is expected until a non-fixture project is provided. The API currently has no project-create endpoint, so upload actions are not offered with no usable project. The current UI does not show fabricated records to fill the screen.

Latest verification: `npm run build` passes after this refactor. Live browser verification of the new empty state, project selection, CSV/PDF workflow, themes and responsive layout is still pending. Integration status and frontend architecture/component docs were updated; see `FRONTEND_ARCHITECTURE.md`, `COMPONENT_SYSTEM.md`, `UI_BACKEND_SYNC.md`, and `IMPLEMENTATION_STATUS.md`.

## Current integration verification ? 8 December 2026

The previous checkpoint's build, pair-selection and preview limitations are superseded. The frontend now has user-selected claim pairing, an explicit no-pair state, API-driven assessment results/reason codes, CSV upload, pending candidate review, and a link to retrieve original uploaded CSV bytes. Seeded fixture sources remain metadata-only and correctly show unavailable original bytes.

Verified against the live local API in browser: a timestamped CSV upload produced a pending claim; confirming it made it eligible for a user-selected pair; selecting it with a confirmed fixture claim displayed the actual API `contradicts` relation and `VALUE_CONFLICT` reason. The downloaded original bytes matched the source record SHA-256; the claim linked to that source and identified CSV row 2. A second uploaded claim with missing time was confirmed and evaluated; the UI displayed `Unresolved`, `comparability=unknown`, and `TIME_UNKNOWN`. No confidence percentage was shown. The browser reported no console errors after the current UI changes.

Verification commands: `npm.cmd run build` passed on Vite 7.3.8; `npm.cmd audit` reported zero vulnerabilities. Backend suite: `python -m pytest -q` passed (4 tests). Current capabilities remain local-demo only: CSV upload/review/comparison works; PDF/image extraction, seeded original files, graph relationships, calibrated confidence, and separate data-backed pages are unavailable. Frontend adapter normalization remains temporary until the shared canonical DTO and generated TypeScript client are decided.

`apps/web/package-lock.json` is now present and records the installed frontend dependency graph. The package manifest uses Vite 7 and the compatible React plugin; rerun the build and audit when dependency versions change. The `npm audit fix` patch update removed the reported Vite/esbuild advisories without introducing audit findings.

## Brand integration handoff — 9 December 2026

**State: reviewed proposal; not approved for product integration.** Brand assets remain in `branding/`. Do not replace `assets/icon.svg`, change the live theme, or describe the mark/palette as final until the project lead approves the visual direction.

### Recommended UI placement constraints

- Expanded sidebar mark: use `branding/logos/pramrekha-emblem-dark.svg` on the dark shell and `pramrekha-emblem-light.svg` on a light surface; reserve at least a 40–48 px rendered box for the full detailed emblem. At 32 px or below use `pramrekha-favicon-32.svg`; test at 16 px before shipping.
- Keep the sidebar wordmark as accessible text next to the emblem. Use the horizontal lockup only in roomy headers, docs, or welcome/empty-state surfaces; it has its own background panel and tagline, so do not place it as a small inline logo. Use square tiles for app/install icons and vertical lockups for cover/auth compositions. Use monochrome only where a single ink is required.
- Brand accents must not replace assessment semantics. Keep explicit reason codes, labels, and icons. Map conflict, compatible, unresolved/unknown, warning, and review-required states to separate semantic tokens; brass is a brand/precision accent, not a status color. Use Blueprint Teal/Cyan for trace/source links only after checking each theme's text and focus contrast.
- Add proposed brand colors as CSS custom properties behind the existing semantic roles (`--page-bg`, `--surface`, `--text-*`, `--action`, `--success-*`, `--warning-*`, `--danger-*`). Do not replace the status palette wholesale with slate/brass/teal. The `tokens.md` ratios are source-reported calculations; verify rendered text, boundaries, focus, hover, disabled, and selected states before adoption.
- Keep typography local-first: system fallbacks now; bundle IBM Plex files only after confirming the exact assets and SIL OFL notices. No external font CDN.
- SVGs use intrinsic `viewBox` dimensions but no explicit width/height; constrain them via CSS. Provide an accessible `alt`/label at the UI placement and avoid duplicate announced titles when adjacent brand text already names the product.

### Review notes

The emblem family is internally coherent: datum frame/ticks, open verification rail, ledger strokes, and brass gate are reused across variants. The brand board's detailed mark is not yet verified at actual favicon/compact sidebar sizes. Palette documentation marks values as proposed; preserve the current theme and semantic outcome colors until product-lead approval and component-level contrast review.

**UI owner action:** propose a token-to-existing-CSS map and test emblem/favicons at 16/24/32/48 px in both themes. Do not integrate these proposed assets into product code until approval is recorded. See [`../../branding/guidelines/ui-handoff.md`](../../branding/guidelines/ui-handoff.md), [`../../branding/palette/tokens.md`](../../branding/palette/tokens.md), and [`../../branding/brand-identity-board.html`](../../branding/brand-identity-board.html).

### UI owner response — token mapping and mark-size review plan (9 December 2026)

**Proposal only; no product code or `assets/icon.svg` changes.** Preserve existing semantic CSS variables and map approved palette values into them only after project-lead approval and contrast checks:

| Existing CSS role | Brand mapping proposal | Guardrail |
|---|---|---|
| `--page-bg`, `--sidebar-bg` | Dark graphite / deep green shell surfaces, separately tuned per theme | Keep surfaces distinct enough to show page, sidebar, and overlay boundaries |
| `--surface`, `--surface-raised`, `--surface-input` | Graphite/slate surface scale | Preserve input and raised-surface separation in both themes |
| `--border` and `--sidebar-border` | Neutral slate boundaries | Validate against adjacent surfaces; do not use brass for boundaries by default |
| `--text-primary`, `--text-secondary`, `--text-muted` and sidebar text roles | Warm/cool neutral text from proposed palette | Verify text contrast at actual sizes and weights |
| `--action`, `--action-contrast` | Blueprint Teal/Cyan for primary actions, source links, and focus accents | Check filled and outline states, hover, disabled, selected, and keyboard focus in both themes |
| `--success-*` | Retain semantic compatible/success green | Do not remap to brand brass or teal |
| `--warning-*` | Retain warning/attention amber | Keep distinct from review-required and conflict semantics |
| `--danger-*` | Retain conflict/error red | Preserve current relation meaning and contrast |
| status classes for compatible, conflict, unresolved, review-required | Keep as independent semantic tokens, including unresolved neutral and review-required treatment | Never use brass as a status color; retain text label, icon, and reason code |
| `--shadow` | Theme-appropriate neutral shadow | Avoid colored shadow as a status cue |

**16/24/32/48 px mark check plan:** make a review-only contact sheet from the proposed dark/light emblems and `pramrekha-favicon-32.svg`; render each at 16, 24, 32, and 48 CSS pixels on both dark and light theme surfaces, yielding a 2-theme × 4-size matrix per asset. Inspect actual browser rasterization at 100% and 200% zoom for legibility, clipping, strokes/ticks merging, transparent padding, and contrast. Compare the detailed emblem with the favicon at 16/24/32 px; reserve the detailed emblem for 40–48 px placements, and use the compact favicon mark at 32 px or below only if it remains recognizable. Check accessible naming with adjacent PRAMREKHA text to avoid duplicate announcements. Record screenshots and pass/fail notes; no asset swap ships without lead approval.

### Static SVG review results — 9 December 2026

Source inspection confirms both emblem SVGs declare a `0 0 128 128` viewBox and the compact favicon declares `0 0 32 32`; none declares intrinsic pixel width/height. Thus at CSS sizes 16/24/32/48 their coordinate scale factors are respectively 0.125/0.1875/0.25/0.375 for the emblems, and 0.5/0.75/1/1.5 for the favicon. This is measured from source geometry only. Stroke widths scale by the same factors (emblem principal 4.5-unit stroke becomes 0.56/0.84/1.125/1.69 CSS px; favicon principal 2.1-unit stroke becomes 1.05/1.58/2.1/3.15 CSS px). This predicts that the detailed mark may soften at 16px, but does not establish rendered legibility.

**Not verified:** rasterized/browser appearance, optical padding, clipping, antialiasing, contrast as perceived in the live app, 100%/200% zoom behavior, responsive breakpoint transition, and accessibility tree behavior. No product code or branding assets were changed and no mark was selected. Browser verification was blocked because the computer-use browser host was unavailable. Safe fallback: render a local, static HTML contact sheet or image from the SVG files at exact CSS dimensions on the existing dark/light CSS surface colors, inspect at 100% and 200%, and record that as asset-level evidence only; then complete a browser screenshot check at desktop, 680px, and narrow mobile when browser access returns. This requires no application upload or backend data.

Sidebar emblem integration — 9 December 2026

The main thread applied the user-authorized sidebar mark only. Expanded layouts use `branding/logos/pramrekha-emblem-dark.svg` at 40 px; the <=680 px responsive layout uses `branding/logos/pramrekha-favicon-32.svg` at 31 px. The adjacent PRAMREKHA name remains the accessible product label and the decorative image has empty alt text. `assets/icon.svg`, theme palette, status colors, and fonts remain unchanged. Vite production build passes. The selected dark emblem also works on the light theme's dark green sidebar; this is a sidebar surface choice, not the light-page emblem variant.

### Browser logo visual-matrix & responsive verification — 9 December 2026

- **Contact-sheet matrix (`html_preview`):** Rendered `branding/logos/pramrekha-emblem-dark.svg`, `branding/logos/pramrekha-emblem-light.svg`, and `branding/logos/pramrekha-favicon-32.svg` at `16`, `24`, `31/32`, `40`, and `48` CSS px (plus `200%` scaled checks) on `#0d111a` (dark sidebar), `#0d302b` (light-theme sidebar), and `#ffffff` (light surface). At `40` and `48` px, both emblems render crisply with no clipping; at `16` and `24` px the detailed emblem's outer datum ticks and inner rail thin visibly, whereas `pramrekha-favicon-32.svg` remains legible across `16–48` px inside its `#142538` rounded tile.
- **Live sidebar & `<=680px` breakpoint check (read-only on `http://localhost:5173/`, zero uploads/writes):**
  - `1280×800` and `682×800`: `<picture>` serves `pramrekha-emblem-dark.svg` in a `40×40` px box (`overflow: visible`).
  - `680×800` (dark) and `390×844` (light `#0d302b`): `<picture>` switches cleanly at `max-width: 680px` to `pramrekha-favicon-32.svg` in a `31×31` px box with no clipping or header overlap; `Switch to light` / `Switch to dark` toggle fits on a single line.
- **Remaining owner decision (`BRAND-001`):** Project lead approval in `branding/lead-decision-sheet.md` is still required before adopting a light-surface emblem variant, broader brand tokens, or replacing `assets/icon.svg`.
