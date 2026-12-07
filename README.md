# Jack Kernel — Programmable Cognition, Deterministic Control

**v0.1.1**

**Probabilistic cognition may propose, but deterministic software must dispose.**

A universal inference kernel for staged reasoning, context management, tool authority and deterministic security. Programmable Cognition, Deterministic Control.

Jack Kernel is a local-first, host-authoritative inference mediation and control runtime that sits between an application or agent and an OpenAI-compatible model backend.

Jack is **not the agent and not the LLM**. The agent chooses the task and workflow. The model supplies probabilistic cognition. Jack owns deterministic boundaries around that cognition: stage topology, reasoning and sampling controls, tool exposure, context projection, answer and commit authority, retention, evidence handling, runtime identity, consequence disposition and security controls.

Agentic, Coder and Debugger are reference cognition programs built on the Kernel. They demonstrate what Jack can express; they are not the product boundary.

| Area | Guide |
| --- | --- |
| Installation and operation | [Getting Started](GETTING_STARTED.md) |
| Agents | [Agentic, Coder, Coder-Hybrid(Local+Cloud), Debugger](Agents/README.md) |
| Harness Launcher | [Pi and Codex CLI](Harness_Launcher/README.md) |
| Security | [Security Center](docs/security/SECURITY_CENTER_GUIDE.md) · [Current Security Status](CURRENT_SECURITY_STATUS.md) |
| Architecture and research | [Documentation](Documentation/README.md) |

Coder-Hybrid (Local+Cloud) is a planned Architect profile, displayed as Coming Soon in the launcher; it is not currently selectable.

## Architecture at a glance

```text
Application / Agent / Harness
            |
            v
       Jack Kernel
            |
            v
OpenAI-compatible model backend
```

![Jack Kernel architecture](assets/architecture.svg)

![Linux Kernel and Jack Kernel — shared architectural principle](assets/kernel-comparison.svg)

The comparison is about mediation and host authority, not equivalent OS privilege. Jack's deterministic controls do not make model-generated cognition deterministic.

Jack mediates inference through its OpenAI-compatible API, including Responses compatibility. It can also mediate an optional supervisory control plane through Orchestration Gateway v2:

```text
Supervisor
   |
   v
Jack Kernel /jack/orchestration
   |
   v
Private authenticated worker bridge
   |
   v
Primary Pi / privileged worker
   |
   v
Jack Kernel /v1
   |
   v
Configured model backend
```

A cloud-model supervisor can retain its native cloud cognition and use Jack for worker control. A local-model supervisor can use Jack for both local cognition and worker control. Runtime and lane IDs are logical identities; ports and sockets are transport locators. See the [Orchestration Gateway specification](Documentation/Orchestration/ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md).

## Agents and programmable cognition

Jack's cognition programs are independent of the connected harness. The **3 — Agents** menu provides both direct native reasoning controls and structured cognition programs.

### Native reasoning

| Selection | Behavior |
| --- | --- |
| Off | Direct inference, native thinking off |
| Low | Disabled |
| Medium | Direct native Medium reasoning |
| X-High | Direct native X-High reasoning (default) |

### Agentic

Agentic separates substantive reasoning and execution from long-horizon working-memory distillation. Stage 1 reasons, uses authorized tools and produces the exact user-facing answer, frozen by the host. Stage 2 has no tool or answer authority.

| Profile | Stage 1 thinking | Stage 2 |
| --- | --- | --- |
| Flash | Off | Deterministic host commit; no second model inference |
| Balanced (default) | On | Thinking-off memory inference |
| Thorough | On | Thinking-on memory inference |
| Translated | On, plus translation extension | Thinking-on memory inference |

The current retrospective receives a source-only projection of Stage-1 reasoning and authenticated tool evidence. Canonical user request and frozen answer ownership remain host-controlled; neither is replayed as a new task into the memory request. Stage 2 uses its own dedicated instructions, cannot execute tools or revise the completed answer, and does not inherit prior native Stage-2 reasoning. The host projects authenticated working knowledge into later turns, preserving consequential evidence and retiring redundant cognition.

![Simple FIFO versus Jack-managed Agentic context](assets/agentic-context.svg)

