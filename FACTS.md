# Jack Kernel — Current Architecture and Technical Facts

Reviewed December 25, 2026. Project: [mlangford75-lgtm/Jack-Kernel](https://github.com/mlangford75-lgtm/Jack-Kernel). This overview describes the development architecture, not a claim of final Version 1 qualification. The published package and development source are distinct.

## What Jack Kernel is

**An independent inference kernel providing shared deterministic services to AI applications and agent harnesses.**

Jack operates between the harness and the inference backend, governing how probabilistic cognition becomes operational action.

Jack provides programmable cognitive architecture, authenticated task continuity, Agentic Memory, context management, adaptive operational recovery and deterministic authority enforcement without replacing the underlying model or harness.

Its security architecture is complementary by design. Jack governs mediated model proposals while the harness retains native execution, approvals and sandboxing, and the operating system retains process and filesystem enforcement.

**The model provides cognition. The harness provides interaction and native execution. Jack provides deterministic control.**

Probabilistic cognition may propose, but deterministic software must dispose.

## Implementation, development and future architecture

| Lifecycle | Source of record |
| --- | --- |
| Published package and Main development capabilities | [Release status](Documentation/RELEASE_STATUS.md), this document and [qualification evidence](QUALIFICATION.md); implementation does not imply completed qualification. |
| Active Version 1 obligations | [Governing Build Documents](Documentation/Governing-Build-Documents/README.md) and [Version 1 roadmap](Documentation/Governing-Build-Documents/Roadmap_To_Open_Source_Version_1.0.md). |
| Proposed future research and upgrades | [Future Architecture and Research Whitepapers](Documentation/Proposals/README.md). Distributed multi-runtime cognition, persistent AI memory and virtual context, governed compaction, universal capability integration, specialized cognitive and computational resources, filesystem recoverability, [offline search and verified reusable knowledge (The Disposable Library)](Documentation/Proposals/Jack_Library_Whitepaper_v1.0.md), and [governed continuous and recursive self-improvement (Jack Evolution)](Documentation/Proposals/Jack_Evolution_Whitepaper_v1.0.md) are future designs. The existing optional supervisor-to-Pi Gateway v2 is distinct from proposed distributed orchestration extensions. |
| Related deferred designs | [Organizer](Documentation/Jack_Kernel_Organizer_Whitepaper_v1.0.md) and [Environmental Cognitive Engineering](Documentation/Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md). Neither is authorized for immediate production implementation by publication. |

Future papers do not create new Version 1 release obligations. Read their status and capability constraints individually; do not infer implementation or measured benefits from a proposed design. Record the exact current Main commit for reviews and disclose stale or unavailable sources.

## Architectural ownership

The model provides cognition; the harness provides interaction and native execution; Jack provides deterministic control over mediated requests, cognitive stages, context, evidence, represented tool release and commit authority. Jack is model-independent by design. Shared deterministic services reduce reliance on probabilistic cognition for operational infrastructure without requiring each harness to implement those services independently. Harness approvals and sandboxing remain harness-owned where supported; OS permissions and process isolation remain independently enforced. OpenAI-compatible HTTP is an integration mechanism, not the entirety of the architecture. Jack is not an operating-system kernel or a universal OS sandbox. Native executor control is limited to verified integration boundaries. See [runtime architecture](Documentation/CURRENT_RUNTIME_ARCHITECTURE.md) and [security status](CURRENT_SECURITY_STATUS.md).

## Programmable cognition

Jack supports direct native reasoning and dedicated Agentic, Inspector, Coder and Debugger programs. Jack resolves supported Native reasoning equivalents using loaded-model capability metadata on applicable backends while retaining its engineered stage settings; see [reasoning-control qualification](QUALIFICATION.md#reasoning-control-qualification-december-27-2026). Agentic separates task execution and frozen answers from retrospective working memory. Flash uses a deterministic host commit; Balanced and Thorough use dedicated memory inference. Inspector retains Agentic cognition with read-only local authority. Coder separates read-only architectural investigation from independent implementation, verification and final answer ownership. Debugger is report-only forensic investigation. Coder-Hybrid remains a development target. See [cognition and context](Documentation/COGNITION_AND_CONTEXT.md) and [agent documentation](Agents/README.md); older profile lists may reflect historical configurations.

## Memory and context

Agentic Memory distills current-turn native reasoning only; Coder memory uses Coder-Coder native reasoning only. The memory stage has no tool or answer authority. Jack preserves the frozen answer even when memory fails. Authenticated history projection, cache management and eligible completed-turn evidence retirement reduce redundant context while retaining canonical evidence and recoverability. Ineligible or uncertain evidence remains protected. Flash retirement is lossless. Finite backend context and imperfect model recall remain real limitations. See [evidence retirement](Documentation/EVIDENCE_RETIREMENT.md) and [Dynamic Reasoning](Documentation/DYNAMIC_REASONING.md), whose native continuation qualification remains open.

## Adaptive Corrective Guidance and tool exposure

Jack classifies reported tool outcomes and provides proportional, stage-aware corrective guidance at existing inference boundaries, without additional supervisory inference. Successful sibling operations are preserved; security denials remain binding. Universal Adaptive Tool Exposure (UATE) is the active program for core-first tool exposure, native tool catalogs and reliable discovery, preserving actual harness authority. Implementation and qualification vary by integration. See [ACG](Documentation/ADAPTIVE_CORRECTIVE_GUIDANCE.md) and [Omni v1.7](Documentation/Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md).

## Task continuity and recovery

Jack owns authenticated task progress, evidence and authority rather than binding them permanently to a model. Compatible receiving models are intended to continue at valid inference boundaries with preserved evidence and accounting. Recovery distinguishes reported outcomes from independently observed effects and avoids blindly repeating ambiguous or completed operations. Live cross-model handoff and remaining stock native settlement boundaries still require qualification. See [R13 failure-path register](Documentation/Governing-Build-Documents/Omni_R13_Failure_Path_Register.md).

## Compatibility and limitations

Pi and Codex CLI have scoped integration evidence. AnythingLLM has recorded stock Agentic Balanced and native inspection compatibility work. OpenCode, JanAI CLI/Desktop and Odysseus/PewDiePie remain development and qualification targets; Codex Desktop is not independently qualified. LM Studio, Ollama, Jan, llama.cpp and compatible custom endpoints are connection options, subject to actual backend capabilities. Windows is the principal live qualification environment. API compatibility alone does not prove native execution control, unlimited context or universal model support. See [compatibility](Documentation/COMPATIBILITY.md).

## Qualification evidence

[Qualification and engineering evidence](QUALIFICATION.md) indexes pinned executable tests, automated workflows and scoped operator-reported results with their reproducibility limits.

The [December 23 candidate CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296099998) recorded 1,548 passing tests at 97bb556b; macOS native portability was cancelled and Audit 4 skipped. The [R13 register](Documentation/Governing-Build-Documents/Omni_R13_Failure_Path_Register.md) records subsequent operator-reported December 24 results, including 1,561 passing automated tests, stock AnythingLLM v1.16.1 three-turn recall with qwythos-9b-v2, and six native Codex CLI cases at 2012b24. These are scoped results on recorded candidates, not independent reproduction or final release acceptance. See [release status](Documentation/RELEASE_STATUS.md) for pinned evidence and outstanding obligations.

## Historical distinctions and release status

The earlier [jack repository](https://github.com/mlangford75-lgtm/jack) is a separate project; its security mechanisms and feature descriptions should not be attributed to Jack Kernel without current source evidence. Historical Deep Research/TAS, Deep Reasoning, Ultra, Agentic Translated and Coder One-Shot Max are not current development targets for revival. Shared dependencies may remain active. Historical announcements describe their own checkpoints, not current capabilities. The active [Omni program](Documentation/Governing-Build-Documents/README.md) retains incorporated technical obligations. Jack Kernel is source-available under [PolyForm Noncommercial](LICENSE); Version 1 open-source release is planned, not yet claimed. [Release status](Documentation/RELEASE_STATUS.md) distinguishes published packages from development baselines.
