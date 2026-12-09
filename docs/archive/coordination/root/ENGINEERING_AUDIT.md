# Engineering Audit — 2026-12-09

## Repository
- Branch `main`, HEAD `c98d115` (`Initial commit`). Working tree has modified README and numerous untracked project files; none were reset or cleaned.
- Backend: FastAPI/SQLAlchemy modules under `backend/modules`; app composition `apps/api/main.py`.
- Frontend: React/TypeScript/Vite under `apps/web`; API base from `VITE_API_BASE_URL`, default `http://127.0.0.1:8000`.
- DB URL is `PRAMREKHA_DATABASE_URL`, default relative `sqlite:///./pramrekha.db`; uploads use `PRAMREKHA_SOURCE_DIR`, default `data/source-files`.

## Databases, inspected read-only
| Path | Tables/record counts | Notes |
|---|---|---|
| `pramrekha.db` | 3 projects, 3 entities, 6 sources, 6 claims, 9 activities, 0 reviews; Alembic revision `0001_initial` | Existing root file, 118,784 bytes at audit. Prior state unknown; first migration experiment hit this default URL and added Alembic version metadata. Preserved; not deleted or reset. |
| `.qa-temp/pramrekha.db` | 2 projects, 2 entities, 6 sources, 5 claims, 7 activities, 2 reviews | Read-only inspected. |
| `.qa-temp/qa.db` | 1 project, 1 entity, 3 sources, 3 claims, 0 activities/reviews | Read-only inspected. |
| `.qa-temp/migration-validation.db` | 2 projects, 2 entities, 6 sources, 5 claims, 7 activities, 2 reviews | Earlier migration experiment copy; preserved. |
| `tests/.ui-onboard-001.db` | 2 projects, 2 entities, 4 sources, 5 claims, 5 activities, 2 reviews | Read-only inspected. |

Multiple uvicorn and Vite processes were observed. Process command lines identify loopback Uvicorn and Vite, but per-process environment variables were not retrieved, so active DB/source binding is **not established**. Do not write QA data or restart services until the mapping is verified.

## Verified
- `python -m pytest -q`: 19 passed; warnings: Starlette/httpx TestClient deprecation and two Alembic `path_separator` deprecations.
- `npm.cmd run build` from `apps/web`: success, 2,228 modules transformed.
- Migration fresh database upgrade created expected tables and `alembic_version=0001_initial`; downgrade on that disposable DB succeeded.
- Existing disposable `.qa-temp/qa.db` copy upgrade preserved project/entity/source/claim/activity/review counts (1/1/3/3/0/0) and stamped `0001_initial`.
- No browser end-to-end run performed in this audit.


## Owner-directed access change and verification ? 2026-12-09

The owner declined bearer-token authentication for this development stage and requested direct local access. Re-audit found the API currently loaded in the original :8000 process still had auth middleware in memory, while the frontend source had partial/broken token remnants. The current checkout was corrected: API middleware and owner-token files removed; frontend login/state/header injection removed; direct API and interactive docs restored; existing actor/audit fields retained with `local-demo-user`.

Fresh verification: `python -m pytest -q` = 24 passed, one Starlette/httpx deprecation warning; `npm.cmd run build` in `apps/web` passed (2,228 modules). Separate browser run at `localhost:5173` -> `127.0.0.1:8013` used a new `.qa-temp` database/source directory and passed project/entity creation, CSV upload/linking, review persistence, contradiction assessment, PDF page extraction/viewing, source download, and reload persistence. Root DB was only inspected read-only after the run and matched the previously recorded counts, size and mtime.

The prior API process on :8000 was not restarted: its launch command sets the repository as cwd and does not supply a disposable `PRAMREKHA_DATABASE_URL`; startup runs Alembic/seed. It may retain stale code until restarted with a verified disposable DB mapping. No root DB write was made in this run.