Historical native reasoning is retired from the active projection. Caller-replayed tool calls and results are preserved in original order, without a Jack-imposed count, character or token cap in this compaction path. The backend still has finite context, and model-authored memory is not a guarantee of perfect recall.

Tool-result continuations use host-owned checkpoints rather than caller-selected stage identifiers. Recovery preserves valid completed work, subject to the active evidence and authority boundaries. A tool result is evidence of a reported outcome, not independent proof of an external effect.

See [Agentic](Agents/Agentic/README.md) and the [current runtime architecture](Documentation/CURRENT_RUNTIME_ARCHITECTURE.md).

### Coder

Coder separates architectural design from implementation. Architect is a non-executing specification agent with authorized read-only inspection (read, ls, find/glob, grep). It preserves the user's requirements, investigates the actual workspace and develops an actionable plan. It cannot modify files, execute shell commands or deliver the final answer.

Coder independently evaluates that plan, chooses authorized tools, implements, verifies and answers. Architect's guidance is fallible working knowledge, not new authority or proof of execution. The shared prompts require functional verification, not merely successful parsing or execution, and encourage task-appropriate craftsmanship without invented restrictions.

| Architect profile | Architect thinking | Coder thinking | Stage 2 memory thinking |
| --- | --- | --- | --- |
| Flash (default) | Off | On | Off |
| Balanced | On | On | Off |
| Thorough | On, X-High instruction | On | On |
| Hybrid (Local+Cloud) | Coming Soon | — | — |

The current launcher labels Coder experimental for Qwen 3.6–4.0. Hybrid is planned, not a qualified local/cloud implementation. See [Coder](Agents/Coder/README.md) and the [shared prompt refinement](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/186).

### Debugger

Debugger and Debugger (Deep) are separate report-only forensic review programs. They use user-guided intake and a five-pass fresh-context audit, with Medium and X-High reasoning respectively. Their purpose is defect investigation and a repair specification rather than automatic modification of the codebase.

The original [Debugger demonstrations](Documentation/Historical-Build-Record/Demonstrations/Debugging/) are retained, including full logs, Medium and Deep reports and rendered examples. These are evidence of the tested configurations, not a claim of fresh qualification for the latest release.

## Harness Launcher

**4 — Harness Launcher** connects independently installed harnesses to Jack. Select the harness, then the workspace, then start Jack. On Windows the harness runs in a separate PowerShell console. Select None for server-only operation.

| Harness | Integration |
| --- | --- |
| Pi | Portable inference provider, live context synchronization and authenticated worker-control bridge |
| Codex CLI | Opt-in inference through Jack's Responses API using stock Codex |
| Codex Desktop | Not qualified as a Jack integration |

Codex retains native execution, sandbox and approval authority. Native executor admission and operation-level child-process cancellation are not qualified. Jack does not require changes to the stock Codex codebase. See [Harness Launcher](Harness_Launcher/README.md), [Pi](Pi/README.md) and [Codex CLI](Codex/README.md).

## What Jack owns

Jack's host-authoritative boundary includes, where applicable:

- Caller request reconstruction and hidden-authority stripping.
- Virtual caller-facing model identity versus actual backend identity.
- Mode and stage topology; stage-specific reasoning and sampling controls.
- Tool exposure, represented tool-call validation and release authority.
- Context preparation, authenticated evidence and long-horizon state projection.
- Answer and commit authority; retention and recovery of useful work.
- Runtime and lane identity; supervisor-to-worker orchestration mediation.
- Deterministic security outcomes, consequence disposition and authority recording.
- Selected credential, source, executable-code and policy integrity protection.

Observability is not authority, evidence is not authority, a port is not identity, cancellation is not settlement, and represented targets are not necessarily resolved host objects.

## Deterministic security

![Jack Kernel deterministic security — 16 key protections explained in plain English](assets/security/security-protections.svg)

[Full-size security infographic](assets/security/security-protections.svg) · [Plain-English security guide](docs/security/SECURITY_PROTECTIONS.md)

Jack's secured startup composes the following host-owned controls:

