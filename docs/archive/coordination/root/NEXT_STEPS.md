# PRAMREKHA Next Steps

Updated 2026-12-09. Direct unauthenticated local development access is the owner-approved behavior.

## Completed in this execution

1. Removed API auth middleware and restored local Swagger/ReDoc/OpenAPI access.
2. Removed frontend owner-token gate, token state, token injection, and lock-workspace UI.
3. Removed owner-token CLI/auth modules and auth-only tests/fixtures.
4. Preserved review/activity history columns and restored the existing `local-demo-user` actor default.
5. Verified full backend suite (24 passed, one TestClient deprecation warning) and web production build (passed).
6. Independently exercised dashboard, project/entity creation, CSV upload and claim generation, review persistence, contradiction comparison, PDF upload/page reading, source download, and reload persistence against a fresh isolated DB/source directory.

## Remaining work

1. Keep local development servers bound to `127.0.0.1`; unauthenticated API use is intentionally not safe for LAN/public exposure.
2. Continue independent QA on any changed workflow; current verified browser run used separate ports 5183/8013 and disposable data.
3. Resolve owner decision D-15 for PDF locator strategy before adding PDF-derived claim authoring.
4. Obtain and inspect the authoritative TECHgium abstract/problem statement to complete traceability; do not infer missing requirements.
5. Evaluate upload resource limits, parser isolation, slow/concurrent uploads, and proxy controls within a disposable environment.
6. Investigate the Starlette/httpx TestClient deprecation warning without blind dependency upgrades.
7. Maintain branding as pending owner approval.
