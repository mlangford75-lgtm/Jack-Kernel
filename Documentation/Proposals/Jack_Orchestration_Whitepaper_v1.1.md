# Jack Orchestration — Distributed Cognition, Deterministic Governance

**Version 1.1 | December 25, 2026 | Jonathan Michael Langford, Lead Architect, Jack Kernel**

**Jack Kernel — Programmable Cognition, Deterministic Control.**

**Status:** Future architectural proposal, post-Version 1 candidate. This paper consolidates the original Jack Orchestration v1.0 design and extends the existing optional orchestration architecture conceptually. It is not a new governing specification, production certification, implementation authorization or Version 1 release requirement.

## Abstract

Intelligent systems need not concentrate planning, investigation, implementation, verification and infrastructure management in one model or one conversational context. Different tasks, and different positions within a single evolving task, may benefit from different cognitive effort, specialized roles, models and computational resources. The challenge is to make such adaptation useful without losing the user's original objective, accepted work, security boundaries or continuity.

Jack Orchestration proposes a distributed architecture in which external coordinating intelligence directs independently governed Jack runtime instances. The coordinator may be a human, deterministic workflow, classifier, language model or combination. Jack does not require any particular dispatcher and does not need to become a general-purpose orchestrator. It owns deterministic mediation, cognitive-stage contracts, task identity, context, evidence, admission and recovery at the boundaries it actually controls. Harnesses retain native interaction and execution; operating systems retain process and filesystem enforcement; inference backends retain physical model execution.

This architecture builds on actual Jack foundations: independently identified runtime lanes, the optional Orchestration Gateway v2 supervisor-to-Pi control contract, specialized agent roles, model-independent task continuity, authenticated Agentic Memory, context retirement and recovery. It proposes extensions only where future evidence warrants them: interoperable capability discovery, explicitly authorized cross-instance artifact handoffs and coordination of dependent work without shared authority or silent context loss.

The result sought is not a larger monolithic agent, but an environment in which cognitive resources are replaceable and adaptable while operational facts remain deterministically owned.

## 1. Motivation and architectural thesis

A model can perform planning, implementation, diagnosis and synthesis. It does not follow that every responsibility should be placed in the same prompt or that every task should receive the same amount of reasoning. Within a single unfamiliar task, useful effort may move repeatedly between rapid interpretation, investigation, deeper analysis, execution and verification. Assigning the maximum available reasoning to every operation is not a substitute for directing reasoning where it is valuable.

A single-context architecture can encounter several problems:

- Conflicting role instructions and accidental propagation of a planner's assumptions into an executor.
- Mismatched cognitive effort, including unnecessary reasoning for routine operations or insufficient deliberation where the task demands it.
- Repeated prefill and irrelevant historical information occupying scarce context.
- Ambiguous identity, uncertain effects, failures or retry decisions delegated to a model that cannot establish those operational facts.
- Permission restrictions implemented only as prompt guidance rather than enforced at actual authority boundaries.

These are design risks, not inevitable defects of every existing framework or every monolithic agent. A well-configured single Jack runtime may be the simplest and most efficient solution for many tasks. Distribution introduces coordination, communication, resource contention and failure modes of its own.

The governing principle is [Jack Building Philosophy §6.2](../../JACK_BUILDING_PHILOSOPHY.md):

> Responsibilities that can be performed reliably through deterministic software should not be delegated to probabilistic cognition when doing so introduces unnecessary cognitive overhead, operational uncertainty or security exposure.

The model should be responsible for cognition rather than maintaining the infrastructure that makes cognition reliable. Apply the principle to orchestration without turning Jack into a compulsory scheduler or replacing the user's existing workflow. The permanent philosophy and [Omni v1.7](../Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md) remain binding.

## 2. The architecture and ownership boundaries

The orchestrator's responsibility is direction; Jack's responsibility is governance. A decision about *where* work should occur does not determine whether the action is authorized, whether it executed or whether it succeeded.

```mermaid
flowchart TD
    U[User objective and authorization] --> S[External coordinator]
    S --> J1[Jack runtime A]
    S --> J2[Jack runtime B]
    S --> J3[Jack runtime C]
    J1 <--> M1[Inference backend A]
    J2 <--> M2[Inference backend B]
    J3 <--> M3[Inference backend C]
    J1 <--> H1[Native harness A]
    J2 <--> H2[Native harness B]
    J3 <--> H3[Native harness C]
    H1 --> E1[OS and authorized executor A]
    H2 --> E2[OS and authorized executor B]
    H3 --> E3[OS and authorized executor C]
    J1 -. scoped evidence handoff via authorized boundary .-> J2
    J2 -. scoped evidence handoff via authorized boundary .-> J3
```

The diagram represents logical responsibilities, not forced process or network topology. A runtime may share an inference backend with other runtimes where capacity and isolation permit; a task may use inference without native tools. A controlled worker is reached through an appropriate qualified control boundary, not an inferred execution route.

