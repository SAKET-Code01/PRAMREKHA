# PRAMREKHA Workstream Status

Snapshot: 2026-12-09. Repository `main`, `c98d115`, with extensive pre-existing uncommitted/untracked work preserved.

| Workstream | Priority | Status | Owner | Acceptance evidence |
|---|---:|---|---|---|
| Runtime DB/source mapping | P0 | BLOCKED | Master | Inspect process environment/config without secrets; no API call before verified |
| Gemini live integration | P0 | IN_PROGRESS | Gemini thread | Real controlled request only if key already available; separately report mocked tests |
| PDF evidence traceability | P0 | IN_PROGRESS | PDF thread | Source hash, page/excerpt locator, safe fallback and isolated tests; browser when available |
| Engineering comparability | P0 | IN_PROGRESS | Comparability thread | Unit/time/context cases with deterministic reason outputs and tests |
| Security/upload safety | P0 | IN_PROGRESS | Security thread | Route/config/upload review and isolated regression tests |
| Browser E2E | P0 | BLOCKED pending runtime/browser | QA thread | Real UI workflow with screenshots/logs; no API-only substitution |
| Audit trail/history | P1 | NOT_STARTED | Audit thread | Append-only review history and tests/UI scope report |
| Document version comparison | P1 | NOT_STARTED | Versioning thread | Immutable versions/hash diff and tests |
| Integration/docs release readiness | P1 | NOT_STARTED | Coordinator | Sequential reviewed integration and complete regression/build |

## Runtime evidence

PID 45320 runs `python -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8013`. The command line omits environment variables. OS process inspection did not expose its environment block (`PROCESS_ENV_UNAVAILABLE`). Code defaults are `sqlite:///./pramrekha.db` and `data/source-files`, but defaults do not prove this process uses them. Therefore no request has been sent to this API and no process was restarted.
