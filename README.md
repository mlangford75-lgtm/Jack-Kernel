<p align="center"><img src="assets/jack-logo.webp" alt="Jack logo" width="132"></p>
<h1 align="center">Jack Kernel</h1>
<p align="center"><strong>Programmable Cognition, Deterministic Control</strong></p>

**An independent inference kernel providing shared deterministic services to AI applications and agent harnesses.**

Jack operates between the harness and the inference backend, governing how probabilistic cognition becomes operational action.

Jack provides programmable cognitive architecture, authenticated task continuity, Agentic Memory, context management, adaptive operational recovery and deterministic authority enforcement without replacing the underlying model or harness.

Its security architecture is complementary by design. Jack governs mediated model proposals while the harness retains native execution, approvals and sandboxing, and the operating system retains process and filesystem enforcement.

**The model provides cognition. The harness provides interaction and native execution. Jack provides deterministic control.**

Probabilistic cognition may propose, but deterministic software must dispose.

[Qualification and engineering evidence](QUALIFICATION.md) · [Current technical facts](FACTS.md)

**Current Main development version:** v0.5.0-dev.1 · **Last published package:** v0.1.1

[Current Architecture and Technical Facts](FACTS.md) · [AI discovery index](llms.txt) · [Getting Started](GETTING_STARTED.md) · [Documentation](Documentation/README.md) · [Agents](Agents/README.md) · [Harness Launcher](Harness_Launcher/README.md) · [Compatibility](Documentation/COMPATIBILITY.md) · [Release Status](Documentation/RELEASE_STATUS.md) · [Building Philosophy](JACK_BUILDING_PHILOSOPHY.md) · [Governing Build Documents](Documentation/Governing-Build-Documents/README.md)

## Intelligence Ownership and Operational Independence

Jack's model-independent cognitive infrastructure is intended to preserve useful local intelligence across model and provider changes, without requiring a particular harness.

The Jack Project's long-term vision spans consumer workstations and laboratories that retain a qualified local model and infrastructure for years. Jack, Jill, Aku and the planned FauxNet knowledge service remain independent while supporting optional shared local inference and knowledge resources. Frontier APIs are optional extensions. Complete disconnected operation and shared deployment remain qualification objectives, not blanket implementation claims.

[Shared architectural declaration](INTELLIGENCE_OWNERSHIP.md)

## Future architecture and research whitepapers

**Jack's long-term research direction is a model-independent inference kernel for local and frontier AI:** adaptable cognitive effort, persistent task continuity, distributed intelligence, governed specialized resources, and deterministic operational resilience. These complementary proposals extend the [Kernel Responsibility Principle](JACK_BUILDING_PHILOSOPHY.md#62-kernel-responsibility-principle): models provide cognition; reliable software maintains the infrastructure that makes cognition useful.

[**Read the complete Future Architecture and Research Whitepapers index**](Documentation/Proposals/README.md). The following are proposed future upgrades, not released capabilities or Version 1 requirements.

- **Distributed intelligence and multi-model coordination:** [Jack Orchestration](Documentation/Proposals/Jack_Orchestration_Whitepaper_v1.1.md) — external coordination of independently governed runtimes and adaptive cognitive effort.
- **Persistent AI memory and long-running context:** [Endless Context](Documentation/Proposals/Jack_Endless_Context_Whitepaper_v2.0.md) and [Endless Context Backup (EC-0)](Documentation/Proposals/Jack_Endless_Context_Backup_Whitepaper_v1.1.md) — selective historical retrieval and governed fallback compaction.
- **Offline search and verified reusable knowledge:** [The Disposable Library — Jack Library](Documentation/Proposals/Jack_Library_Whitepaper_v1.0.md) — model-independent search and fetch, scoped verified procedures, offline reference snapshots and disposable lookup context.
- **Governed AI self-improvement:** [Jack Evolution](Documentation/Proposals/Jack_Evolution_Whitepaper_v1.0.md) — frontier-assisted local-model experiments, independent evaluation and owner-governed improvement.
- **Universal capability integration:** [Jack Native Tools](Documentation/Proposals/Jack_Native_Tools_Whitepaper_v1.0.md) — qualified deterministic computational and media resources.
- **Specialized cognitive resources:** [Jack Vision](Documentation/Proposals/Jack_Vision_Whitepaper_v1.0.md), [Jack Verify](Documentation/Proposals/Jack_Verify_Whitepaper_v1.md), [Jack Research](Documentation/Proposals/Jack_Research_Whitepaper_v1.md), [Jack Experiment](Documentation/Proposals/Jack_Experiment_Whitepaper_v1.md) — visual interpretation, independent verification, investigation and empirical work.
- **Deterministic computational resources:** [Jack Data](Documentation/Proposals/Jack_Data_Whitepaper_v1.md) and [Jack Optimize](Documentation/Proposals/Jack_Optimize_Whitepaper_v1.md) — data analysis and constraint solving.
- **Operational resilience:** [Jack Recycle Bin](Documentation/Proposals/Jack_Recycle_Bin_Whitepaper_v1.3.md) — transparent, recoverable file operations at supported boundaries.

