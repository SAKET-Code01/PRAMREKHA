# PRAMREKHA orchestration architecture

## Decision

**Recommendation:** use a lightweight coordinator-led, artifact-first workflow with sequential acceptance gates and selective parallelism. Do not introduce an agent framework or durable workflow runtime for this T3 coordination setup. The working unit is a named thread with a bounded assignment; the source of truth is the shared repository's task register and reviewable artifacts.

## Operating model

1. Coordinator decomposes work into bounded tasks with owner, files/area, dependencies, and acceptance criteria.
2. Assign independent read-only research or disjoint documentation in parallel. Assign a single writer to each overlapping file or code area.
3. Specialists report findings and evidence in artifacts or messages. Handoffs transfer task ownership only when explicit; they do not imply acceptance.
4. Coordinator integrates and inspects the diff. An independent QA/security role reviews the integrated result against criteria.
5. Defects return to the responsible owner; QA retests. Unresolved decisions or repeated failures escalate to the project owner.

## State and recovery

Maintain THREAD_REGISTRY.md as the human-readable control plane: assignment, owner, status, dependency, verified work, evidence, blocker, next action. Treat filesystem artifacts and Git diff as authoritative for work state; thread completion labels are not proof. On interruption, inspect registry, thread history and current diff, then resume from the last verified checkpoint. Because preview is unavailable and no durable orchestrator was verified, do not promise automatic recovery or browser QA.

## Approval and evaluation

Proceed with reversible work authorized by the assignment. Ask the owner only for product decisions that change scope/behavior or external irreversible actions. Preserve explicit proposed/approved status for decisions. Keep QA independent from implementation where practical; use reproducible evidence and distinguish not-run from passed. For PRAMREKHA's evidence product, preserve source links, uncertainty, review events and deterministic assessment boundaries; agents may assist review but must not silently assert engineering truth or resolve conflicts autonomously.

## Concurrency and repository safety

The current checkout is shared, not guaranteed worktree-isolated. Allocate file/area ownership, avoid concurrent edits to the same file, communicate integration changes, and serialize writes to central architecture, registry and product entry points. Before integration inspect `git status` and `git diff`; do not overwrite another thread's work. Use isolated worktrees only when T3 explicitly binds them and integration cost is justified.

## Retries and escalation

Use bounded retries for transient tool/network failures and ensure replay does not duplicate writes. After repeated failure, missing capability, contradictory evidence, or ambiguous requirements, report exact blocker, attempts/evidence, impact, and the decision needed. The coordinator either narrows/reassigns the task or escalates to the owner. Browser preview currently reports unavailable; mark visual QA unverified and route browser-dependent checks to a thread with an available browser host.

## Mapping to current PRAMREKHA threads

- Master: integration owner for backend/API and final diff coherence.
- Architecture: contracts, decisions and cross-module consistency; proposes decisions, owner approves product changes.
- QA: independent integrated browser journeys and defect retest, conditional on browser availability.
- QA Security: read-only security/regression review, separate from implementation.
- UI: frontend implementation/visual behavior; coordinate shared files with Master and QA.
- Documents: extraction research and evidence-backed recommendation.
- Brand: identity research/asset handoff; owner decision remains explicit.
- Coordinator: registry, assignment boundaries, integration and acceptance status.

Keep the current specialist set task-driven. Add roles only for a concrete independent deliverable; unnecessary agents add handoff and integration overhead. The main current limitation is that shared checkout prevents strong filesystem isolation, and preview unavailability prevents complete browser acceptance.
