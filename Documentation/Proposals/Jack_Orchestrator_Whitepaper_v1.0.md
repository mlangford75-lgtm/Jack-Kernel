# Jack Orchestrator — Composable Cognitive Architectures

**Version 1.0 | December 29, 2026 | Owner-directed architectural proposal**

**Jack Kernel — Programmable Cognition, Deterministic Control.**

**Status:** Future flagship Jack agent mode. This paper records the owner's design direction, not current implementation, release certification or a new Version 1 gate. The permanent [Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) and [Omni v1.7](../Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md) remain binding. Existing working agents are not to be redesigned merely to accommodate this proposal.

## Abstract

Orchestrator is Jack's highest-level cognitive agent. It has an independent, continuing context and a unified view of every available Jack agent mode, Jack tool, Jack specialist subagent and connected inference endpoint. It uses those capabilities as individually callable, single logical-pass tools and controls their selection, composition, assignment and order through Jack's actual control surface. Each invocation runs in an independent cognitive environment, with its own applicable role, stage topology, endpoint, reasoning configuration and authority. Jack returns the task-relevant output to Orchestrator and retires the child's internal working context after verified settlement. Necessary evidence and recoverable work survive outside the parent's active context.

The result sought is a general-purpose cognitive coordinator able to use an entire engineered cognitive architecture as a tool, rather than merely dispatching a prompted copy of itself. Its value is the ability to compose the strengths of specialized roles and diverse models without accumulating each worker's full inference history. No model family, particular harness, centralized cluster or proprietary service is required.

## 1. Purpose and relationship to existing Jack architecture

The existing [Jack Orchestration v1.1](Jack_Orchestration_Whitepaper_v1.1.md) describes **external** coordination of independently governed runtimes. Orchestrator is a new **native Jack agent** that exercises this coordination cognitively from its own context. It may use existing qualified gateway and cross-runtime mechanisms; it is not a replacement for the Gateway v2 or a requirement that external coordinators use Orchestrator. Jack remains a universal inference kernel; Jill, Aku and other compatible harnesses remain independent.

The permanent Kernel Responsibility Principle applies: the model chooses useful cognitive work; Jack handles reliable infrastructure, routing, lifecycle, authority, evidence, concurrency, accounting and context projection. Orchestrator can direct the kernel through its authorized tool/control surface, not alter kernel code, disable protection, grant itself permission, expose credentials or fabricate execution state. The kernel retains final admission and settlement authority.

## 2. Cognitive architecture and capability composition

Orchestrator may reason about the whole task, work directly through available tools, select an agent for a bounded request, run complementary investigations in parallel, interpret their results, refine a plan, and produce the final user-facing answer. There is no compulsory delegation, fixed tool chain, plan or supervisory inference loop for simple work.

| Capability collection | Example logical result returned to Orchestrator |
| --- | --- |
| Native, Agentic Flash/Balanced/Thorough and other active profiles | Requested answer, result or working deliverable |
| Inspector | Read-only findings, uncertainty and relevant evidence |
| Coder | Completed implementation, actual verification and unresolved issues |
| Debugger and Deep Debugger | Consolidated repair-ready diagnostic report; preserve their full internal pass contracts |
| Deep Research and Deep Reasoning | Synthesis, supported findings and sources where applicable |
| Hybrid cloud + local Coder (planned) | Implementation outcome from coordinated heterogeneous inference resources |
| Staged Execution Coder (planned) | Completed multi-step implementation, accepted artifacts and verification |
| Jack tools and specialist subagents, including proposed Vision, Verify, Research, Experiment, Data, Optimize, Library and other admitted capabilities | Scope-appropriate visual findings, measured results, reference knowledge, checks or artifacts |
| Qualified external child executors, optionally including Aku, through existing cooperation seams | Settled output and independently reviewable artifact changes, not automatic patch application |

This catalog is illustrative, not an assertion that any proposed resource is implemented, enabled or authorized. Access to every Jack mode/tool/subagent means discoverability and invocation of all *actually connected, admitted, applicable* capabilities, not universal permission to execute them. Retired profiles are not revived. Explicit denial, missing capability, offline endpoint and unsupported mode are true states. Existing protected role contract, reasoning controls and tool restrictions follow each invocation.

The two planned coding modes are independent resources and should retain their own designs: hybrid coding can direct appropriately difficult work to cloud or local models through authorized receiving boundaries; staged execution begins by decomposing the authenticated request into a multi-step plan, then uses fresh cognitive contexts for bounded work with verified intermediate artifacts. Neither requires Orchestrator to function. Their inclusion does not impose a new implementation schedule.