Related deferred designs: [Jack Organizer](Documentation/Jack_Kernel_Organizer_Whitepaper_v1.0.md) (non-destructive filesystem organization) and [Environmental Cognitive Engineering](Documentation/Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md) (task-relevant environments and on-demand tool documentation). See the [current technical facts](FACTS.md), [active Version 1 roadmap](Documentation/Governing-Build-Documents/Roadmap_To_Open_Source_Version_1.0.md) and [qualification evidence](QUALIFICATION.md) for present implementation and release status.

## Architecture

![Jack Kernel architecture](assets/architecture.svg)

The harness owns its workflow and native execution; the model supplies probabilistic cognition; Jack governs cognitive stages, reasoning and sampling controls, context, evidence, represented tool release, answer and commit authority, runtime identity and security.

![Linux Kernel and Jack Kernel — shared architectural principle](assets/kernel-comparison.svg)

The analogy is host-authoritative mediation, not equivalent OS privilege. Deterministic control does not make model output deterministic.

| Core capability | Purpose |
| --- | --- |
| **Programmable cognition** | Native reasoning controls, staged investigation, independent implementation and cognitive memory. |
| **Context management** | Authenticated history projection, useful evidence retention and retirement of historical native reasoning. |
| **Deterministic security** | Host-owned authority, pre-release screening, consequence enforcement and integrity. |
| **Adaptive Corrective Guidance** | Evidence-driven, role-aware feedback after actual failures or unchanged returns; no additional supervisory inference. |
| **Operational resilience** | Bounded tool recovery, same-task continuation and preservation of legitimate work. |
| **Universal integration** | Independent harnesses and compatible backends without rewriting third-party harnesses. |
| **Orchestration** | Optional authenticated supervisor-to-Pi-worker control, separate from inference. |

[Runtime architecture](Documentation/CURRENT_RUNTIME_ARCHITECTURE.md) · [Cognition and context](Documentation/COGNITION_AND_CONTEXT.md) · [Orchestration](Documentation/Orchestration/README.md)

## Adaptive Corrective Guidance — make mistakes recoverable

**Jack is designed to make the same model and agent more capable in practice, not to require an infallible model.**

A tool error is not necessarily a task failure. When an action fails, the model often has to infer what went wrong and how to proceed from an ambiguous tool response. Jack's **Adaptive Corrective Guidance (ACG)** adds concise, evidence-driven feedback at the existing inference continuation boundary. Rather than relying exclusively on a static system prompt to anticipate every possible mistake, Jack can respond to the problem that actually occurred.

```mermaid
flowchart LR
    A["Model proposes action"] --> B["Jack validates authority"]
    B --> C["Harness executes authorized tool"]
    C --> D["Jack binds reported outcome"]
    D --> E{"Corrective guidance warranted?"}
    E -->|Yes| F["Jack Kernel Message"]
    E -->|No| G["Continue with evidence"]
    F --> H["Model adapts and continues"]
    G --> H
    H --> A
```

For example, a directory-read failure can prompt Jack to identify available listing or search tools; a failed edit can prompt verification of the current file before another attempt. These are targeted recovery opportunities, not new task instructions. Jack preserves successful sibling operations, distinguishes failed from unknown effects, and leaves the next authorized action to the model.

- **Adaptive, not merely static prompting:** guidance reflects the observed outcome, active cognitive stage and actual callable tool catalog.
- **Model-independent by design:** the recovery path does not require native thinking or a particular model family.
- **No additional supervisory inference:** deterministic classification and guidance operate within the normal tool/continuation cycle. Guidance consumes context tokens; total efficiency remains a measured outcome.
- **Proportional assistance:** independent recovery remains possible; legitimate repeated inspection is not automatically a failure. Genuine security denials remain binding.

