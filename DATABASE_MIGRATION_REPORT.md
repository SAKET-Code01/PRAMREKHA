# Database Migration Report — 2026-12-09

## Implemented
- Alembic dependency declared and installed in this environment (`1.20.1`).
- `env.py` now honors `PRAMREKHA_DATABASE_URL` over the INI default.
- App startup now runs `alembic upgrade head` before seeding.
- Initial revision uses metadata `create_all` to adopt the current schema without dropping existing tables; downgrade drops schema and was tested only on a fresh disposable DB.

## Verification
- Fresh `.qa-temp/migration-fresh-check.db`: `python -m alembic -c alembic.ini upgrade head` succeeded; all expected tables and version `0001_initial` exist; `downgrade base` succeeded on that disposable DB.
- Existing-schema copy `.qa-temp/migration-existing-check.db` copied from `.qa-temp/qa.db`: before counts projects/entities/sources/claims/activities/reviews = 1/1/3/3/0/0; upgrade succeeded and counts remained exactly 1/1/3/3/0/0; revision stamped `0001_initial`.
- Full backend suite after startup switch: 19 passed.

## Safety note
One earlier experiment ran before env URL precedence was corrected and used the INI default, creating/altering root `pramrekha.db` by adding `alembic_version=0001_initial`. Its current counts were read-only inspected and it was preserved. Its prior schema metadata is unknown; no further migration or downgrade was run against it. This DB cannot be represented as untouched.

## Remaining
- Add `path_separator = os` to Alembic config to remove its config deprecation warning.
- Add an automated migration-preservation test.
- Do not migrate other existing DBs until individually backed up and explicitly mapped.


## Fresh automated verification ? 2026-12-09

Added `tests/test_migrations.py` using pytest `tmp_path` databases. `python -m pytest -q` now covers fresh upgrade, idempotent upgrade, downgrade on a disposable database, an existing current-schema DB with project/entity records preserved, and confirmation that `PRAMREKHA_DATABASE_URL` overrides the INI target. Full suite passed: 24 passed, one Starlette/httpx TestClient warning. No migration or downgrade was run against the root `pramrekha.db`.