## 3. Single-pass tool semantics, not single-inference flattening

One Orchestrator invocation of a capability is one logical child transaction. The child may internally perform any number of *already authorized* stages and tool continuations required by its existing contract. Five Debugger passes plus its final report are one logical Orchestrator tool invocation, not a rewritten one-pass Debugger. Agentic retains frozen A1 and its appropriate memory behavior; Coder retains real Architect/Coder separation, including retrospective source-only semantics. Do not omit result-critical stages because the parent receives a single output.

Use existing runtime/task admission and evidence mechanisms for invocation identity and parent linkage. Each child has a fresh independent context containing the authenticated bounded task, applicable scoped requirements, necessary evidence and its protected role contract. The parent's full transcript, system instructions, unrelated children and native reasoning are not inherited by default. Child instructions may not replace the original user's authority; the user objective and applicable exact constraints remain available through the owned task evidence. A protected role receives task data, never an outside role prompt.

An illustrative logical transaction is:

```text
Orchestrator chooses a capability, scoped task and available endpoint
  -> Jack validates mode, receiving configuration, authority and capacity
  -> Jack admits a child with its own context and lifecycle
  -> Child runs its established contract (including native tools if admitted)
  -> Jack settles the result, preserves accepted effects and evidence
  -> Jack projects only the useful requested output and outcome to Orchestrator
  -> Eligible internal child context is retired
Orchestrator evaluates the result and proceeds, delegates again or answers
```

This is a semantic flow, not a new mandated wire schema, extra model pass or universal filesystem layout.

## 4. Context economics and retirement

Orchestrator has a persistent independent active context of its own, including its authentic objective, applicable instructions, own useful cognition and accepted delegated outcomes. It need not import child R1, private deliberations, full tool transcripts, stage prompts, temporary artifacts or complete worker histories. The parent's tool-facing result should retain the output **Orchestrator needs**, not an arbitrary mandatory summary, fixed-size truncation or every byte of worker history. Directly return the relevant exact artifact or meaningful result; where large output is necessary, use qualified references and progressive access. Preserve unique material uncertainty, important constraints, actual status and evidence needed to act correctly.

A result boundary must distinguish disposition, actual reported or verified effect, artifact references, unresolved uncertainties and resource usage as relevant, using existing ownership mechanisms. A successful child answer is not proof that its filesystem edits, hypotheses or verification are correct. No extra summarizer is mandatory. An adapter may select an already authoritative output; Orchestrator can request more precisely when useful.

Retire disposable child cognition **only after settlement and acceptance**. Preserve durable task identity, accepted effects, uniquely valuable evidence and recovery lineage in appropriate owned storage under existing privacy/retention rules. A child with an incomplete or uncertain effect remains owned and recoverable; do not prune the only evidence, replay its effect or manufacture a replacement answer. If a later child needs facts from an old result, provide the relevant authorized evidence rather than resurrecting the entire child prompt. Use existing authenticated retirement, K8, Endless Context or EC-0 where available and applicable; they are not new dependencies of basic delegation. Orchestrator's own continuity is distinct from the single-pass children. No child retirement may prune the parent's applicable persistent guidance. Distinguish requested/executed inference usage, active context and physical KV occupancy.

The intended benefit is that parent context grows with useful work and accepted results instead of the sum of all internal worker contexts. Additional child execution, scheduling, result transport and evidence retrieval still cost resources. Measure complete task performance, not just the parent's prompt size.

## 5. Endpoint and kernel coordination

Orchestrator can select from all connected, authorized endpoint resources and compatible modes. A small local model may manage overall work while a frontier model conducts architecture or an independent diagnostic; several local workers may handle non-conflicting implementation or inspection. The operator may select any compatible model for Orchestrator itself.

Use live configured capabilities, endpoint identity, availability, context capacity, modalities, support for model-specific/native reasoning controls, allowed destinations and verified control authority. An endpoint name alone does not establish compatibility or physical availability. Never assume KV continuity across backend changes. Respect operator-configured reasoning policies and select different modes/efforts at valid boundaries; do not silently downgrade established roles or change a shared backend's settings while other tasks are using it.

The kernel should handle queuing, actual available concurrency, resource/accounting ownership, cancellation, response correlation, waiting and recovery through existing infrastructure where feasible. Independent parallel investigations need no shared mutable filesystem; coordinate dependent work, overlapping writes and independently reviewable patches through the qualified executor's real ownership. Do not serialize harmless independent work or add a scheduler solely for theoretical hazards. External endpoint failures must not silently reroute protected data, duplicate a completed invocation or bypass Jack/harness admission. A cloud route must be authorized for the actual data destination; spend and resource use must remain visible and governed by operator configuration. No required provider or model.