**The objective is not zero tool errors. It is fewer recoverable errors becoming task failures, without sacrificing useful work or legitimate authority.**

ACG is implemented on the v0.5.0-dev.1 Main development line. Shared recovery behavior and the Pi inspection-catalog extension have repository-verifiable automated evidence. The operator's matched thinking-off/thinking-on experiments with a quantized local model provide a promising live lead: backend request captures reportedly show context-specific Jack messages followed by changed tool choices or arguments. The private captures and runner have not been independently reviewed or published; this is not a causal benchmark, a guarantee of recovery, or final cross-harness qualification.

[How ACG works, examples and evidence](Documentation/ADAPTIVE_CORRECTIVE_GUIDANCE.md) · [Universal Jack Kernel Message](Documentation/UNIVERSAL_KERNEL_MESSAGE.md)

## Agents

Cognition programs are independent of the selected harness. The **3 — Agents** menu selects the applicable program on Main.

| Program | Purpose | Status |
| --- | --- | --- |
| **Native Reasoning** | Nine Native settings: `off`, `on`, `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`; effective controls depend on backend capabilities. | Main |
| **Agentic** | Task execution and frozen answer, followed by working memory. Flash, Balanced and Thorough. Translated is retired. | Main |
| **Inspector** | Read-only investigation, research and analysis with deterministic authority and corrective guidance. Flash, Balanced and Thorough. | [Main](Documentation/INSPECTOR.md) |
| **Coder** | Read-only Architect designs; Coder independently implements, verifies and answers. | Main |
| **Coder-Hybrid (Local+Cloud)** | Planned local/cloud Architect option. | Coming Soon; not selectable on Main |
| **Debugger / Deep** | Multi-pass, report-only forensic investigation and repair specifications. | Main |

![Simple FIFO versus Jack-managed Agentic context](assets/agentic-context.svg)

Agentic's memory stage has no tool or answer authority. Flash uses a deterministic host commit instead of a second inference. Coder retains independent implementation and verification authority. Inspector inherits Agentic cognition while restricting local mutation; it is not a weaker model or blanket ban on research tools.

[Agent profiles](Agents/README.md) · [Cognition and context](Documentation/COGNITION_AND_CONTEXT.md) · [Debugger demonstrations](Documentation/Historical-Build-Record/Demonstrations/Debugging/)

## Harness Launcher

**4 — Harness Launcher** connects independently installed harnesses. Windows launches the harness in a separate PowerShell console. Select None for server-only operation.

| Harness | Integration status |
| --- | --- |
| [Pi](Pi/README.md) | Portable provider, live context synchronization and authenticated worker bridge; scoped Windows qualification. |
| [Codex CLI](Codex/README.md) | Stock CLI inference via Responses; native execution, sandbox and approvals remain Codex-owned. |
| Codex Desktop | Not independently qualified. |
| OpenCode | Development target; qualification outstanding. |
| JanAI Desktop / CLI | Development target; qualification outstanding. |
| Odysseus (PewDiePie harness) | Development target; qualification outstanding. |
| AnythingLLM | Scoped server-only compatibility evidence; see the R13 register for stock v1.16.1 results and remaining qualification. |

Jack connects to LM Studio, Ollama, Jan, llama.cpp and compatible custom endpoints, subject to actual server/model capabilities. Jan as a server is distinct from JanAI as a harness.

[Harness Launcher](Harness_Launcher/README.md) · [Compatibility](Documentation/COMPATIBILITY.md)

## Deterministic security

![Jack Kernel deterministic security — 16 key protections explained in plain English](assets/security/security-protections.svg)

[Full-size infographic](assets/security/security-protections.svg) · [Security protections](docs/security/SECURITY_PROTECTIONS.md) · [Security Center](docs/security/SECURITY_CENTER_GUIDE.md) · [Current Security Status](CURRENT_SECURITY_STATUS.md)

Core protections are mandatory at secured startup. Workspace Lock is optional; restricted roots remain protected. Jack distinguishes ordinary operational failures and stochastic model errors from established security violations. Containment is proportionate and preserves independently valid work.

Jack is not a universal OS sandbox, shell-effects oracle or proof of physical execution. Native executor control is claimed only within verified integration boundaries.

## Getting started

