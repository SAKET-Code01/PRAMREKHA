# PDF Worker Isolation Design

Status: implementation-ready proposal; no runtime code changed. Current extraction is in `backend/modules/projects/pdf_extraction.py`; pypdf and optional RapidOCR/PDFium run in the API process from `POST /api/v1/projects/{id}/sources/upload-pdf` (`backend/modules/projects/api.py`). Upload bounds (10 MiB, 100 pages, text caps) reduce exposure but do not provide process isolation.

## Options

| Approach | Correctness / containment | Complexity and operations | Windows dev | Linux deployment |
|---|---|---|---|---|
| Per-document subprocess | Strong crash and address-space separation; parent can enforce a wall timeout and kill process. CPU/RAM hard limits require OS-specific controls. IPC/schema and temp lifecycle must be explicit. | Moderate; no broker; process startup cost per document. | Supported via `subprocess`/spawn; Job Objects or a restricted container needed for reliable hard resource caps. | Supported; `resource.setrlimit`, cgroups/container limits, seccomp/no-network profile can strengthen it. |
| Durable job queue + worker | API returns 202; retries/recovery, concurrency and independent worker deployment. Isolation still depends on worker process/container; queue alone is not a sandbox. | Higher: broker, status table, idempotency, leases, monitoring, dead-letter/retry policy. | Celery supports Windows only with caveats; simpler local DB queue can be used for development. | Mature queue/worker deployment; Celery/RQ/Arq possible depending selected broker. |
| FastAPI in-process background task | Minimal changes, but shares process and lifetime; no durable retry or hard resource limits. | Low, suitable for small noncritical work only. | Works | Works; FastAPI documentation recommends larger tools for heavy compute. |

**Recommendation:** phase 1 use a short-lived subprocess for PDF/OCR parsing, called by the existing upload service after raw bytes are size-capped and staged. This gives portable crash/time isolation without introducing a broker dependency. Use a strict JSON request/result contract, no shell, explicit executable/arguments, minimal environment, bounded stdout/stderr and parent-side validation. Phase 2, if durable asynchronous processing is required, place the same worker contract behind a persistent job queue; do not make a broker the security boundary.

## Lifecycle and resource policy

1. API validates declared size and streams at most 10 MiB into a per-job temporary directory created with restrictive permissions under configured temp storage. Compute SHA-256 while streaming. Do not trust client filename for storage paths.
2. Worker receives only job ID, read-only input path, expected digest, mode and limits. It has no DB credentials, API keys, network access, or write access to source storage. It writes result to a distinct temporary output path.
3. Parent invokes worker with `shell=False`, timeout (initial proposal 30 s PDF text-only; OCR separate 90 s), output byte cap, then validates schema, source hash, page count and aggregate text size before DB transaction.
4. On timeout, crash, malformed output or cancellation, kill child/process tree, record bounded error code, discard derived output and retain/remove staged input according to source commit state. Never partially commit page artifacts.
5. Atomic promote original bytes into immutable storage only after validation and successful DB transaction strategy; use compensation cleanup if DB commit fails. Worker never overwrites originals.
6. OCR is a separate worker mode with lower concurrency (initial 1 per host), pixel/area limits before rendering, memory ceiling and no external network. OCR score remains uncalibrated metadata; all OCR output is review-required.

Proposed initial limits to validate in tests, not standards: 1 worker process/request, 10 MiB input, <=100 pages, <=1M total extracted characters, PDF timeout 30 s, OCR timeout 90 s, worker output <=8 MiB, and OS/container memory ceiling 512 MiB. Enforce hard CPU/memory on Linux with cgroup/container limits. Windows Job Object support or deployment container required for hard ceilings; Python timeout alone only guarantees wall timeout/termination, not CPU/RAM usage.

## Recovery and compatibility

Synchronous API can retain current response semantics initially; subprocess executes inline. Durable queue is later migration: `processing_jobs(id,source_id,state,attempt,lease_until,error_code,created_at,updated_at)` with idempotency `(source_id, extractor_version, config_hash)`. Reclaim expired leases; retry transient worker exit a bounded number; invalid/encrypted/oversized documents are terminal. Worker outputs are immutable artifacts keyed by source hash + extractor/config version.

## Acceptance/test matrix

| Test | Expected |
|---|---|
| Valid multi-page born-digital PDF | Exact page count/text, extractor/version, original hash retained |
| Malformed/encrypted/empty/oversized/page bomb | Structured rejection; API remains healthy; no partial source/artifact rows |
| Child exits nonzero / invalid JSON / output cap | terminal safe error; stderr redacted/bounded; cleanup |
| Wall timeout / infinite loop fixture | child and descendants terminate; no committed partial artifacts |
| Memory/CPU stress fixture | OS limit or container kills worker; API remains responsive |
| OCR image-only page | review-required output; OCR disabled/unavailable remains explicit |
| Duplicate job/retry after API restart | idempotent artifact/result; no duplicate claims |
| Windows spawn and Linux worker | identical contract and deterministic fixtures |
| Symlink/path traversal attempt | parent rejects paths outside private job/source roots |
| DB commit failure after parse | no orphan original/artifacts or recoverable explicit state |

## Sources

- [Python `subprocess` documentation](https://docs.python.org/3/library/subprocess.html): timeout and child termination; pipe output must be drained safely.
- [Python `multiprocessing` documentation](https://docs.python.org/3/library/multiprocessing.html): available on Windows/POSIX; choose explicit spawn context for cross-platform behavior.
- [FastAPI Background Tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/): recommends larger queue/worker tools for heavy work.

Unresolved: target Linux distro/container runtime, OCR concurrency, deployment memory budget, sync vs 202 product contract, retention of failed raw uploads. These are deployment decisions; proposed values above are testable defaults only.