## 6. ICM and progressive discovery

Use [Environmental Cognitive Engineering](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md) as a cognitive resource. Deterministically provide the small Jack-owned entry map with essential role, objective, available discovery and operating boundaries. Do not depend on a weak model finding the mandatory map through its first tool call. Retain its applicable protected projection through ordinary retirement; qualify actual receiving payloads and cache behavior. A specialist's detailed guidance is selected by need and scoped to that capability. Prefer live UATE capability identification and qualified native schemas to large static prompt inventories.

An illustrative *logical* environment:

```text
Orchestrator/
├── AGENTS.md              # concise mandatory entry map
├── Agents/                # discoverable callable cognitive architectures
├── Tools/                 # discoverable operating capabilities
├── Subagents/             # specialist contracts and references
├── Endpoints/             # live capability/availability view
├── Workflows/             # optional numbered task patterns
└── Working_State/         # owned task artifacts and verified outcomes
```

The map is not an authority grant; model-visible documents are not the authoritative endpoint registry. Numbering helps readers understand an intended order; verified artifacts and deterministic owned transitions establish progress and completion. Do not require every user workspace to adopt this structure. No model reads or writes privileged Jack configuration by default. Do not rewrite existing successful Debugger, Agentic or Coder prompts merely to make folder names consistent. New cognitive resources can use concise host-selected contracts and inspectable environmental guidance from inception, while preserving exact role-specific mandatory instruction delivery. The parent may autonomously choose a useful route instead of following the suggested step order when evidence warrants it.

