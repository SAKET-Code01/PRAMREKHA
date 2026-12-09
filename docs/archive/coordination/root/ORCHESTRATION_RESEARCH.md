# Orchestration research

Updated 2026-12-09. This is a source-grounded comparison for PRAMREKHA's engineering-agent work, not a framework implementation plan. Source claims are linked; recommendations are labeled as such.

## Patterns compared

| Pattern | Strength | Cost / risk | PRAMREKHA fit |
|---|---|---|---|
| Manager + specialists | One coordinator owns scope, integrates outputs and acceptance. OpenAI calls this agents-as-tools; manager retains control. [OpenAI](https://openai.github.io/openai-agents-python/multi_agent/) | Coordinator bottleneck; context and integration burden. | Best default for bounded research, implementation, QA and architecture roles. |
| Handoff | A specialist takes over the active turn. [OpenAI handoffs](https://openai.github.io/openai-agents-python/handoffs/) | Ownership may become unclear; history and final acceptance can fragment. | Use only for clearly routed self-contained work; coordinator still reviews deliverable. |
| Parallel | Independent tasks fan out and later join. OpenAI describes concurrent agent execution; ADK and graph workflow systems support workflow routing/fan-out. | Shared checkout collisions, duplicated effort, inconsistent assumptions, merge cost. | Parallelize read-only research and disjoint docs; serialize edits to shared files/product code. |
| Sequential | Explicit stages with artifact handoff and gates. Anthropic recommends simple workflows such as prompt chaining and routing before autonomous complexity. [Anthropic](https://www.anthropic.com/research/building-effective-agents) | More latency; intermediate gate can block progress. | Strong fit for implement ? independent QA ? correction ? acceptance. |

## Persistence, approval, evaluation

Frameworks offer progressively stronger runtime persistence. LangGraph checkpoints graph state by thread and supports resumption/HITL interrupts ([persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [HITL](https://docs.langchain.com/oss/python/langgraph/interrupts)); Microsoft Durable Task checkpoints and recovers workflow progress, including long waits ([overview](https://learn.microsoft.com/en-us/azure/durable-task/sdks/durable-task-for-ai-agents)); Temporal provides durable execution by replaying workflow history ([docs](https://docs.temporal.io/)). These are runtime guarantees, unlike a manually maintained thread registry. Google ADK provides sequential, parallel and loop workflow agents and session state ([workflow docs](https://google.github.io/adk-docs/agents/workflow-agents/)).

**Recommendation:** this T3 environment has thread history and shared files but preview is unavailable; do not claim crash-proof execution. Keep durable, reviewable state in THREAD_REGISTRY.md and task artifacts; record owner, status, dependency, acceptance criteria, evidence, and next action. Resume from the last verified artifact, not a claim that an agent completed. Human approval gates are for product decisions and irreversible external actions; routine reversible docs and code work proceed under assignment. Keep independent evaluation separate from implementation: QA/security reads the integrated result, reports evidence and defects, and owner fixes then retests. Anthropic recommends evaluation and tool-safety controls as components of effective agents; LangGraph and Microsoft document pause/resume approval mechanisms.

## Repo coordination and failure handling

Coding-agent worktree practice isolates concurrent edits; GitHub's Copilot coding-agent docs describe a temporary branch/worktree environment ([GitHub](https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-coding-agent)). T3 currently uses a shared checkout; therefore isolation is by ownership convention: one writer per file/area, avoid overlapping assignments, message before changing shared integration files, inspect git diff before/after, and serialize merges. This reduces but cannot eliminate conflict risk.

Retry only transient failures, with bounded attempts and backoff; preserve failure evidence and make operations idempotent before replay. On repeated failure, scope mismatch, missing capability, or uncertain data, stop and escalate to coordinator/owner with the blocker and evidence. Never loop retries without a bound. Browser QA is currently blocked by preview availability (`available=false` in registry); use static review only and report browser coverage as unknown until a supported browser exists.

## Sources and scope notes

- [OpenAI Agents orchestration](https://openai.github.io/openai-agents-python/multi_agent/) and [handoffs](https://openai.github.io/openai-agents-python/handoffs/)
- [Anthropic, Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
- [Microsoft Agent Framework Durable Task](https://learn.microsoft.com/en-us/azure/durable-task/sdks/durable-agents-microsoft-agent-framework)
- [Google ADK workflow agents](https://google.github.io/adk-docs/agents/workflow-agents/)
- [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) and [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [Temporal documentation](https://docs.temporal.io/)
- [GitHub Copilot coding agent](https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-coding-agent)

Framework features evolve; this comparison is a design-level review, not a version-pinned compatibility assessment. T3 thread and tool behavior is based on the repository's 2026-12-09 registry, not independent runtime verification.
