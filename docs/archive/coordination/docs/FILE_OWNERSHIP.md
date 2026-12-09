# PRAMREKHA File Ownership

Coordinator controls ownership transfers and integration. No concurrent edits to shared files.

| Files | Exclusive owner | Others may |
|---|---|---|
| `backend/modules/projects/api.py` | Master | Read; propose patch outside shared checkout |
| `backend/infrastructure/persistence/models.py` | Master | Read; request schema changes |
| `backend/infrastructure/persistence/migrations/versions/**` | Master | Propose migration design only |
| `backend/modules/assessment/service.py` | Comparability thread | Read; avoid edits |
| `apps/web/src/App.tsx` | Master | Read; add isolated components only |
| `backend/ai_gateway/**` | Gemini thread | Read; avoid edits |
| `backend/modules/entities/alias_registry.py` | Master pending scratch review | No edits |
| `docs/THREAD_COORDINATION.md`, `WORKSTREAM_STATUS.md`, `FILE_OWNERSHIP.md`, `INTEGRATION_LOG.md`, `FINAL_COMPLETION_MATRIX.md` | Master | Read only |
| `docs/showcase-scenarios.md`, `sample-data/demo/**` | QA thread | No core app edits |
| Audit module/component/tests (new isolated paths) | Audit thread | Do not modify shared models/migrations/App; submit required schema/interface proposal |
| Version comparison module/tests/docs (new isolated paths) | Versioning thread | Do not modify shared models/migrations/API; submit required integration contract |

Changes already present in the checkout are user work until reviewed; ownership does not authorize overwriting them.
