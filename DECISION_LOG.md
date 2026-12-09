# PRAMREKHA Decision Log

| ID | Issue | Evidence | Decision | Reason/status | Owner |
|---|---|---|---|---|---|
| D-01 | Local MVP stack | README, architecture, current source tree | React/TS/Vite + FastAPI modular monolith + SQLite | Implemented baseline; local-first | Architecture |
| D-02 | PDF baseline | PDF research and source implementation | Keep pypdf for bounded born-digital page text | No benchmark supports switching; no automatic claims | Architecture/Documents |
| D-03 | Identity linking | ADR-010 and integration docs | Casefold-normalized exact identifier only; ambiguity remains unresolved | Avoid false merges | Backend |
| D-04 | Assessment | Architecture/domain contracts | Deterministic comparability; unknown identity/time abstains | Auditable, model-independent MVP | Evidence/Backend |
| D-05 | Upload body limit | v0.10 docs and reported 13-test suite | Scope request cap to POST CSV/PDF; body count plus declared length | Implemented; independent verification pending | Backend/QA |
| D-06 | API exposure | Security review | Local-demo only; no public/shared exposure before auth/access design | P0 security gate | Architecture/Security |
| D-15 | PDF claim locator | Research handoff | Recommended quote/offset against immutable versioned artifact, geometry where replayable | OPEN owner decision | Owner |
| D-16 | Brand family/palette | Lead decision sheet | No approval yet | All identity proposals pending | Owner |
