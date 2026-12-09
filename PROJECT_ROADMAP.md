# PRAMREKHA Project Roadmap

## Current prototype baseline
- **P0 implemented/tested:** project/entity management, CSV ingestion with field-level cell provenance, born-digital PDF page extraction and excerpt-authored claims, pending/confirmed review actions, source hashing, deterministic temperature comparison, explicit unresolved handling.
- **P0 verification outstanding:** complete PDF source-integrity browser QA and consolidated showcase workflow.
- **P1 in progress:** JSON ingestion, source metadata integrity, entity aliases, clearer comparability reasons, reusable frontend comparison controls, synthetic showcase data.
- **P2 future scope:** XLSX, OCR/images/drawings, audio/video, knowledge graph, timeline, advanced search, background queues and deployment hardening.

## Integration order
1. Review and test isolated workstream deliverables.
2. Integrate source adapters with the source registry and stable `/api/v1` contracts.
3. Integrate provenance locators with claims and viewers.
4. Integrate alias resolution and deterministic comparability.
5. Integrate frontend components against real API responses.
6. Run full backend/frontend tests, isolated browser E2E and document only observed outcomes.

No roadmap item is marked complete solely because code exists. Public/shared deployment remains out of scope while local access has no authentication.
