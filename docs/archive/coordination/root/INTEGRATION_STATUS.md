# PRAMREKHA Integration Status

Integration lead: active Master. API prefix `/api/v1`; FastAPI + SQLAlchemy + SQLite; frontend React/TypeScript/Vite. Source identity is stable and source content is verified against SHA-256 before evidence presentation. Claims preserve existing `locator_json`; machine/source observations enter pending review. Assessment service remains deterministic and authoritative.

| Boundary | Contract | Status |
|---|---|---|
| Ingestion → source registry | project, filename/media type, SHA-256, status, retained original | Existing CSV/PDF; JSON adapter assigned |
| Source → evidence locator | source ID plus modality-specific locator and verification state | CSV/PDF existing; source metadata extension assigned |
| Evidence → claim | claim `source_id`, locator JSON, user interpretation separate from excerpt | Existing CSV/PDF; alias work assigned |
| Claims → assessment | two reviewed claims, deterministic relation, comparability, reason codes | Existing temperature-focused engine; unit reason improvement assigned |
| API → UI | real API response, explicit error state, no fabricated evidence | Existing; claim selector component assigned |
| QA → showcase | synthetic fixtures, isolated tests, reproducible scenario | Assigned; pending report |

Database safety: root database is protected. All agent verification must use isolated disposable databases and source paths. Agents work in separate scratch workspaces; integration patches are applied by the Master after review to avoid conflicting edits.
