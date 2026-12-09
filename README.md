# PRAMREKHA

PRAMREKHA is a local-first engineering evidence prototype for project-scoped source ingestion, human claim review, provenance and deterministic comparison. Current verified workflows include CSV review/comparison, bounded PDF page text, image source retention, structured TXT/XLSX/JSON/DOCX paths, and an optional Gemini AI extraction path that is implemented but not live-verified. It is not production-ready.

## Architecture

- [Document index](docs/DOCUMENT_INDEX.md) — navigation for project docs, current references, reports, and archived/overlapping status snapshots.

- [Unified architecture and decision log](PRAMREKHA_MVP_ARCHITECTURE.md) — single source of truth for product boundary, stack proposal, domain/API contracts, repository plan, costs, stages, risks and ADRs.
- [Master Engineering Blueprint](MASTER_ENGINEERING_BLUEPRINT.md) — target modules, comparison/provenance rules, data/API contracts, test matrix, milestones and judge-demo acceptance.
- [PDF extraction research](docs/research/PDF_EXTRACTION_RESEARCH.md) — parser alternatives, licensing/operational trade-offs, current decision and OCR/layout roadmap.
- [Module responsibilities](docs/architecture/MODULE_RESPONSIBILITIES.md) — ownership and dependency direction.
- [UI thread handoff](docs/ui/UI_THREAD_HANDOFF.md) — screen and frontend research scope; implementation waits for reference imagery and approval.
- [Domain contracts and ontology](docs/contracts/DOMAIN_CONTRACTS.md) — proposed source/entity/claim/assessment/provenance schema and ontology boundary.
- [API contract plan](docs/contracts/API_CONTRACT_PLAN.md) — versioned endpoint and wire contract proposal.
- [Integration status](docs/architecture/INTEGRATION_STATUS.md) — module state, dependencies and pending decisions across architecture/UI/backend.
- [ADR-010](docs/architecture/decisions/ADR-010-project-entity-onboarding.md) — project/entity onboarding, exact identity-linking boundary, trade-offs and verification.
- [Security review](docs/architecture/SECURITY_REVIEW.md) — current prototype risks, severity and deployment gates.
- [Brand workspace](branding/README.md) — research and draft identity assets; all concepts await project lead approval.

The project uses a React + TypeScript/Vite frontend and Python/FastAPI modular monolith, with relational persistence and deterministic comparison independent of model providers. The supplied abstract and full research master are external source documents and are intentionally not copied into this repository.

## Current setup

### Backend API (initial vertical slice)

Requires Python 3.10+ (verified locally on Python 3.10.11) and Node.js/npm for the web app.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn apps.api.main:app --host 127.0.0.1 --reload
```

The API is available at `http://127.0.0.1:8000`; keep it loopback-only. Authentication and project-level authorization are not implemented, so do not expose the API to a LAN or public network. Startup applies Alembic migrations and seeds a synthetic commissioning fixture into the configured database. CSV/TXT/JSON uploads are capped at 5 MiB; PDF/XLSX/DOCX at 10 MiB. Multipart body, timeout, concurrency, ZIP expansion and extracted-text bounds are enforced. PDF supports born-digital page text and optional local OCR; OCR output is review-required and does not automatically create claims. `PRAMREKHA_DATABASE_URL` and `PRAMREKHA_SOURCE_DIR` select disposable or local storage paths. PostgreSQL deployment validation remains open.


### Web workspace

```powershell
cd apps/web
npm install
npm run dev
```

The frontend is API-only and filters records explicitly marked `synthetic_fixture`; it does not fall back to local demo records. Project creation and typed entity registration call the API; exact normalized entity identifier linking is supported before and after CSV upload. CSV, TXT, XLSX, JSON and DOCX ingestion produce reviewable, source-located claims through their supported workflows. PDF upload retains original bytes and exposes extracted page text, but PDF text alone does not create claims. Images are retained with SHA-256 and can be explicitly selected for external AI analysis. A fresh 2026-12-09 browser run verified project/entity creation, CSV review and assessment, PDF extraction, PNG retention, consent rejection, refresh persistence, theme persistence and a 390px-wide responsive layout. Live Gemini extraction remains blocked by unavailable accepted credentials.

## Planned repository areas

`apps/web` frontend, `apps/api` HTTP composition, `packages/domain` pure domain types, `packages/contracts` generated API types, `backend/modules` business capabilities, `backend/infrastructure` persistence/storage/providers, `tests` and `eval` validation, `docs` decisions/contracts, and `infra` only when a deployment target is selected. The planned tree and creation order are documented in the architecture proposal.

Upload safety limits: per-file caps are 5 MiB for CSV/TXT/JSON and 10 MiB for PDF/XLSX/DOCX. The API limits multipart request bodies to the largest file cap plus 64 KiB, permits up to three concurrent uploads, and rejects stalled uploads after 30 seconds or requests exceeding five minutes. DOCX/XLSX ZIP expansion is bounded; PDF extraction is limited by page and extracted-text counts. These local application limits do not replace reverse-proxy limits or parser process isolation for untrusted files. Optional OCR runs locally and can be installed from `requirements-ocr.txt`.

### AI-assisted evidence extraction (optional)

The first provider integration uses the official `google-genai` SDK and remains backend-only. Install the SDK from `requirements.txt`, set `GEMINI_API_KEY` in the API process environment, and optionally set `GEMINI_MODEL` (default `gemini-3.5-flash-lite`) and `GEMINI_TIMEOUT_SECONDS` (clamped to 1–120 seconds). Google retired `gemini-2.5-flash` on 2026-12-01; use a current model identifier. No key is needed to run existing deterministic workflows. Upload PDF or PNG/JPEG/WebP image evidence, then choose **AI analyze (external)**; the UI asks for explicit consent before sending the retained original bytes to Gemini. AI observations create `ai_generated` claims with `pending` review and retain source ID/hash/name, model/provider, timestamp, page when returned, supporting excerpt, confidence and uncertainty. Existing comparison rules remain unchanged. No Gemini live request was run in automated tests. Local-model fallback is not implemented.

The image workflow stores original bytes and allows the browser to download them as a preview aid. AI drawing interpretation is exploratory; precise regions, dimensions, CAD parsing and symbol recognition are not claimed. API keys and source contents are not logged by the gateway.

Example successful AI extraction response:

```json
{
  "source_id": "<source UUID>",
  "source_sha256": "<original SHA-256>",
  "filename": "inspection.pdf",
  "processing_status": "succeeded",
  "provider": "gemini",
  "model": "gemini-3.5-flash-lite",
  "processed_at": "<UTC timestamp>",
  "candidate_claim_ids": ["<claim UUID>"],
  "candidate_count": 1,
  "review_status": "pending",
  "external_processing": true
}
```

Each candidate's ClaimRecord locator stores the structured observation context and source provenance; the claim remains in Review Queue until a human confirms, rejects, or defers it.
