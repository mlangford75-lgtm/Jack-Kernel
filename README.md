# Jack Kernel — Programmable Cognition, Deterministic Control

**Probabilistic cognition may propose, but deterministic software must dispose.**

Jack is a local-first, programmable inference control layer between a harness and a compatible model backend. It governs reasoning, context, evidence, represented tool release and deterministic security independently of the model's judgment.

![Jack Kernel architecture](assets/architecture.svg)

## Get started

Install Python and start your model backend. From the repository root on Windows:

```powershell
.\start.bat
```

Jack prepares its repository-local environment on first launch. In the splash screen, select **2 — Model Selection**, **3 — Agents**, **4 — Harness Launcher** (harness, then workspace), and **1 — Start Kernel**. Use None for server-only operation. The preferred listener is `127.0.0.1:8001`; verify its actual bound endpoint.

| Area | Guide |
| --- | --- |
| Installation and operation | [Getting Started](GETTING_STARTED.md) |
| Agents | [Off, Medium, X-High, Agentic, Coder and Debugger](Agents/README.md) (Low disabled) |
| Harness Launcher | [Pi and Codex CLI](Harness_Launcher/README.md) |
| Security | [Security Center](docs/security/SECURITY_CENTER_GUIDE.md) · [Current Security Status](CURRENT_SECURITY_STATUS.md) |
| Architecture and research | [Documentation](Documentation/README.md) |

## Core architecture

- **Agents:** native reasoning, Agentic working-memory profiles, experimental Architect/Coder delegation, and report-only Debugger modes. X-High is the default. See [Agents and reasoning](Documentation/CURRENT_RUNTIME_ARCHITECTURE.md#agent-selections-option-3).
- **Harness Launcher:** stock Pi and Codex CLI, installed independently. Codex retains its native sandbox, approval and execution authority; native executor admission and Desktop integration remain unqualified.
- **Security:** host-owned StreamingIRQ, Canary, path policy, consequence and authority controls, credential isolation, source/code/policy integrity and diagnostic privacy. Jack preserves independent useful work and distinguishes operational faults from established violations. It does not claim universal OS containment.

## Current release

[December 7, 2026 integration milestone](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/codex-cli-integration-validated-2026-12-07) · [PR #183](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/183) security/performance · [PR #184](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/184) harness integration · [PR #186](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/186) Coder prompt refinements.

PR #184 reported **2,605 passed / 105 inherited failures**, with no new failing identities in the final Windows comparison. CI is not fully green. Qualification is scoped; subsequent Coder prompt quality awaits operator testing. See [Current Security Status](CURRENT_SECURITY_STATUS.md) for evidence, frozen checkpoints and explicit limits.

Historical papers and diagrams remain in the [documentation archive](Documentation/README.md). Root implementation paths are deliberately preserved; the navigation folders are documentation, not a second runtime.

[License](LICENSE) · [Commercial licensing](COMMERCIAL_LICENSE.md) · [Notice](NOTICE)