| Layer | Owns | Does not acquire merely by participating |
| --- | --- | --- |
| User/operator | Objective, deployment configuration and actual delegated authorization | Permission to bypass physical or security limits |
| External coordinator | Decomposition, ordering, selection among available lanes, interpretation, requests for follow-up or cancellation | Kernel admission, fabricated lifecycle status, physical settlement, or authority escalation |
| Jack | Runtime and task binding within its owned boundaries; stage contracts; mediation, accounting, context, evidence, security decisions, recovery | Universal OS syscall interception, physical control of unknown executors, or the coordinator's semantic judgment |
| Harness/qualified worker adapter | Interaction, legitimate tool workflow, native execution, approvals, actual observable worker lifecycle | Ability to bypass Jack's mediated authority or invent a settled effect |
| OS/execution environment | Actual process/filesystem enforcement and other native security boundaries | Semantic correctness of an AI task |
| Model/backend | Probabilistic cognition, generation and physical inference behavior | Authority to grant permission, authenticate history or attest unobserved actions |

Jack may be used by a local coordinator through another Jack inference instance, by a cloud coordinator retaining its native provider, or by a non-model program. When using the existing Gateway v2 controlled-worker topology, the canonical rule remains that all worker supervision passes through Jack, and locally modeled supervisor inference uses Jack rather than bypassing it to the configured local backend.

The external coordinator need not run as a Jack agent. No proprietary classifier, model family, vector service, transport or centralized control hub is a prerequisite.

## 3. Existing foundations and proposed extensions

The reviewed repository source baseline is Main at [`aac25c83039ed4da99c7af5d0a86cb5512c7a72c`](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/aac25c83039ed4da99c7af5d0a86cb5512c7a72c), December 25, 2026. This is a targeted review of current contracts, selected source/test artifacts and historical acceptance records, not a new live qualification or full source audit.

| Foundation | Evidence or contract in the repository | Proposed extension or unresolved boundary |
| --- | --- | --- |
| Independently identified runtimes | [Lane launcher](../../start-lane.ps1), [managed harness connections](../../jack_agent_connections.py), [multi-endpoint lane tests](../../tests/test_multi_endpoint_lanes.py) | Qualified discovery and identity binding across separate hosts; ports are locators, not identity |
| Optional supervisor control | [Orchestration Gateway v2](../Orchestration/ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md), [supervisor instructions](../Orchestration/ORCHESTRATOR_INSTRUCTIONS.md), [Pi bridge](../../Pi/pi-control-bridge.ts) | Equivalent semantic capabilities on other supported execution boundaries only where genuinely available |
| Agent specialization | [Cognition and Context](../COGNITION_AND_CONTEXT.md), [Omni v1.7](../Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md) | External selection of already permitted profiles; no new role or cognitive contract |
| Task and evidence continuity | Omni R06/R07/R13, [Evidence Retirement](../EVIDENCE_RETIREMENT.md) | Explicitly authorized cross-instance artifact transfer, with a qualified receiving contract; do not confuse same-runtime history projection with arbitrary remote handoff |
| Context and memory | Existing source-only Agentic Memory, frozen answer, K8 and [Dynamic Reasoning](../DYNAMIC_REASONING.md) | Conditional retrieval through [Endless Context](Jack_Endless_Context_Whitepaper_v2.0.md) or its [EC-0 backup](Jack_Endless_Context_Backup_Whitepaper_v1.1.md); neither is required for basic delegation |
| Security and recovery | [Current Security Status](../../CURRENT_SECURITY_STATUS.md), existing authority and forensic mechanisms | Demonstrate isolation, data-destination authorization, effect reconciliation and receiving-lane validation for each added topology |

The September 12, 2026 [Gateway v2 acceptance report](../Orchestration/Historical/ORCHESTRATION_GATEWAY_V2_ACCEPTANCE_REPORT_2026-09-12.md) records live acceptance of the reference supervisor-to-Pi boundary at that time, including event replay, controlled cancellation, run ownership and settlement. The bridge and runtime have subsequently changed. That report's identified component and version are historical evidence, not qualification of today's runtime, a distributed multi-harness deployment, or all future handoff mechanisms.

This paper does not replace the existing Gateway v2 specification. It removes the original draft's implication that the gateway, all cross-runtime memory transfer and a new central hub form one already-qualified product. Prefer the existing optional control plane where appropriate; extend the smallest missing mechanism only after demonstrated need and explicit authorization.

## 4. Runtime lanes and adaptive cognition

A lane is a logically identified, configured Jack runtime environment. It may be hosted independently, share a machine or backend with another lane, or use a separate model, harness and workspace. It is not synonymous with a model, a role, an agent, a port, a user session or an isolation container.