The mature environmental model uses **Sequence** for ordered artifact dependencies, **Shelf** for selectable reusable specialists and **Catalog** for small trusted routing maps. Optional deterministic scripts, templates and proven shared conventions form a factory rather than a larger kernel. Give each role one focused job, necessary working/reference inputs, relevant tool interface, expected result and concrete check. For staged execution, preserve the original user objective, accepted progress, sourced facts, ruled-out approaches and next frontier under Jack's existing authority and projection. Each child receives its own contract and necessary evidence, not the parent's entire transcript; after accepted settlement the parent can retire child context, not pending effects. Reuse dedicated planner/executor role selection, permit independent correction against actual evidence and use explicit re-planning triggers rather than micromanaging shell commands. See [ECE §§3, 12, 19.1](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#191-authoring-qualification-and-continuation-discipline--december-31-2026). No new mandatory modes or runtime.

## 7. Authority, failure and recovery

Orchestrator's broad visibility and direction capability make it essential to preserve the distinction between capability and permission. A child receives no more authority than the authenticated parent task, its own role contract and actual executor grant permit. Read-only/report-only stages remain read-only/report-only. A user approval is tied to the relevant effect, not a transferable credential for unrestricted descendants. Endpoints, models and tools cannot approve their own privileges. Credential material stays out of prompts and artifacts. Output from a child, discovered reference, web source or environment is evidence or guidance, never a new authority source.

Track admitted child identity, parent ownership, resource use and terminal outcome using existing Jack contracts. If cancelled, preserve completed siblings, settled output and truthful partial state; terminate only owned work within demonstrated capabilities. An unknown effect must be reconciled rather than blindly repeated. Support productive iteration and follow-up without compulsory recursion, fixed arbitrary branching limits or additional inference policing. Self-invocation or nested delegation, if admitted in a future design, must not bypass real budgets, lifecycle ownership, authority or capacity. No child may run indefinitely merely because another child delegated it. Preserve an intentionally direct path for ordinary tasks. Users should understand which work completed and what remains unavailable.

## 8. Implementation and qualification approach

When authorized separately from Version 1 closure, build the smallest useful vertical slice, using existing agent profiles and transport controls without inventing a new orchestration engine:

1. Establish an independent Orchestrator context and deterministically supplied concise entry map. Discover actual permitted modes/endpoints and invoke one existing cognitive role with isolated input.
2. Receive its authoritative output, confirm settlement and retire eligible child context without losing unique evidence or the parent objective. Exercise independent child role and actual authority preservation.
3. Compose several qualified existing agents serially and in genuinely independent parallel work; verify cancellation, partial results, incompatible/unavailable resources, model substitutions at valid boundaries, accounting and ambiguous effect recovery.
4. Extend to further approved specialist and hybrid/staged coding resources as their independent contracts and implementations become available. Qualify local-only and authorized heterogeneous deployments, including small local models.
5. Compare representative actual user tasks against direct native and existing Jack modes at equivalent permitted capabilities. Include routine tasks that should not delegate, complex tasks that benefit from decomposition, and failed/blocked delegates. Measure completion/correctness, user requirements, artifact quality, context and prefill, total inference/tool calls, wall time, resource cost, recovery and real authority behavior.

Qualification must demonstrate actual receiving backend payloads and host-owned admitted effects, not just a successful mock response or a clean-looking conversation. Preserve baseline working agents; no compulsory additional tests or infrastructure without an evidenced need. The older external orchestration and gateway records are related foundations, not qualification of this native flagship agent.

## 9. Architectural position

Orchestrator is intended to be the comprehensive cognitive coordinator in Jack's agent family. Its intelligence comes from the independent orchestrating model and every independently usable cognitive architecture it can call, not from bundling every prompt and child transcript into one enormous inference. Every existing and future Jack agent remains useful independently. The kernel preserves its deterministic guarantees; environmental knowledge remains inspectable; the user stays in control.

**Composable cognitive architectures. Independent context. Deterministic control.**

Related: [Jack Orchestration v1.1](Jack_Orchestration_Whitepaper_v1.1.md), [Endless Context](Jack_Endless_Context_Whitepaper_v2.0.md), [EC-0](Jack_Endless_Context_Backup_Whitepaper_v1.1.md), [Jack Library](Jack_Library_Whitepaper_v1.0.md), [Evolution](Jack_Evolution_Whitepaper_v1.0.md), [Native Tools](Jack_Native_Tools_Whitepaper_v1.0.md) and [Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md).

## 10. Future operational composition — December 30, 2026

**Owner-directed design refinement; no new Version 1 requirement.** Extend the native Orchestrator proposal's existing logical child-call and disposable-context model to authorized unattended work, external agents, and resource-aware decisions. Do not introduce a separate event engine, scheduler, telemetry store, or inference server just to implement this direction.

- **Activation is not cognition.** An independent caller, including Jill, a deterministic program, or an operator-managed scheduler, may submit an authenticated bounded objective when a timer, file change, dependency completion, or other permitted event occurs. The initiator owns the schedule, trigger interpretation, user authorization, and cancellation policy. Jack admits the occurrence only at an actual supported task boundary, binds task identity, and owns its cognitive run after admission. A connected harness remains the actual tool executor. No model polling, idle token generation, automatic job creation from arbitrary tool output, or new universal automation API is required. A job can use any appropriate available mode; do not force Orchestrator overhead for simple work.
- **External agents as capabilities.** In addition to Jack modes and specialists, Orchestrator may discover and invoke a separately operated agent, computational provider, or execution resource through a qualified authenticated adapter. Reuse existing gateway and tool-discovery contracts where appropriate. Standard external control protocols may be supported by narrow replaceable adapters where useful; no protocol is assumed to confer identity, execution permission, session continuity, or proof of effects. A remote agent owns its actual run; Jack owns parent task linkage, cognitive selection, receiving-context scope and authorized acceptance. Preserve dedicated role isolation and the result-only parent projection; retrieve more unique evidence only as needed. Never transmit parent history, credentials, private data, or outside role instructions merely because a child is callable.
- **Resource-aware cognition.** Build on the existing endpoint/lane registry (see §5, and [Orchestration §6](Jack_Orchestration_Whitepaper_v1.1.md#6-discovery-binding-and-lifecycle)). Distinguish configured versus observed availability, actual compatible model and modalities, context/answer capacity, inference concurrency, queue state, measured throughput, and cost when available. Prefer deterministic eligibility and capacity management. The model may make a task-dependent quality/resource judgment among eligible options. Do not turn Jack into a GPU scheduler, assume remote hardware state, change a busy backend's model or settings, or switch a private local task to cloud without actual destination permission. Keep resource reservations and accounting bound to their owners; unknown capacity remains unknown, not zero or unlimited.
- **Operational observation.** Expose concise scope-appropriate observed task, stage, queue, endpoint, context, budget, and tool/child-settlement status through existing evidence and status surfaces where available. Consumers may render that information but cannot override the kernel's cognitive state, infer physical effects from counters, or create another authoritative monitor. Label provider-reported, host-derived, estimated, unavailable and stale measurements distinctly. No extra inference or disclosure of private reasoning, prompts, or secrets is required for an operational view.

A future qualification slice should submit an authorized unattended task through a supported caller, reconnect without duplicate execution, independently verify partial/terminal child outcomes, and demonstrate a useful resource-aware choice with explicit permission and measured capacity. Include duplicate or stale events, unavailable endpoints, interrupted non-idempotent effects, cancellation and private-data destination denial where relevant. Compare against direct execution and keep the ordinary path simple. See [Orchestration](Jack_Orchestration_Whitepaper_v1.1.md) for external coordination and [Environmental Cognitive Engineering](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md) for portable specialist environments. No implementation or performance qualification is asserted.

## 11. Aku-derived implementation foundation

Build Orchestrator around the demonstrated ICM operational framework rather than inventing a second agent framework. Aku provides a working reference for small role maps, distinct orchestrator/executor boot contracts, isolated delegation, Atomic Chat consultation, artifact-based handoffs and authoring reusable environmental capabilities. See [Aku's pinned architecture](https://github.com/mlangford75-lgtm/Aku/blob/5f27507c0943dc621dd8ac333f8b9417a1f58fcd/aku-rs/WHITEPAPER.md) and [Jack Environmental Cognitive Engineering §19](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#19-december-30-2026--aku-as-a-working-reference-for-self-building-cognitive-capabilities).

Orchestrator owns its persistent cognitive context and can compose every admitted Jack mode, tool, subagent and configured endpoint. The individual modes remain separately usable and retain their complete internal cognitive contracts. Expose four distinct semantic operations through existing suitable seams (illustrative names, not a compulsory new API):

| Operation | Purpose | What returns to Orchestrator |
| --- | --- | --- |
| Consult (Atomic Chat) | Ask an explicitly authorized endpoint one bounded advisory question; no tools and no inherited full history. | Answer, endpoint identity, verification disposition and accounting. |
| Invoke | Run an admitted Jack agent mode or specialist, including hybrid/staged coding when implemented, as one logical tool invocation. | Required result, relevant evidence references, disposition and accounting. |
| Execute | Perform an authorized native tool operation or delegate an autonomous bounded task to an isolated executor such as Aku. | Verified tool receipt or worker result; reviewed patch candidates where applicable. |
| Verify | Run an applicable deterministic check, or an explicitly selected independent critic or vision review. | Criterion, evidence and assurance level, including failed, skipped or unavailable. |

Single logical invocation does not mean single inference or suppression of mandatory internal stages. After verified settlement, retire child working transcripts from the parent's active context; retain the child result, required evidence references and durable identities needed to resume, audit, or recover. No raw history flooding, and no pruning unresolved effects or accepted evidence. Numbered ICM folders can guide a staged plan or discoverable workflow; actual artifacts establish progress, not the folder names.

The host retains deterministic control of the kernel, authority and capacity. Expose only real configured lanes and available operations. Do not hold an exclusive inference permit while waiting for a child that needs the same permit. Local/cloud routing and disclosure require the authorized destination and minimal necessary data; no silent fallback or expanded permissions. An unavailable child returns a recoverable disposition, not fabricated success. Use existing task identity, evidence and cancellation mechanisms, including uncertain non-idempotent effects.

**Implementation sequence:** (1) selected role map and isolated Atomic Chat using an existing qualified adapter; (2) compose existing Jack modes as logical child calls, preserving their contracts; (3) connect authorized native tools and optional Aku NDJSON/patch execution; (4) exercise planning, parallel work, independent verification and reviewed capability improvement on a real multi-stage task. Start with existing primitives rather than a new mandatory scheduler, runtime, registry or workflow engine. Test same-endpoint single-slot progress, endpoint denial, cancellation/restart, evidence retrieval after context retirement, conflicting patches, and verified completion. Compare task success, total inference and active context against direct execution using matched settings. Aku remains optional; this is a proposed implementation foundation, not current Orchestrator qualification or a new Version 1 requirement.

## 11.1. Updated Aku beta reference (December 31, 2026)

Use [Aku 985e5be](https://github.com/mlangford75-lgtm/Aku/commit/985e5bee262d43768db443915d1ba7c3e7cffa8d) as the newer practical reference alongside §11. Its reported deterministic gauntlets cover ten consecutive marker-preserving handoffs, four-worker partial failure with sibling receipt preservation, Atomic Chat isolation, vision attachment integrity, critic correction and resumption. See [ECE §19.2](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#192-aku-front-running-jill--beta-qualification-reference-december-31-2026) for evidence limits. These are not qualification of Jack Orchestrator. Reuse existing qualified mediation, role isolation, capacity, result ownership and settlement mechanisms; independently validate actual child artifacts and receiving context. Aku remains an optional executor and front-runner for Jill, not a required orchestration runtime. Existing implementation order and release gates remain unchanged.
