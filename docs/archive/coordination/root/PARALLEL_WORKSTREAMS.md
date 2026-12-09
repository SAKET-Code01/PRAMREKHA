# PRAMREKHA Parallel Workstreams

Integration lead: Master thread `mcp:a25a62ad-02ce-45c7-a92b-ad999cdad1d8`. Shared contract: FastAPI `/api/v1`, SQLAlchemy persistence, immutable source IDs and SHA-256, claims with provenance in locator JSON, claims begin pending review, deterministic assessments return reason codes. Local services remain loopback-only; all tests use isolated databases.

| Workstream | Thread | Initial assignment | Status | File ownership / integration |
|---|---|---|---|---|
| Source Ingestion & Extraction | [Source Ingestion & Extraction](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:df9bef8d-8b8b-4402-b361-2e63a6dcbf00) | JSON ingestion adapter, validation, source hash, tests | Launched; preparing | New ingestion module/tests; integration lead wires router |
| Evidence & Provenance | [Evidence & Provenance](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:2e71f627-e8c7-4501-922a-3696067ea740) | Source metadata and integrity extension with tests | Launched; preparing | Dedicated metadata/migration files; integration instructions |
| Claims, Entities & Ontology | [Claims, Entities & Ontology](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:17738450-a810-4a9a-b2f6-baf8960e6258) | Alias registry and safe matching support | Launched; preparing | Dedicated alias module/migration/tests; no auto-merge |
| Comparability & Conflict Detection | [Comparability & Conflict Detection](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:5c43b462-dbfe-47b5-8e20-e528c2f13fd8) | Explicit missing/incompatible-unit outcomes | Launched; preparing | Dedicated helper/tests; preserve current policy |
| Frontend & User Experience | [Frontend & User Experience](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:b3f17864-611b-44e3-a576-65d12a681bb5) | Standalone reusable claim-pair selector | Launched; preparing | Dedicated component/tests; integration lead wires App |
| QA, Security & Showcase | [QA, Security & Showcase](t3-thread://v2/69576624-056f-47a0-8003-6f8d321383b3/mcp:b4333a2c-5f9f-46fe-a099-865ff0784959) | Synthetic showcase fixture and reproducible scenario | Launched; preparing | sample-data/docs/testing files; label synthetic |

Agents must report inspected code, changed files, endpoints/contracts, test commands/results, limitations and integration dependencies. No agent may access or modify root `pramrekha.db`.