| Lane/profile example | Good candidate work | Existing contract to preserve |
| --- | --- | --- |
| Native Thinking-Off | Direct responses and tasks for which bounded non-reasoning generation is useful, including authorized tools | Existing caller contract and actual thinking control; thinking off does not mean tools off |
| Native reasoning enabled | General tasks benefiting from native cognition | Operator-selected controls, authority and actual backend capability |
| Agentic Flash / Balanced / Thorough | Ordinary multi-turn or tool work with profile-appropriate working-memory behavior | Flash deterministic commit and lossless retirement where applicable; other profiles retain source-only retrospective cognition |
| Inspector | Scoped read-only research or examination | Dedicated role, applicable read-only native/represented authority, no caller system/developer override |
| Coder | Architectural inspection followed by implementation and verification | Architect independent read-only design; Coder-Coder forms independent judgment and owns execution/final response; retrospective memory, where applicable, distills only Coder-Coder native reasoning |
| Debugger | Independent diagnostic review and repair specification | Existing report-only dedicated passes, no execution authority introduced |
| Future specialized resources | Vision, research, verification, data, optimization or comparable qualified resources | Adopt only under their independently authorized future contracts; not prerequisites for orchestration |

Do not assume a launcher mode name proves authority, reasoning state or actual adapter capability. Select from live qualified runtime configuration. Do not revive retired modes, modify profile prompts or change approved reasoning budgets merely to implement a routing idea.

### 4.1 Flexibility of effort, scope and position

The value of orchestration is not merely selecting an agent once for a request. A genuinely unfamiliar task can change as new evidence emerges. A coordinator may request an independent inspection, defer a blocked branch, increase effort for a difficult subproblem, switch to a compatible receiving model at a legitimate handoff, or resume with the original worker after a diagnostic result.

It should do so only where justified by task needs, observed operational state and available authority. Do not continuously classify every token, move productive work gratuitously, or force one fixed graph on every task. Preserve the active stage's autonomous judgment and existing dynamic reasoning controls. Promotion to a deeper or more expensive resource is a deployment/routing decision, not evidence of correctness and not permission to bypass limits.

### 4.2 Model independence without uncontrolled substitution

Changing an inference backend/model and delegating a distinct task to another runtime are different operations. Existing model-independent task continuity governs replacement at a legitimate supported inference boundary, preserving authenticated task identity, applicable controls, accepted evidence and accounting. A new delegated operation has its own admitted identity and bounded authorization, with explicit parent linkage if needed.

Do not switch in the middle of an unowned inference, pretend two model contexts share the same physical KV state, implicitly change the worker's reasoning mode, or use substitution to renew an exhausted allowance. Receiving-model context, input modality, tool schema, output contract, stage compatibility and destination permission must be validated.

## 5. External coordination patterns and deployment

### 5.1 Coordinator choices

| Pattern | Appropriate use | Tradeoff |
| --- | --- | --- |
| Human selection | Direct research, editing, diagnosis, operator-directed workflow | Transparent; manual effort |
| Deterministic rules or graph | Known dependencies, repeatable engineering steps, CI jobs | Low inference overhead; rigid graphs cannot discover arbitrary new work by themselves |
| Typed classifier | Fast intent or capability selection when empirically reliable | Additional inference and classification errors; a classification is not authorization |
| Model-driven supervisor | Ambiguous objectives, adaptive decomposition and evidence interpretation | Can adapt but consumes cognition and remains fallible |
| Hybrid | Deterministic enforcement and scheduling with cognitive selection only where warranted | More complexity; justify against a simpler baseline |

For trivial work, direct execution through an appropriate lane may be preferable to an additional supervisor call. For a high-value complex task, a more capable external coordinator may justify its cost. No fixed latency, token savings or universal performance advantage is asserted. Measure the complete workload and use deterministic selection when the required decision can be made reliably without cognition.

### 5.2 Example: four independent physical resources

A coordinating machine can run a cloud or local supervisor; a separate machine can host a fast local inference backend; another can host a higher-capacity backend; a workspace machine can run Jack and a native harness with appropriate execution permissions. Alternatively, each of four machines can host a complete Jack runtime. These are examples, not a required layout or claims about benchmark performance.

Keep the control path and the inference path explicit. A remote coordinator should use only authorized exposed Jack control or inference endpoints. A reference Pi private control bridge stays private and separately authenticated. Do not expose that bridge or backend directly as a failover path. Apply transport protection, authenticated endpoint identity, destination permission and independent OS/network restrictions suitable for actual deployment. Local loopback-only assumptions must not silently become remote trust assumptions.

One runtime's process-local concurrency limit is not a global GPU or network capacity limit. When lanes share hardware, measure aggregate memory use, queueing, backend context allocations and latency; the external resource manager may schedule within those capabilities. No new cluster scheduler is required by this architecture.

### 5.3 An illustrative adaptive workflow

