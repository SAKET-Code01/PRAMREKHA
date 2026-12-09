# PRAMREKHA Thread Coordination

Coordinator: Master thread. Repository: `main` at `c98d115` (initial recovery snapshot). Existing modifications and untracked files are protected.

## Operating rules

- One owner per shared file group; ownership transfers only through the coordinator.
- Implementers must inspect the current repository, state exact files changed, run relevant isolated tests, document limitations and provide integration instructions.
- No API calls until runtime DB and source paths are verified. Never read or write the protected root database.
- Gemini live calls require an already available key and must not enable billing. Never send credentials in thread messages.
- Keep services loopback-only. Browser verification is distinct from API or mocked tests.
- Integrate sequentially: inspect diff, copy/review one deliverable, run focused tests, then update status.

## Exclusive owners

| File group | Owner | Scope |
|---|---|---|
| `backend/modules/projects/api.py` | Master coordinator | Sole owner of project/source API; others submit patch proposal only |
| `backend/infrastructure/persistence/models.py` | Master coordinator | Sole owner of persistence models |
| Alembic migration directory | Master coordinator | Sole migration owner; disposable DB validation only |
| `backend/modules/assessment/service.py` | Comparability thread | Sole owner during its bounded task |
| `apps/web/src/App.tsx` | Master coordinator | Sole owner; UI threads may add isolated components only |
| `backend/ai_gateway/**` | Gemini thread | Sole owner during bounded verification/fix task |
| `backend/modules/entities/alias_registry.py`, `tests/test_alias_registry.py` | Master coordinator | Prior scratch result not integrated; inspect then decide |
| `docs/**` coordination files listed below | Master coordinator | Sole owner while initializing coordination |

## Dependencies

Runtime mapping gates all API/browser work. Gemini verification depends on a configured key in the backend process and explicit external-processing consent; no key means report blocked and document secure local setup. PDF traceability can proceed from code/tests in an isolated environment without using the active API. Browser QA depends on the supported browser host and verified disposable service mapping. Audit/versioning depend on model/migration ownership and must not overlap migrations without coordinator handoff.

## Required thread report

Return exact changed files, implementation summary, commands and actual results, limitations, and integration instructions. Do not call mocked tests live integration.
