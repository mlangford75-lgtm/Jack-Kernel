# Jack Experiment — Governed Disposable Empirical Investigation

**Whitepaper Version 1 | December 23, 2026 | Future-upgrade proposal**

**Programmable Cognition, Deterministic Control.**

**Status:** Design and experimental qualification proposal. No implementation, measured improvement, benchmark result or production adoption is claimed. This is not an addition to the current mandatory Omni completion program. Publication of this paper is not implementation or release authorization.

The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) and [current governing build documents](../Governing-Build-Documents/README.md) remain binding. The [Jack Native Tools proposal](Jack_Native_Tools_Whitepaper_v1.0.md), [Jack Vision proposal](Jack_Vision_Whitepaper_v1.0.md) and [Endless Context proposal](Jack_Endless_Context_Whitepaper_v2.0.md) provide related design foundations, not mandatory new dependencies.

## Abstract

Models frequently face questions that are better resolved through a small observation than through additional speculative reasoning: whether an algorithm satisfies an invariant, a proposed state transition is possible, an API actually behaves as described, or a visual layout renders as expected. Jack Experiment proposes an optional tool for bounded empirical investigation using actual authorized computational and harness capabilities. It returns observations and reproducible evidence rather than promoting throwaway work into the project. The objective is to reduce avoidable uncertainty and rework, not create another general-purpose executor or autonomous laboratory.

## 1. Problem, purpose and scope

Proportionate prevention may be cheaper than discovering a flaw after implementation. A model can sometimes already settle the question by calling a calculator, inspecting existing source or using an authorized workspace tool. That is the preferred path where sufficient. A dedicated experiment becomes relevant only when a concrete unresolved question warrants an isolated observation, comparison or proof-of-concept.

Example uses: compare two mathematical methods against a known fixture; measure a small algorithm on controlled inputs; examine a state transition through a self-contained prototype; locally render a visual behavior through qualified providers; check a version-specific API with an authorized test fixture. A failed experiment may still establish useful facts. A passing experiment can establish only the observed conditions, not universal correctness or production readiness.

This is not an agent profile, automated code-implementation stage, passive monitoring system, general shell endpoint, training environment, unbounded sandbox or replacement for existing native tools. Do not require the caller to prototype every task, create a branch on each call, modify the main workspace, or perform experimental inference merely because an operation is available. Coding, debugging, review and qualification retain their existing ownership.

## 2. Architectural placement and roles

| Role | Responsibility |
| --- | --- |
| User/operator | Authorize relevant experiment capability, actual executor/scratch scope, data, resource policy and optional cognitive receiver. |
| Caller | Formulate the unresolved question, evaluate observations and decide next authorized action. |
| Jack | Admit a qualified request, bind it to existing task/stage/authority, mediate execution and optional isolated inference, account for operations and publish evidence. |
| Harness or qualified provider | Run approved experiment operations in the actual authorized execution environment; create outputs only within admitted scope. |
| Optional experimental receiver | Interpret or propose appropriate bounded probes within the scoped capability; no independent execution or mutation authority is granted. |

Reuse Jack's existing native-tool, executor, task, isolation, recovery, evidence and accounting mechanisms. If an existing harness scratch directory is sufficient, use it rather than adding a separate execution subsystem. An experiment is disposable in its temporary workspace and cognitive context; it is not necessarily a new OS process or fresh model server. Its useful accepted evidence can remain independently recoverable according to actual retention authority.

## 3. Familiar tool contract

Illustrative operation: `experiment(question, inputs?, method?, expected_observation?)`. The caller identifies the empirical question and relevant admissible inputs. Optional method describes a proposed test, simulation, comparison or probe and a criterion where one is known. It is not an arbitrary executable string interpreted by the kernel. The host checks the actual provider's qualified schema and authority, including whether the required action is read-only or mutating and whether the executing environment can support it. Providers expose supported operations; a caller may use existing authorized native tools directly instead of routing through Experiment. No fictitious tool or capability.

Return the observed result, relevant input/fixture identity, actual method and setting, outcome, measurement, uncertainty and material limitations. An authorized artifact reference or compact reproducibility record should lead to exact retained inputs/results when available. Keep detailed logs and administrative receipts host-owned rather than repeatedly putting them into the calling model's prompt.

## 4. Small, meaningful experiments

A question should determine what is observed. Illustrative pattern:

1. State the actual uncertainty and the relevant expected observation, if known.
2. Select a smallest useful, authorized probe. Use exact computation or existing observations if sufficient.
3. Execute through the actual provider and collect the reported effect and verified evidence.
4. Compare with criteria or alternatives; preserve ambiguous or negative results.
5. Return observations, limitations and authorized evidence references to the caller.

This is a design pattern, not a mandatory workflow gate. A simple mathematical experiment can be a single deterministic operation. Exploratory comparisons without a predetermined oracle may still be useful when clearly labeled; they must not be confused with a successful test. Control variables and record the real conditions when comparing methods; measurement precision depends on actual environment and instrumentation. Never create a meaningless mock solely to satisfy an experiment template.

Example: a model suspects an orbital simulation collides at certain phases. A qualified numerical provider evaluates the chosen trajectory on stated inputs and reports the observed minimum separation and conditions. Those samples may disprove a non-collision assumption, but do not prove all-time non-collision unless an appropriate mathematical argument or validated bound exists. The experiment does not rewrite the simulation. The caller decides what change, if any, to make.

## 5. Scratch ownership and real execution boundaries

A temporary directory alone is not a security boundary. Do not trust the name of a scratch path, shell flags, model assurance or script comments as containment. Identify the actual executor, ownership, permissions and relevant filesystem/process/network boundaries. Use a qualified executor or native provider that actually enforces the admitted scope; restrict data transfer, secrets and network effects as policy requires. Resolve input references in the correct workspace, and use authorized copies or read-only references when needed. Do not silently disable sandboxing, request elevated access to make a probe pass, install dependencies or run arbitrary user/model code in a privileged kernel process.