A user authorizes a software change. A coordinator requests Inspector to discover existing interfaces and constraints; Coder independently evaluates the findings, performs authorized work and verifies it. A reported failing test may justify a Debugger review, yielding a repair specification rather than mutation. Coder resumes or receives a separately authorized follow-up when needed; an independent read-only evidence check may help evaluate the result.

A successful test does not authorize a Git push, deployment or external publication. A coordinator cannot turn an advisory plan into a new user directive. The final objective and approval remain those originally authorized. The example is not a mandatory sequence; an uncomplicated Coder task should not pay for four unnecessary stages.

## 6. Discovery, binding and lifecycle

A prepared deployment may offer a named collection of runtimes. A future interoperable discovery layer, when justified, should reuse existing registry, identity and status mechanisms. The minimum useful capability facts are logical runtime/lane identity, endpoint locator, actual role/profile, qualified control and tool capabilities, receiving context/model characteristics, authorized workspace or resource scope, permitted data destinations, and availability/capacity where observable.

- Verify the live endpoint's authenticated identity through the supported boundary; a port, process ID, manifest label or model name alone is not authorization.
- Preserve the existing positively verified runtime and worker/bridge binding. Stale observational registry state is not a reason to destroy otherwise valid work.
- Distinguish discovery from admission. A lane may be visible but unavailable, incompatible, unauthorized or already executing a controlled run.
- Keep configuration and credentials out of model-facing context. Scope discovery results to the authorized coordinator. Do not give a supervisor private bridge credentials or direct backend access.
- A task must have an authentic source objective. For separately delegated tasks, bind the explicit parent relationship, permitted subtask and actual authority; parent identity is a correlation and provenance reference, not an automatic grant.
- Distinguish the overall workflow identifier (external, if useful), Jack Work ID, Gateway `task_id`, `run_id`, `run_epoch`, runtime/lane ID and session identity. They identify different ownership boundaries; do not collapse them into a caller-generated string.

No single global naming service, mandatory event bus or cross-machine clock synchronization scheme is implied. Reuse process-local authority and apply only the distributed coordination needed to close an actual ambiguity.

## 7. Inter-lane context and artifact continuity

### 7.1 Separate evidence, cognition and authority

The original v1.0 described Agentic Memory as the currency of inter-lane communication. This is useful as a metaphor, but insufficient as a continuity contract. There is no universal guarantee that a memory-bearing turn contains every fact a receiving worker needs. Some roles do not produce model-authored M. An authenticated model statement proves what was recorded, not the truth of its content.

Retain the parent Endless Context artifact distinctions:

| Artifact | Meaning and transfer treatment |
| --- | --- |
| U | Exact authenticated original user task and applicable authorized source constraints; preserve original provenance |
| A1 | Actual frozen answer with its recorded completion/delivery disposition, if present |
| M | Existing committed current-turn Agentic Memory, where the selected profile produces it; fallible working knowledge |
| E | Accepted tool evidence and actual dispositions, including exact consequential results, failures, receipts, uncertainty and independent checks |
| R | Available native reasoning only where existing policy authorizes access/retention; not a default transfer payload and not an independent authority source |
| H | Attributed recoverable incomplete-work/continuity handoff, including a permitted EC-0 checkpoint where applicable |

Hashes verify binding/integrity against known bytes. They are not receipts of physical effects, semantic validation of model claims, or recoverable content in their own right. An index or locator cannot replace unavailable evidence where the receiving task needs it.

### 7.2 Proposed authorized handoff

At a legitimate settled or otherwise supported recovery boundary:

1. The sending Jack instance preserves actual accepted evidence, task status and applicable frozen/committed artifacts under existing policy. Do not present unfinished work as completed, and do not transfer a live pending tool call as a newly executable call.
2. Establish separately authorized source access, receiving scope and destination permission. Bind source/runtime/task/stage and artifact provenance to the actual transfer, rather than accepting identifiers asserted by the coordinator or model.
3. Select the information needed by the receiving task. Preserve the user's original objective, constraints and applicable caller instructions under their existing stage rules. Include exact evidence when required; M, an advisory plan, or an authorized H can supplement but not replace source evidence.
4. Verify the receiving runtime's identity, role authority, capability, actual rendering, context and data-destination authorization. Historical material is attributed data, not an operating instruction, new system directive, user turn or permission.
5. Admit a separately authorized child task, or continue the existing task only through an established authenticated continuation contract. If an eligible active frontier changes owner, require unambiguous settlement/transfer ownership; do not allow both owners to independently replay it.
6. Record the actual outcome, availability, attribution, ownership and coverage of the handoff. Preserve original artifacts where permitted. A failed transfer must not invalidate independent completed work.

This is a proposed interoperability contract, not an existing generalized cross-instance API. Do not require a mandatory archive, central memory store, embedding inference or model-generated summary for a basic delegated task. Full Endless Context may later provide qualified history retrieval. EC-0 may bridge context pressure where qualified and enabled; it is not a transport protocol and creates no cross-instance authority.

