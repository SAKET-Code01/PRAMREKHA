# PRAMREKHA Dependency Map

```mermaid
flowchart LR
  CAP[Current tool/browser capability] --> E2E[QA-001 browser loop]
  BE[BE-001 upload cap] --> SEC[SEC-001 independent review]
  BE --> E2E
  UI[UI-001 visual review] --> E2E
  OWNER[Owner brand decision] --> BRAND[Brand/UI integration]
  OWNER2[Owner D-15 locator decision] --> DOC[DOC-001 fixture benchmark]
  DOC --> PDF[Future PDF claim authoring]
  ABSTRACT[Original abstract] --> TRACE[REQ-001 traceability]
  ORCH[ORCH-001 research] --> OPS[Task/workflow process]
```

Parallel now: independent upload-cap security review, brand decision package review, orchestration research, UI static audit. Sequential: browser E2E after browser host and disposable setup; PDF benchmark after licensed fixture corpus and locator decision; brand integration after owner approval.

Shared-repo safeguard: master owns backend request middleware; UI owns frontend source; brand owns branding assets/docs only; QA/security are read-only except QA evidence report. Research documents have sole owner Research/Architecture. Avoid concurrent edits to architecture status and README; coordinate through task board.
