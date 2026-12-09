# PRAMREKHA Next Actions

Updated 2026-12-09. The active owner decision is direct access for local development; authentication is not wanted at this stage.

## Verified in the current execution

- Removed owner-token API/frontend requirements and auth CLI/files.
- Restored the app dashboard at `http://localhost:5173` and attached it to isolated API `127.0.0.1:8013`.
- Browser workflow passed for project/entity, CSV claim generation/linking, saved claim review, contradiction assessment, PDF page provenance, source download, and reload persistence.
- Full backend suite: 24 passed, one existing Starlette/httpx TestClient deprecation warning. Frontend build passed.
- Root `pramrekha.db` was not written; post-run read-only counts/size/mtime match audit baseline.

## Remaining actions

1. **QA / P1:** reconcile the separate QA-thread browser target and complete independent sign-off if it can be safely mapped to disposable storage; do not duplicate the already passed master browser path without a code change or discrepancy.
2. **Runtime / P1:** :5173 UI is configured to use isolated :8013. Do not restart existing :8000 until its DB/source mapping is known; its process may retain old auth code and its startup may migrate/seed its default DB.
3. **Reliability / P1:** evaluate concurrent/slow uploads, parser resource limits, and proxy controls in isolated data.
4. **Requirements / P1:** inspect the actual original TECHgium abstract/problem statement when the owner provides an accessible source.
5. **D-15 / P2 owner dependency:** project lead to choose quote/offset, geometry, or both before PDF claim authoring. No decision has been made by Architecture.
6. **Brand / P2:** wait for owner decisions in `branding/lead-decision-sheet.md`.
7. **Test maintenance / P3:** investigate the Starlette/httpx TestClient warning without blind dependency upgrades.

## Safety boundary

The API intentionally has no authentication. Keep backend and frontend loopback-only; no LAN or public exposure. Never run test writes or migrations against root `pramrekha.db`.