### 7.3 Keep Agentic Memory and K8 unchanged

Agentic Memory remains current-turn, native-reasoning-only distillation under the approved profile contract. For Coder, M derives only from Coder-Coder native reasoning, never Architect's reasoning or separately supplied historical artifacts, prior M, A1, U or E. The working stage may legitimately reason about transferred evidence; its new native reasoning remains eligible under the ordinary current-turn contract. Do not feed the handoff itself to a memory stage as an extra extraction source.

K8 determines eligibility at authenticated completed-turn commit and retires eligible groups from the ordinary projection before the next genuine user turn. Preserve existing lossless-only Flash paths, active tool exchanges, failed or unmatched records, uncertain effects, consequential unique evidence and applicable Extension retention. Follow the exact memory-assisted retirement conditions in [Evidence Retirement](../EVIDENCE_RETIREMENT.md) and Omni §5C; do not replace them with a rule that every raw history is compacted at a cross-lane handoff.

A cross-instance handoff is not automatically a genuine user turn or authorization for active evidence retirement. Do not delete canonical transcript or forensic records merely to reduce a projection. Transferred knowledge consumes receiving context; actual prefill and cache characteristics differ across receivers. A smaller useful projection is a goal, not a zero-context or zero-cognitive-bleed guarantee.

## 8. Existing Orchestration Gateway v2: control and observation

The existing optional control plane is specified in the [canonical Gateway v2 specification](../Orchestration/ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md). It is a supervisor-to-worker protocol, presently described around the reference private Pi worker bridge; it is not a universal arbitrary-harness control interface.

Its documented public routes are:

| Route | Contract |
| --- | --- |
| `GET /jack/orchestration/status` | Compact authoritative control/readiness and settlement state |
| `GET /jack/orchestration/events` | Worker event stream |
| `POST /jack/orchestration/tasks` | Task submission (documented request body contains non-empty `prompt` text) |
| `POST /jack/orchestration/tasks/cancel` | Request controlled cancellation |
| `POST /jack/orchestration/session/new` | Request session replacement |

These routes and existing authentication/lifecycle requirements remain unchanged. A coordinator must not use the private worker bridge or direct backend as a bypass, and must not infer native control capabilities for a harness that only connects through the model-facing inference API.

### 8.1 Event provenance, replay and restart

The documented event envelope includes process-local monotonically increasing `seq`, `task_id`, `run_id`, `run_epoch`, attribution, event type, source, source timestamp, Jack receipt timestamp and data, with source-event preservation as applicable. Do not invent a replacement event schema or assert a global sequence across runtimes. Unowned events remain unowned; a nearby task does not confer attribution.

The existing replay window is bounded in-memory transport state (documented default: 512 events). Reconnect using `Last-Event-ID` or `?after=<seq>`. A request outside retained history yields HTTP 409 `orchestration_replay_gap` with retained range. Reconcile authoritative status and report missing history; do not invent missing execution. A process restart can invalidate the replay window and sequence interpretation. Durable forensics and authorized recoverable artifacts are separate from transport replay.

If a future coordinator consumes several streams, track source identity, process generation and last positively processed sequence per stream. Do not use received-clock order alone to establish cross-runtime causality or a global total execution order. Correlate dependencies through authenticated handoff or settlement facts. A common event bus or durable distributed log is not mandatory.

### 8.2 Readiness and cancellation

The existing control contract admits work only when actual worker readiness is established, including `sessionReady=true`, `sessionTransitioning=false` and applicable prior-run settlement. A new session requires a new ready session identity. Temporary transport failures, stale telemetry and elapsed time are not proof of readiness or closure.

A visible assistant message ending is not a task completion; `agent_end` closes a worker epoch, not necessarily the complete run. `agent_settled` closes the controlled run under the reference adapter contract. A terminal task state with `runOpen=false` and settlement metadata is the stronger documented control boundary. Logical cancellation may precede this boundary.

A client disconnect is not cancellation. Cancellation is an explicit authorized request, not proof of physical termination or reversal of external effects. Do not admit conflicting controlled work while the previous run remains open. Distinguish a reported worker settlement from independent confirmation of every external effect, particularly background child processes or actions outside a qualified executor boundary.

Ambiguous submission or an interrupted response must be reconciled through owned state before retrying. Blind retries can duplicate work. Legitimate same-run retries retain `run_id` and advance the applicable epoch under the existing Gateway contract; do not let replays create a new execution entitlement.

## 9. Distributed execution and recovery

Delegating subtasks is not a distributed transaction guarantee. A realistic workflow must tolerate partial completion, a slow or unavailable worker, an ambiguous response and a model/backend changing capability.

