# PRAMREKHA Integration Log

## 2026-12-09 — Recovery registration

- Preserved checkout `main` / `c98d115` and all existing uncommitted/untracked files.
- Reconciled six completed scratch threads: no deliverable from Source Ingestion, Evidence & Provenance, or QA/Showcase; alias registry/model/migration/tests were reported by Claims & Entities but tests were not run; a standalone claim selector/test were reported by Frontend but not wired/run; Comparability delivered no changes and tests were not run.
- Scratch outputs are not assumed present in this checkout and have not been copied.
- API process PID 45320 command line: Uvicorn on `127.0.0.1:8013`; environment block unavailable through safe OS inspection. Do not call API until data paths are confirmed.
- API was not queried; root database was not accessed.
- Existing docs report no live Gemini request. Mock tests are not live integration evidence.
- The temporary ownership registry was moved to `docs/archive/coordination/docs/FILE_OWNERSHIP.md` during documentation cleanup.

## Integration acceptance

For each incoming change: inspect source/diff, compare with current checkout, verify ownership, run focused tests on disposable state, then integrate; update this log with actual outcome. No blind scratch copy.

## 2026-12-09 — Final release recheck

- Confirmed PID 71424 is the Python process listening on `127.0.0.1:8000`; `/health`, `/api/v1/capabilities`, and `/api/v1/openapi.json` respond. Windows denied WMI command-line inspection, so its launch command could not be independently read. API output and the configured QA location identify it as the PRAMREKHA service; no process was stopped during this inspection.
- Confirmed `.qa-temp/gemini-release-fcf1af52f37947b7b12a12cdd1721510/qa.db`, `sources/`, and the existing synthetic PDF/PNG artifacts. The protected root database was not opened.
- Official Google docs now list `gemini-3.5-flash-lite` as the replacement for retired `gemini-2.5-flash`; the replacement has free standard input/output pricing. Updated backend default and README/example accordingly. Sources: [deprecations](https://ai.google.dev/gemini-api/docs/deprecations), [models](https://ai.google.dev/gemini-api/docs/models), [pricing](https://ai.google.dev/gemini-api/docs/pricing).
- Corrected `/api/v1/capabilities`: image modality was incorrectly `unavailable`, and AI provider/model/configuration metadata was omitted. The response now reports supported PNG/JPEG/WebP processing and non-secret provider/model/status, external-consent requirement, and pending-review behavior. It does not return a key.
- Current Python process launch environment cannot be read safely/with available permissions. Previous controlled checks established its environment lacked `GEMINI_API_KEY`; current shell also lacks the variable. Prior credentials were rejected with HTTP 400 `INVALID_ARGUMENT`; they were not retried. No Gemini request was made in this recheck.
- Authentication/project authorization remain unimplemented by explicit owner direction documented in `SECURITY_IMPLEMENTATION_REPORT.md`. Do not select a token/role/migration model without Architecture/owner approval. Loopback only.
- App.tsx project-selection persistence change remains present at the create-project action; browser evidence from prior fresh run showed new selection survives reload. No isolated unit test currently targets that line.
- Final regression/browser results for this recheck will be appended after execution; do not infer pass from prior checkpoint totals.

## 2026-12-09 - Final verification results

- Restarted the API only after confirming the prior QA process role; current listener is PID 67120 on `127.0.0.1:8000`. `netstat` verifies loopback binding. WMI/Get-NetTCPConnection process inspection returns Access denied, so executable/command line could not be re-read in this environment. `/health` returned `{"status":"ok","service":"pramrekha-api"}`.
- The current capabilities response reports PDF with local OCR available, image PNG/JPEG/WebP available with external consent, Gemini model `gemini-3.5-flash-lite`, provider status `requires_configuration`, explicit consent required, and generated claims pending. No key value is exposed. No Gemini request was made.
- Browser used only the disposable database/source directory `.qa-temp/gemini-release-fcf1af52f37947b7b12a12cdd1721510`. It created project `Final recheck 2026-12-09` (`cc088783-0819-4fbe-b589-0d9dc53d194d`) and entity `QA pump` (`806f21f1-46f0-4c39-bfd6-3963d68a926d`), uploaded a three-row synthetic CSV, reviewed two claims, retained one missing-time claim in pending state, and received deterministic `Contradicts` / `VALUE_CONFLICT` / Comparability `Pass` for 68 vs 92 degC at the same timestamp.
- PDF upload returned HTTP 201. Source `5089091a-2816-461f-b92c-b4f546960ce0`, filename `representative-engineering-evidence.pdf`, SHA-256 `63d6f03413ef4d5eb2ac5da9f72c3e5e049cd6cbe6c7e1541da674d51f11b410`; page 1 extraction was complete using pypdf. Stored bytes hash matched.
- PNG upload retained `representative-engineering-evidence.png` with SHA-256 `124732059c136414d8a17913001aea8a5585d750096abc0c7a17086dc02cefef`; stored bytes hash matched. The browser showed external-processing confirmation for that exact file/hash; rejection sent no AI request.
- After refresh, selected project ID and dark theme remained in localStorage and the UI. At viewport 390x844 CSS pixels, document width measured 375 pixels with no horizontal overflow. Screenshot: `C:\Users\ASUS\.t3\userdata\browser-artifacts\browser-screenshot-localhost-mxgdcs8k-312c8ff3.png`.
- Fresh test rerun: backend `58 passed` with one Starlette/httpx TestClient deprecation warning; frontend `9 passed`; `npm.cmd run build` passed. No deterministic comparison code changed. Root `pramrekha.db` was not opened or modified.
- Remaining: live Gemini request and AI-generated claim review are blocked because no accepted key is present in the backend runtime. Authentication/project authorization remain unimplemented by owner/architecture gate; do not expose beyond loopback.- Additional fresh browser check: selecting the claim's `Open original CSV source` action displayed original parsed row 2 with verified A2-E2 locators; clicking the PDF `Download original` control returned a 692-byte file. The stored PDF source still hashes to the UI SHA-256.
## Runtime reconciliation - 2026-12-09

A background process check recorded PID 71424 from the repository with provider `gemini`, retired model `gemini-2.5-flash`, the disposable QA DB/source paths, and no API key in the new process. A later direct listener check shows PID 67120 is now the sole listener on `127.0.0.1:8000`; health is `ok` and capabilities reports `gemini-3.5-flash-lite` with `requires_configuration`. PID 71424 is not the current listener. No key value was inspected or printed, and no Gemini request was made.
## Documentation cleanup - 2026-12-09

- Moved 20 obsolete coordination, handoff, task-board, orchestration, and duplicate QA/status documents into `docs/archive/coordination/`. Their contents are preserved and marked historical; no application source or database was moved.
- Replaced the document index and shortened the current implementation/product status pages. The single current browser report remains at the repository root.
- Two completed T3 threads were archived. T3 denied archiving the remaining threads with `runtime_mode_escalation_denied` because their runtime mode exceeds this thread's access. Histories were not deleted and no access-control workaround was attempted.