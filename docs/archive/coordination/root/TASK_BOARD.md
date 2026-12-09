

## Migration follow-up

| LINK-001 | Support exact identifier linking when entity is created after CSV upload | Master/Backend | P1 | None | VERIFIED | `backend/modules/projects/api.py`, `backend/modules/entities/api.py`, `tests/test_api_workflow.py` | After-upload test asserts unrelated mention and same identifier in another project remain unlinked. Focused test 1 passed; full suite 19 passed, one existing warning. Browser acceptance pending service recovery. |
| QA-001 | Independent isolated UI/API/DB browser acceptance | QA | P1 | Running isolated services with verified disposable mapping | IN PROGRESS (independent sign-off pending) | QA thread; `.qa-temp` historical target | Coordinator browser acceptance on :5182 → :8012 passed project/entity, CSV review/refresh, PDF provenance/refresh, and isolated DB/source persistence. QA's independent attempt is BLOCKED by `ERR_CONNECTION_REFUSED` / conflicting `.qa-temp` DB state and made no writes. Exact-ID entity link has since passed in master-owned tests/browser on :8013, but separate QA retest remains pending. |
| DOC-001 | Restore capability dashboard and acceptance matrix | Master | P1 | Current source/test evidence | VERIFIED | `MASTER_PROGRESS_DASHBOARD.md`, `PRODUCT_COMPLETION_MATRIX.md` | Created from fresh 19-test run and current tool errors; prior browser evidence labeled separately. |

| MIG-001 | Bind five-minute watchdog to new Master | Master | P0 | New Master thread created | IN PROGRESS | Create equivalent enabled schedule (`everyMs=300000`, fresh session) bound to new Master; verify boundThreadId and enabled state | Old task is disabled and still bound to archived thread; replacement verification pending. Do not claim continuous monitoring. |
| MIG-002 | Reconcile handoff and specialist registry | Master | P1 | Thread migration | IMPLEMENTED | Preserve active assignments and mark old Master archived/new Master primary | New thread created; source renamed; specialist handoffs sent; persistent files updated. |


## Owner-directed direct local access ? 2026-12-09

| Task | Description | Owner | Priority | Dependencies | Status | Files | Evidence / limitation |
|---|---|---|---|---|---|---|---|
| LOCAL-ACCESS-001 | Remove owner-token requirement and restore direct loopback development access | Master | P0 for local usability | Owner explicitly directed no-auth local mode | VERIFIED for current source and isolated browser stack | `apps/api/main.py`, `apps/web/src/App.tsx`, `apps/web/src/data/adapter.ts`, `backend/infrastructure/persistence/models.py`, `backend/modules/projects/api.py`, `backend/core/auth.py` (removed), `backend/core/owner_token.py` (removed), `tests/test_local_access.py` | 24 backend tests pass; frontend build passes; browser `localhost:5173` -> isolated API :8013 completed CSV/review/assessment/PDF/download/refresh. Existing API :8000 was not restarted because its DB target is root-default/uncertain. Local-only; no LAN/public access. |
| QA-001 | Separate QA-thread sign-off | QA | P1 | QA thread response | IN PROGRESS | QA thread and `QA_REPORT.md` | Master-run isolated browser evidence is recorded; separate QA-thread sign-off remains outstanding. |