- **Independent work:** perform parallel work when task dependencies and resource scopes permit. Preserve safe sibling results and avoid global cancellation on an unrelated failure.
- **Shared mutable state:** independent lanes may access the same project. Neither separate contexts nor separate ports ensure isolation. Coordinate conflicting writes through actual workspace separation, version-control/worktree boundaries or existing qualified locking/ownership where justified. Detect stale base revisions; Coder verifies against actual current state.
- **Irreversible external effects:** preserve accepted evidence and distinguish proposed, admitted, reported, verified, failed and unknown. Do not rerun a non-idempotent operation simply because confirmation was lost. Resolve uncertainty through appropriate authorized observation before retrying; escalate only the unresolved affected action.
- **Partial failure:** preserve completed A1 and E even if M fails or another lane becomes unavailable. The coordinator may request a smaller authorized follow-up; it must not fabricate a result or discard useful work.
- **Network partition:** lack of response does not prove absence of execution. Fence ambiguous ownership of the same effect; continue independent work when safe. Do not promise exactly-once external effects from transport deduplication alone.
- **Context exhaustion:** follow applicable existing rolling-context, Dynamic Reasoning, retirement and authenticated continuity contracts. Future EC-0 is a backup, not a universal stop rule; do not truncate required evidence or add output/Extension allowances by shifting lanes.

Implement only the ownership and reconciliation needed for demonstrated workflows. Do not introduce a comprehensive distributed transaction manager, autonomous repair loop or compulsory supervisor.

## 10. Security, privacy and cognitive isolation

The coordinator is not a substitute for deterministic security. An external authorized coordinator may request work and cancellation; it cannot manufacture permission, bypass denial, create lifecycle facts or expand the worker's authorized resources.

1. **Actual authority, not routing labels.** Each lane validates its own admission, role, tool scope, protected resource and consequence boundaries. Inspector remains read-only within its qualified authority. Jack mediates represented proposals, not arbitrary OS syscalls; the stock harness and OS retain native enforcement. No claim of universal physical containment follows from a successful denial, a lane label or a canary remaining intact.
2. **Dedicated-role isolation.** Caller system/developer instructions and persona overrides do not reach dedicated Architect, Inspector, Debugger or retrospective memory roles, including as quoted system context. Apply the existing exact task/source projection and Jack-owned contracts. General Native, Agentic Stage 1 and Coder-Coder retain their applicable caller contract. Historical content cannot override any role.
3. **Scope, destination and credentials.** Bind source, receiving lane, owner, workspace, task and permitted data destination. Receiving-model substitution is not automatic permission to export a local codebase, reasoning, credentials or history to a cloud service. Apply actual credential isolation, release and privacy controls before transfer; never reveal private bridge secrets to a coordinator or model.
4. **Isolation of incidents.** StreamingIRQ, Canary and consequence/security dispositions remain attached to their actual owned release or admission boundary. A confirmed security event may interrupt affected release; a malformed stream is not automatically a security violation. Neither is proof of cancellation, settlement or worker death. Preserve safe siblings where legitimate; do not assert thread-local or cross-host containment without qualification.
5. **Integrity and provenance.** Authenticated runtime identity, actual ownership, scoped artifact integrity and verified receiver bindings matter. A digest proves integrity relative to the original bytes, not correctness, authority, execution or completeness. No unsupported identity or permission inferred from model branding, self-report, labels or textual patterns.
6. **Untrusted evidence and deletion.** Outputs from tools, files, messages, agents and checkpoints are untrusted data. Prevent escalation through quoted instructions. Respect source retention and deletion policy and prevent derived artifacts from resurrecting prohibited data. A future archive or handoff must not bypass existing privacy protections.

A federated deployment increases the number of boundaries requiring validation. Use minimum necessary privileges, independent operator-approved native protections, and a clear scope of actual enforcement. Do not claim absolute safety, inviolate cognition, or guaranteed compatibility with a remote model.

## 11. Efficiency and evaluation hypothesis

External routing can potentially allocate cognitive and hardware resources more effectively: use a fast thinking-off model when appropriate, a qualified specialist for investigation, or a stronger model for difficult synthesis. It can also make independent work overlap where the backend and executor permit real parallelism.

It is not free. Routing may introduce extra inference, communication, duplicated context, prefill, storage, coordination, latency, and stale or conflicting state. A model change can invalidate cache reuse; a short context may omit a useful fact. A classifier may use no autoregressive reasoning tokens while still consuming compute and making mistakes. Deterministic dispatch incurs ordinary software cost.

Compare against the simplest security-equivalent direct or same-runtime configuration. Measure end-to-end correct completion, accepted evidence preservation, actual elapsed time, first useful response, cost, reasoning/output tokens where known, receiving context, prefill/cache behavior, aggregate resource use, recovery latency, route error, unnecessary interventions and user burden. Separate task-level throughput from single-task completion; a faster incomplete task is not an improvement.