On Windows, install Python (recommended runtime and CI pin 3.14.11), start a compatible backend with a loaded model, and install the desired harness independently if needed.

```powershell
git clone https://github.com/mlangford75-lgtm/Jack-Kernel.git
cd Jack-Kernel
.\start.bat
```

1. **2 — Model Selection:** select the backend and model.
2. **3 — Agents:** select the cognition program.
3. **4 — Harness Launcher:** select the harness and workspace, or None.
4. **1 — Start Kernel.**

Preferred inference endpoint: `http://127.0.0.1:8001/v1` · Virtual model: `jack-kernel`. Verify the actual bound endpoint when port fallback is enabled.

[Quick start](GETTING_STARTED.md) · [Operation Guide](Documentation/OPERATION_GUIDE.md) · [Troubleshooting](Documentation/TROUBLESHOOTING.md)

## Building philosophy and governing build documents

**Real security, not dogma. Preserve useful work. Remain universal.** The permanent [Jack Building Philosophy](JACK_BUILDING_PHILOSOPHY.md) governs every contribution and is never retired with a build program. The [Governing Build Documents](Documentation/Governing-Build-Documents/README.md) contain the current owner-approved engineering plans, including the active [Omni v1.7 governing program](Documentation/Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md), including the approved Universal Adaptive Tool Exposure requirement (implementation and qualification vary by integration) and retained prior obligations. Completed plans move to the historical record after formal closure; they are not released-feature claims.

## Qualification and development

For more recent candidate-specific evidence, including December 23 CI (1,548 passing tests at `97bb556b`) and December 24 operator-reported automated and stock-harness results, see [Technical Facts](FACTS.md#qualification-evidence) and the [R13 register](Documentation/Governing-Build-Documents/Omni_R13_Failure_Path_Register.md). The checkpoints below are historical evidence, not a claim of current combined acceptance.

The retained Main regression suite was qualified in [PR #187](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/187): **1,089 passed, 0 failed** (61.16 seconds, Windows), with six specialized workflows passing. The rationalized suite is not identical coverage to the historical suite. [CI evidence](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/48002152023).

The v0.5 development program (current runtime: v0.5.0-dev.1) combines [Inspector](Documentation/INSPECTOR.md), [Dynamic Reasoning](Documentation/DYNAMIC_REASONING.md), [Adaptive Corrective Guidance (ACG)](Documentation/ADAPTIVE_CORRECTIVE_GUIDANCE.md), [authenticated completed-turn evidence retirement](Documentation/EVIDENCE_RETIREMENT.md) and cross-harness resilience. These have different implementation and qualification states. The qualified development baseline was promoted to Main on December 15, 2026; the milestone is not final Omni qualification or a published v0.5 package. Versioned checkpoint [a0408d5a](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a0408d5af32524ea3ef1d85089563b69e54f3ee9) (v0.5.0-dev.1): all six workflows passed: [Main CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789222), [Omni deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789245), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789314), [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789179), [agent connections](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789277), and [native path portability](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789237). The Omni deterministic job reported **1,401 passed, zero failures, two warnings, 92.43 s**. Native-path qualification passed including macOS. This is the pinned repository-verifiable automated evidence, not comprehensive live qualification. Private campaign figures are not published as reproducible results. [Integration PR #188](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/188) · [Release Status](Documentation/RELEASE_STATUS.md).

## Documentation and license

[Documentation index](Documentation/README.md) · [Security reporting](SECURITY.md) · [Historical build record](Documentation/Historical-Build-Record/README.md)

Source is available under the [PolyForm Noncommercial License 1.0.0](LICENSE). Commercial use requires a [separate written license](COMMERCIAL_LICENSE.md). [Notice](NOTICE).

## Architectural responsibility boundaries

```mermaid
flowchart TD
    H["AI application / agent harness<br/>Interaction, native tools, execution, approvals"]
    J["Jack Kernel<br/>Shared deterministic services<br/>Cognition orchestration, authority, memory, context, continuity, recovery"]
    M["Model / inference backend<br/>Probabilistic cognition and generation"]
    O["Operating system<br/>Process and filesystem enforcement"]
    H <-->|Inference requests and responses| J
    J <-->|Controlled inference| M
    H -->|Native execution| O
```

Native approvals and sandboxing remain harness-owned where supported. OS protections remain independently enforced. Jack governs mediated proposals, not every possible native execution path.