The initial design favors pure computation and narrowly supported probe providers, plus existing legitimate harness operations under their real admission policies. Scratch mutation, process execution, network access and writing outputs are separate possible effects, none implicitly granted by requesting an experiment. Read-only roles can use pure/read-only qualified operations without mutation; they cannot obtain scratch-write, process or project mutation permission contrary to their actual role. Inspector, Architect and Debugger retain their applicable constraints; tools-off memory stages cannot invoke Experiment. Mutating experiment capabilities are available only to appropriate authorized task-performing stages. Do not allow this tool to become a workaround for unavailable execution authority.

Temporary artifacts have explicit host ownership. Clean up only experiment-owned paths/effects through qualified authorized operations when the lifecycle permits. A deletion is an effect, not automatic proof of successful cleanup. Preserve accepted evidence and useful authorized artifacts where needed; never delete user files or completed work because it appears temporary. The actual project is unchanged unless the caller later explicitly performs a separate authorized implementation. No automatic merge, promotion, application of patches or publication.

## 6. Reasoning depth, measurement and recovery

Deterministic experiments do not need model inference. If an experiment needs interpretation or candidate probes, an operator-selected **Experiment Reasoning** profile can allocate optional bounded cognitive passes in an isolated context, independently of the caller's settings. As with Jack Vision, pass count and method are separate research questions. A deeper profile does not expand execution authority or reset resource accounting. Native backend reasoning choices are separately qualified. Do not impose a fixed number of probes or redundant inference where evidence already answers the question. No automatic chain of recursively spawned agents or experiments.

Distinguish an executed probe's completion, supported observations, unknown effects, and inference about the original task. If an executor rejects an argument, the operation may have failed before launch; do not invent an exit code or claim it ran. On cancellation or provider failure preserve established results. Reuse ACG for actual obstacles; do not rerun a completed effect to obtain a replacement response. If useful evidence is only partial, report it with the applicable unknowns. A separate attempt requires appropriate authority and budget continuity.

## 7. Evidence and continuity

The receipt should bind the task, actual provider/executor and admitted scope, probe inputs or authorized references, method/version/settings, actual attempts and outcomes, accountable usage, outputs and cleanup/retention disposition. Reuse existing host-owned ownership, evidence and receipt infrastructure rather than a parallel ledger. For reproducibility, identify effective environment and seeds/fixtures where relevant. A hash cannot replace unavailable source bytes; a result must not imply repeatability when its dependencies or exact inputs are missing.

Model-facing evidence is concise and relevant. No experimental transcript, giant stdout, internal reasoning or repeated administrative markers by default. The caller retains final answer and implementation authority. Agentic and Coder Stage 2 continue to distill only their existing current-turn reasoning source. Preserve K8 and exact recall contracts, Native parameter ownership and context behavior. A successful discovery may become a candidate for offline [Jack Library](Jack_Library_Whitepaper_v1.0.md) admission through independent verification, not automatic permanent self-modification.

## 8. Distinction from related Jack Tools

| Tool | Function |
| --- | --- |
| Native Tools | Qualified computational or artifact operations. |
| Jack Vision | Visual examination of an authorized image. |
| Jack Verify | Independent evaluation of artifacts or available evidence against the real task. |
| Jack Experiment | Produce new authorized empirical observations to answer a bounded uncertainty. |
| [Jack Research](Jack_Research_Whitepaper_v1.md) / [Jack Library](Jack_Library_Whitepaper_v1.0.md) | Investigate source knowledge or retrieve established knowledge. |
| Debugger | Report-only diagnosis of discovered friction. |

Experiment can use qualified computational or visual providers where justified, but does not require the entire family to be implemented. A verifier can evaluate an existing experiment result; it does not automatically dispatch execution. A Debugger report may recommend an authorized probe for later investigation, but does not gain mutation or general command authority. These distinctions are semantic, not permission to build a new orchestration framework.

## 9. Experimental qualification

First test the simplest existing scratch and computation capability on actual observed model difficulties. Compare (A) ordinary caller reasoning/tools, (B) an isolated deterministic probe where appropriate, and (C) optional isolated cognitive interpretation where justified. Matched tasks should include cases that need no experiment. An independent oracle or labeled observation evaluates the result. Measure downstream task correctness, first-attempt completion, uncertainty reduction, rework, false conclusions, generated tokens, aggregate latency and resource cost. Test known limits such as finite sampling, timing variability and non-reproducible inputs.

Verify actual executor scope, canary integrity, read-only restrictions, absence of project writes or unauthorized network effects, cross-task isolation, cancellation and safe cleanup; include unavailable providers, failed and unknown outcomes without destructive replay. Qualify real installed harnesses and providers. No test count, simulated sandbox or passing fixture proves unrelated capability. Evidence must show incremental benefit over existing mechanisms before adoption, and the tool is deferred if no separate capability is justified.

## 10. Conclusion

Jack Experiment would give a model a controlled way to replace speculation with relevant observation when ordinary work encounters a real uncertainty. Its defining elements are the question's scope, authentic result, preserved evidence and real executor boundaries, not a large workflow prompt. The proposal is exploratory; no current build dependency or measured result is asserted.

### Design input

[AI Hero's prototype skill](https://www.aihero.dev/skills-prototype) illustrates answering a narrowly scoped design question with disposable code while retaining the evidence. Jack Experiment generalizes that principle to authorized empirical investigation and independent task continuity. It does not install that skill, prescribe Git branches, or add an execution supervisor.
