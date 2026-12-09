# Frontend Architecture

**Current target:** API-backed local evidence workspace. Updated 8 Dec 2026.

## Runtime boundaries

- `apps/web` is a React + TypeScript + Vite SPA. The frontend calls the versioned FastAPI `/api/v1` surface through `src/data/adapter.ts`.
- API DTOs are normalized only where the backend's current wire shape differs from display needs. Domain decisions remain in backend services.
- The UI excludes projects and sources explicitly marked `synthetic_fixture`. It never replaces empty API responses with local demo records.
- Current working workflow: explicitly choose a non-fixture project and entity; upload CSV or PDF; review pending CSV claims; select two confirmed claims and request an assessment; inspect returned reasons; read extracted PDF page text and original bytes when the API marks content available.
- PDF text is read-only derived evidence. The frontend does not create claims from PDF text. OCR/image/drawing processing, graph relationships, audit, auth and search are not exposed as implemented features.

## Information architecture

The shell contains project/entity selectors, persistent theme toggle, and routes/views backed by present API list surfaces: Workspace, Projects, Sources, Entities, Claims, Assessments and Review queue. A route is useful only when its data source is implemented; empty lists show an explicit empty state. No decorative dashboards or static metric cards.

Workspace concentrates on claims, selected-pair assessment, reason trace, pending claim review, source metadata, and PDF extracted-text preview. Ontology types are shown as entity type labels. No knowledge-graph view is presented because the current relationships response is empty and there is no graph projection API.

## State and layout

Use React state for small local UI state (selected project/entity, selected assessment pair, theme, open PDF page). API data and mutations stay behind the adapter. Add TanStack Query only when cache invalidation, background refresh, or multiple shared API consumers justify it; the current narrow page can use the existing adapter.

The main work area scrolls independently while the sidebar and header remain accessible. On narrow screens, comparison stacks and tables scroll within their own region. All state labels include text; colors are supplemental. Light/dark themes share semantic tokens and persist the user's choice. Light mode uses the reference's deep-green navigation rail and a white/light-gray content canvas; dark mode uses charcoal/navy surfaces.

## Extension gates

- Add PDF source reading through the source page-list/page-read contract. Keep locator, page number, extraction status and parser version visible.
- Add OCR only after the backend exposes capability status and per-page outcomes; distinguish no text from failed processing.
- Add image/drawing experiences only with modality-specific locators and preview/retrieval contracts.
- Add graph UI only when real relation records and a bounded graph query exist. Ontology registry and instance graph are distinct.
- Add sensor charts only when the API exposes timestamped series, units, gaps and scope metadata; until then show claim-level observations only.

## Current backend dependency

**Historical note (superseded 2026-12-09):** At this document revision, the API exposed only `GET /api/v1/projects`; the UI hid its synthetic seed and correctly showed an empty workspace. The API now implements `POST /api/v1/projects` and `POST /api/v1/entities`. Add explicit onboarding controls while retaining the synthetic-fixture filter. Current payloads and identity semantics are in `docs/contracts/API_CONTRACT_PLAN.md` and ADR-010; UI work is tracked as UI-ONBOARD-001.