| Subsystem | Responsibility |
| --- | --- |
| StreamingIRQ and Canary | Pre-release quarantine and deterministic matching of protected values |
| Restricted Paths / Workspace Lock | Represented-target authorization; optional workspace restriction |
| Consequence Gate | Narrowest justified containment of established violations |
| Authority Ledger | Process-local recording of authoritative decisions |
| Credential Isolation and DLP | Protection of known registered credentials at defined boundaries |
| Source Drift Protection | Exact protected-source measurement and withdrawal of invalid source authority |
| Runtime Code Integrity | Selected executable-binding, dependency and release integrity |
| Policy Integrity | Selected static/dynamic policy identity and authority transitions |
| Diagnostic Privacy | Selected diagnostic and telemetry-release protections |

Core protections are required at secured startup. Workspace Lock is optional; the factory restricted roots remain protected. Adaptive StreamingIRQ is the recommended default, distinct from explicit Standard 25%. Quarantine is sized from effective match thresholds.

Security is not a reason to discard legitimate work. Jack distinguishes operational faults, uncertain evidence and model mistakes from confirmed security violations. Containment should be proportionate to the established violation, preserving independent valid work and evidence.

Jack is not a universal operating-system sandbox, filesystem-object attestation layer, shell-effects oracle or proof that every represented consequence was physically realized. It does not claim arbitrary privileged same-process tamper resistance, comprehensive native executor containment or universal privacy enforcement.

Select **K — Security Center** to configure operator policy. See [Security Center](docs/security/SECURITY_CENTER_GUIDE.md), [StreamingIRQ sensitivity](docs/security/STREAMING_IRQ_SENSITIVITY.md) and [Current Security Status](CURRENT_SECURITY_STATUS.md).

## Install and run

The pinned Windows qualification baseline is Python 3.14.6. Independent Pi bridge tests additionally use Node.js 24.16.0.

From a fresh Windows clone, with a compatible model backend available:

```powershell
.\setup.bat
.\run-tests.bat
.\start.bat
```

Alternatively, run `start.bat` directly to bootstrap a fresh repository-local environment. The scripts use that environment, including isolated subprocess tests.

1. **2 — Model Selection:** choose the backend and loaded model.
2. **3 — Agents:** choose the cognition program or native reasoning level.
3. **4 — Harness Launcher:** choose a harness and workspace, or None for server-only operation.
4. **1 — Start Kernel.**

Preferred Jack inference endpoint: `http://127.0.0.1:8001/v1`. Virtual model: `jack-kernel`.

LM Studio's default backend is `http://127.0.0.1:1234/v1`. Jack also supports Ollama, Jan, llama.cpp and custom compatible endpoints. Port 8000 remains available for a custom backend. Jack can use an available loopback port if fallback is enabled; verify the actual listener and runtime identity rather than assuming a fixed port.

Multiple independently identified Jack instances are supported; a per-instance concurrency limit is not a shared GPU scheduler. See [Getting Started](GETTING_STARTED.md) for configuration, runtime lanes, optional orchestration and the scoped POSIX source entrypoint.

## Current qualification

- [PR #183](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/183) — security remediation, agent reliability, CPU optimization and portable Pi; operator-reported 1,039/1,039 targeted security tests and ten live security domains.
- [PR #184](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/184) — stock Codex CLI inference integration, Harness Launcher and automatic Canary quarantine sizing. Final Windows CI reported **2,605 passed / 105 inherited failures**, compared with **2,333 passed / 105 failed** on preceding Main, with zero new failing identities. CI is not fully green.
- [PR #186](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/186) — shared Architect and Coder prompt refinements, preserving the X-High instructions and deterministic mechanisms. No new live model-quality qualification claimed.

The [December 7 integration milestone](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/codex-cli-integration-validated-2026-12-07) is scoped qualification, not independent security certification. The last formally frozen security-phase checkpoint remains [Phase 8](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/security-layer-phase8-validated-2026-10-06); later selected enforcement is implemented. Exact evidence, limitations and historical checkpoints are in [Current Security Status](CURRENT_SECURITY_STATUS.md).

## Documentation and license

[Documentation](Documentation/README.md) · [Agents](Agents/README.md) · [Harness Launcher](Harness_Launcher/README.md) · [Security evidence](docs/security/README.md) · [Historical papers](Documentation/Historical-Build-Record/README.md)

[License](LICENSE) · [Commercial licensing](COMMERCIAL_LICENSE.md) · [Notice](NOTICE)
