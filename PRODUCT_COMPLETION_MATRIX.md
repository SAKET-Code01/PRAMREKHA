# PRAMREKHA Product Completion Matrix

Current checkpoint: 2026-12-09. Historical milestones are retained in [development execution history](docs/DEVELOPMENT_EXECUTION_HISTORY.md); current browser evidence is in [BROWSER_QA_REPORT.md](BROWSER_QA_REPORT.md).

| Capability | Status | Evidence / limitation |
|---|---|---|
| Loopback runtime and disposable QA storage | VERIFIED | PID 67120 listens on `127.0.0.1:8000`; health is `ok`; QA database/source paths are under `.qa-temp`. Protected root database was not opened during this QA run. |
| Project/entity onboarding | VERIFIED | Fresh browser creation and project selection persistence passed. |
| CSV extraction and claim review | VERIFIED | Fresh browser uploaded three synthetic rows, confirmed two claims, and kept the missing-time claim pending. |
| Deterministic assessment | VERIFIED | Same-time synthetic claims produced `Contradicts` / `VALUE_CONFLICT`; missing-time comparisons remain unresolved. Assessment logic does not use AI. |
| TXT/XLSX/JSON/DOCX workflows | VERIFIED (API E2E) | Automated coverage, cross-format scenario suite, and disposable-DB live API E2E checks passed for TXT, XLSX, JSON, DOCX, CSV, and PDF. |
| PDF upload, page text and retrieval | VERIFIED | Fresh upload, page 1 extraction, source navigation and original download passed; stored SHA-256 matched the UI. |
| Scanned PDF OCR | PARTIALLY_IMPLEMENTED | Optional local OCR is available; output requires human review. The final browser pass covered a born-digital PDF, not OCR. |
| Image upload and provenance | VERIFIED | PNG original was retained and its stored SHA-256 matched the UI. |
| Gemini adapter and structured output | IMPLEMENTED_NOT_VERIFIED | Provider interface and mocked schema/error tests exist. No live Gemini extraction has succeeded. |
| AI-generated pending review | BLOCKED | No accepted key was available to the running backend; no live AI claims were created. |
| External processing consent | VERIFIED | Browser showed the file/hash confirmation; rejecting it sent no AI request. |
| Theme, refresh persistence and narrow layout | VERIFIED | Dark theme and selected project persisted after reload; 390x844 viewport had no horizontal overflow. |
| Local model fallback | NOT_IMPLEMENTED | No local model provider is operational. |
| Authentication/project authorization | NOT_IMPLEMENTED | No user identity or project-level route authorization; keep loopback-only. |
| Local demonstration readiness | VERIFIED | Suitable for a trusted demonstration using synthetic/local data on loopback. |
| Controlled pilot/public deployment | BLOCKED | Authentication and project authorization are required first. |
| Regression and build | VERIFIED | Backend 82 passed (1 Starlette/httpx warning), scenario suite 22 passed, frontend 9 passed, production build passed. Migration tests use disposable databases. |

Status values: VERIFIED, IMPLEMENTED_NOT_VERIFIED, PARTIALLY_IMPLEMENTED, BLOCKED, NOT_IMPLEMENTED, FAILED.