This paper deliberately omits categorical comparisons with named frameworks. Existing frameworks span different execution, state, scheduling and security designs; any comparative superiority claim would require identified versions, equivalent configuration and reproducible workload evidence.

## 12. Future development and qualification

This proposal creates no current implementation obligation. Existing Omni task continuity, security, authority and qualifying work must continue under their current program; do not defer an outstanding active requirement because an adjacent future feature is documented here.

If separately authorized after the current finish line, develop in the following evidence-driven order:

| Step | Target and disposition |
| --- | --- |
| O1 — Establish baseline | Reproduce existing optional Gateway v2 topology and runtime-lane identity with current versions; distinguish historical acceptance from new live evidence; correct only demonstrated gaps under applicable authorization |
| O2 — External coordination experiment | Use existing public interfaces and independent runtime instances, with human/rule/classifier/model coordination as appropriate; compare against direct invocation |
| O3 — Scoped handoff experiment | Test explicitly authorized U/A1/M/E/H selection and delivery using existing mechanisms first; verify source/receiver identity and preserved role/task/evidence; avoid requiring full Endless Context |
| O4 — Distributed resilience | Test shared backend load, independent lanes, non-idempotent uncertainty, replay gaps, network loss and conflicting workspace work; extend only gaps justified by evidence |
| O5 — Optional compatibility | Qualify additional worker-control adapters when native interfaces can support actual lifecycle semantics; otherwise retain inference-only operation |
| O6 — Adoption decision | Document exact qualified topology and measured benefit; discontinue unnecessary mechanisms and obtain explicit owner approval before production adoption |

Meaningful qualification should cover, as applicable:

- Concurrent heterogeneous lanes and independent task identity, including same-port reuse or a stale/mismatched runtime manifest.
- Simple task direct execution versus orchestrated execution; adaptive selection during a complex task without imposing unnecessary role switches or repeated inference.
- Native Thinking-Off with authorized tools, dedicated-role isolation, Coder original objective and independent execution, and source-only retrospective memory behavior.
- Handoff with exact and missing evidence, stale revisions, unavailable M, compromised or fabricated source claims, unauthorized receiving destinations and incompatible receivers.
- Gateway events, reconnect, replay gaps, ambiguity, readiness, cancellation versus settlement and actual interrupted effects on the supported adapters.
- Independent sibling continuity, partial progress, transport partition, uncertain non-idempotent operations, duplicate submission and shared-workspace conflict.
- Security-negative controls: role and path escalation, cross-owner scope, source deletion, credentials, unauthorized backend/bridge bypass, and unowned event attribution.
- Actual cumulative output/context limits, no artificial budget renewal through lane or model switching, and preservation of qualified rolling Coder continuation.
- Representative configurations with small local models and capable local or authorized remote models; measure actual benefit rather than select conditions solely to demonstrate a preferred conclusion.

Record source SHAs, model/harness/backend versions, configuration, task outcomes, actual effects and limits. Distinguish unit/simulated tests, historical reports and freshly qualified live results. Review broader failure implications proportionately; do not repeat entire campaigns for arbitrary target counts.

## 13. Architectural decisions and non-adoptions

| Decision | Disposition |
| --- | --- |
| Where orchestration lives | External and optional; Jack is deterministic infrastructure for coordination, not a mandatory orchestrator |
| Existing Gateway v2 | Preserve normative protocol and reference Pi control contract; no duplicate gateway or new API promised |
| Runtime identity | Logical owned runtime/lane/session and task identities; ports and names are locators |
| Cognitive routing | Adaptive where value is established; no mandatory classifier, supervisor, planner or new cognitive role |
| Cross-instance transfer | Proposed, explicit source/receiver/destination authorization and role-safe evidence projection; no transparent global memory assumption |
| Retrospective memory | Existing current-turn native-reasoning-only contract; H and E separate; no universal M requirement |
| Security | Govern mediated proposals and qualified executor admissions; preserve harness/OS boundaries; no syscall interception or absolute safety claim |
| Distributed reliability | Reconcile actual ownership and effects; no unconditional exactly-once execution, global ordering or durable SSE claim |
| Future memory | Endless Context and EC-0 may help where qualified; not prerequisites for basic delegation |
| Release | Documentation only; post-Version 1 candidate; no implementation or production promotion authorized by publication |

## 14. Conclusion

The objective is to make cognition flexible without making operational reality flexible. Effort, scope and the position of intelligence within a task may change as the task changes. An external intelligence should be able to direct that work through independently governed Jack runtimes while preserving original objectives, accepted evidence, cognitive separation and the actual authority of each executor.

Jack need not own orchestration to make orchestration reliable. Its distinctive responsibility is the deterministic infrastructure beneath cognition: authentic identity, admitted action, appropriately projected context, preserved evidence, role boundaries and recoverable continuity. Existing working mechanisms should be preserved; future cross-runtime improvements must be justified by genuine operational needs and qualified outcomes.

