# Local Access and Security Status

Updated 2026-12-09 after the project owner directed removal of owner-token authentication.

## Current behavior

- No authentication middleware or bearer-token requirement is present. `/api/v1/*`, `/docs`, `/redoc`, and the OpenAPI document are directly available to a local development client.
- The frontend opens the dashboard directly. It keeps no credential state, adds no Authorization header, and has no login/lock screen. API calls, CSV/PDF uploads, source downloads, reviews, and comparisons work without credentials.
- Owner-token management files and auth-only test fixtures were removed. Activity and review actor fields remain in the database model and use the existing `local-demo-user` default.
- This is intentionally suitable only for trusted local development. Bind Uvicorn and Vite to loopback (`127.0.0.1`); do not expose this unauthenticated app to LAN/public networks.

## Verified

- `python -m pytest -q`: 24 passed; one existing Starlette/httpx TestClient deprecation warning. This includes local API access without Authorization, migrations, CSV/PDF workflows, reviews, assessment, and upload limits.
- `npm.cmd run build` from `apps/web`: passed; 2,228 modules transformed.
- Integrated Browser on an isolated stack (`127.0.0.1:5183` -> `127.0.0.1:8013`) opened the dashboard without a token, created a project/entity, uploaded CSV, confirmed two claims, evaluated a contradiction, uploaded a born-digital PDF, read its page text, downloaded the CSV source, and observed persisted records after a page reload.
- The isolated DB was `.qa-temp/direct-access-qa-2026-12-09/qa.db` with its own `sources` directory. The root `pramrekha.db` was inspected read-only; its record counts, file size (118,784 bytes), and recorded modification time were preserved.
- No owner token was provisioned. No existing API or Vite process was restarted.

## Deliberate limitation

Without authentication or authorization, any process that can reach the local API can read or modify its data. Keep the services on loopback and use only trusted local data. Public/LAN deployment is not supported.