The model provides cognition. The harness provides interaction and native execution. Jack provides deterministic control.

**Probabilistic cognition may propose, but deterministic software must dispose.**

## References and provenance

- Original owner-provided *Jack Orchestration: Multi-Lane Deterministic Governance and Inter-Agent Coordination*, v1.0, December 25, 2026. This revision preserves its useful external dispatch, heterogeneous cognition and inter-lane continuity concepts while correcting unsupported security, performance, memory, control and qualification claims.
- [Jack Building Philosophy v1.2](../../JACK_BUILDING_PHILOSOPHY.md), especially §§4–8 and §6.2.
- [Omni v1.7](../Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md), role isolation, task continuity, evidence, security, Dynamic Reasoning and native ownership.
- [Current Runtime Architecture](../CURRENT_RUNTIME_ARCHITECTURE.md), [Current Security Status](../../CURRENT_SECURITY_STATUS.md), [Cognition and Context](../COGNITION_AND_CONTEXT.md), [Evidence Retirement](../EVIDENCE_RETIREMENT.md), [Dynamic Reasoning](../DYNAMIC_REASONING.md).
- [Canonical Orchestration Gateway v2 Technical Specification](../Orchestration/ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md), [Orchestrator Instructions](../Orchestration/ORCHESTRATOR_INSTRUCTIONS.md), [historical September 12 acceptance](../Orchestration/Historical/ORCHESTRATION_GATEWAY_V2_ACCEPTANCE_REPORT_2026-09-12.md), [Pi integration guide](../../Pi/README.md).
- [Lane launcher](../../start-lane.ps1), [managed harness connection source](../../jack_agent_connections.py), [reference worker bridge](../../Pi/pi-control-bridge.ts), [multi-endpoint lane test source](../../tests/test_multi_endpoint_lanes.py). Source/test presence is not a new executed qualification result.
- [Endless Context v2.0](Jack_Endless_Context_Whitepaper_v2.0.md) and [Endless Context Backup v1.1 (EC-0)](Jack_Endless_Context_Backup_Whitepaper_v1.1.md), future companion proposals.

**Document control:** The current normative Gateway v2 contract remains under Documentation/Orchestration. This paper is an independent future architectural proposal. It does not amend the Building Philosophy, Omni or Version 1 roadmap, and asserts no newly implemented or qualified capability.

## December 30, 2026 — Durable autonomous work and interoperable control

**Owner-directed future refinement, not an active release gate.** Extend the already described external coordinator and Gateway v2 lifecycle only where actual caller workflows require it. A schedule/event is a source of an authenticated task, not a new kind of cognitive authority. The initiating scheduler owns the occurrence, user-approved scope, due-time policy and missed-run behavior. Jack is not a calendar, webhook automation suite or generic scheduler; it accepts a qualified task through the established admission boundary and owns its cognitive task lifecycle. A human, harness, operating-system scheduler, or other authorized client may initiate normal work without a live chat window.

Use existing task, run, epoch, lane and session identities. A repeated trigger delivery or uncertain submission needs correlation to an already admitted occurrence and reconciliation with actual owned state before new work can execute. Do not assume exactly-once physical effects from an event ID, heartbeat, transport acknowledgement or time-based lease. A disconnected interface is not cancellation; cancellation requests are scoped to actual owned work and settlement must be established by the responsible executor. Preserve completed siblings, accepted artifacts, source-linked results and unknown-effect disposition. On restart recover only what has an authenticated valid continuation and available authority; otherwise expose the actual blocked or uncertain state without replaying completed effects. Respect revoked authority and operator-defined missed or overlapping occurrence behavior. No automatic catch-up storm, global lock, or distributed transaction engine is required.

External agent interoperability should use thin, independently qualified adapters with authenticated endpoint identity, capabilities, permitted destinations, run correlation, readiness, result retrieval, and supported cancellation/settlement. An inference-only connection is not an execution-control connection. A provider's native event/receipt contract remains authoritative for what it actually owns; normalize only enough to display and correlate meaningful state. Reuse existing Gateway v2 status/event semantics, replay windows, evidence and recovery where applicable. Expose compact progress and resource observations to authorized callers without logging private prompts, credentials, or unrelated session data. UI, schedule and notification state belong to the initiating application; physical process and file effects belong to the actual executor. Do not claim universal remote execution or shared isolation from interoperability alone.

Qualification should cover a direct unattended submission, transport reconnect and event replay, duplicate trigger handling, missed occurrences, revocation, partial failure and verified settlement through an actual supported executor. A scheduled workflow adds no inference while idle. The native cognitive selection and resource-aware coordination refinements are in the [Orchestrator whitepaper §10](Jack_Orchestrator_Whitepaper_v1.0.md#10-future-operational-composition--december-30-2026). No current Gateway route, cognitive contract, or implementation qualification changes by this note.
