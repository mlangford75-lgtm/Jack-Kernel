# Jack Kernel — The Harness for the Harness

**v0.1.1 · [December 7, 2026 integration milestone](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/codex-cli-integration-validated-2026-12-07)**

**Probabilistic cognition may propose, but deterministic software must dispose.**

Jack Kernel is a local-first, host-authoritative inference mediation and control runtime. It sits between an agent or harness and an OpenAI-compatible model backend, adding deterministic reasoning, tool, context, evidence, runtime identity and security controls. Jack is neither the agent nor the model.

![Current Jack Kernel architecture](assets/architecture.svg)

The earlier [Pi orchestration diagrams](assets/orchestration/README.md) illustrate a specific historical deployment, not the full product.

## Start here

- [Getting Started](GETTING_STARTED.md) — installation, settings and operation.
- [Current Security Status](CURRENT_SECURITY_STATUS.md) — active controls, release evidence and explicit limits.
- [Harness Launcher](Harness_Launcher/README.md) — Pi, Codex CLI and future harness integrations.
- [Agents](Agents/README.md) — Jack's reasoning and cognitive programs, profiles and authority boundaries.
- [Security Center guide](docs/security/SECURITY_CENTER_GUIDE.md) — configure with **K** in the launcher.
- [Documentation](Documentation/README.md) — current architecture, research and historical records.

### Run on Windows

Install Python and start a compatible model backend. From a fresh checkout:

```powershell
.\start.bat
```

On the first launch, Jack provisions its repository-local Python environment. Use `setup.bat` to prepare or repair that environment and `run-tests.bat` to run regressions. The validated Windows CI baseline is Python 3.14.6; Pi bridge testing additionally uses Node.js 24.16.0.

In the launcher, select **2 — Model Selection**, **3 — Agents**, **4 — Harness Launcher** (choose Pi or Codex CLI, then an existing workspace), and **1 — Start Kernel**. Select None in Harness Launcher for server-only use. Stock harnesses are installed independently and open in separate PowerShell consoles on Windows. The default Jack listener is `127.0.0.1:8001`; if enabled, fallback selects an available loopback port. Verify the actual endpoint and runtime identity.

## Harness connections

| Harness | Current scope |
| --- | --- |
| Pi | Portable integration and authenticated worker-control bridge |
| Codex CLI | Opt-in inference through Jack's Responses API; stock native execution, sandbox and approvals remain Codex-owned |
| Codex Desktop / other harnesses | Not qualified as Jack integrations |

The [December 7 Codex CLI merge](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/184) does not establish mandatory native executor admission, operating-system containment, or cancellation of native child processes. The Windows child-process survival behavior was reproduced without Jack. See the [Codex guide](Harness_Launcher/Codex/README.md) for exact scope.

## Agents and reasoning

| Launcher selection | Behavior |
| --- | --- |
| Off | Native thinking off |
| Low | Disabled |
| Medium | Native Medium reasoning |
| X-High | Default native X-High reasoning |
| Agentic | Flash, Balanced (default), Thorough or Translated |
| Coder | Experimental Architect/Coder program; Flash, Balanced or Thorough Architect profiles |
| Debugger / Debugger (Deep) | Report-only review programs; deferred from the latest live agent qualification |

Agentic Flash uses one thinking-off model stage and a deterministic host commit. Balanced runs thinking-on Stage 1 and thinking-off Stage 2; Thorough permits thinking in both stages. Translated adds a translation-only continuation. Stage 2 has no tool or answer authority: Jack preserves the exact completed answer and projects authenticated working knowledge for future turns. Current source-only memory excludes replay of canonical U/A1 and inherited native R2; old alternative layouts are historical.

Coder separates the non-executing Architect's specification from Coder's independent execution, verification and final response. Architect has authorized read-only inspection (read, ls, find/glob, grep), not shell or mutation authority. Coder Flash and Balanced use a thinking-off, tools-off Stage-2 memory inference; Thorough permits thinking in that memory pass. Only Agentic Flash replaces Stage 2 with a deterministic host result. Legacy TAS/Deep Reasoning and Ultra implementations are not current launcher selections; retained compatibility source is not a recommendation to use them.

## Security and reliability

Jack's secured startup composes StreamingIRQ, Canary, represented-path policy / Workspace Lock, Consequence Gate, Authority Ledger, Credential Isolation and DLP, Source Drift Protection, Runtime Code Integrity, Policy Integrity and Diagnostic Privacy. Security Center exposes the operator settings. Workspace Lock is off by default; the factory restricted roots remain protected. StreamingIRQ adapts quarantine to actual configured match thresholds.

Security authority must be established by the host, not asserted by a model. Jack preserves safe independent work and distinguishes operational failures, parser uncertainty and model mistakes from confirmed security violations. It is not a universal OS sandbox, arbitrary same-process tamper-proof environment, or proof of external executor effects.

The last formally frozen security-phase checkpoint remains [Phase 8](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/security-layer-phase8-validated-2026-10-06). Later protections are implemented and have scoped qualification evidence; the December 7 milestone is not independent security certification.

## Qualification and release history

- [PR #183](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/183): consolidated security remediation, agent reliability, CPU optimization and portable Pi.
- [PR #184](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/184): stock Codex CLI inference integration, Harness Launcher, multi-instance hardening and automatic Canary quarantine sizing.

[PR #186](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/186) subsequently updated only the shared Architect and Coder prompts. Its quality improvements await operator live testing; both X-High instructions are unchanged.

The final PR #184 Windows CI comparison reported **2,605 passed / 105 inherited failures**, versus **2,333 passed / 105 failed** on the preceding Main. No new failing identities were found; CI is not fully green. The connector and native-path checks passed on Windows/Linux/macOS; live qualification remains scoped to the tested configurations. See [Current Security Status](CURRENT_SECURITY_STATUS.md).

## Repository layout

- `jack_kernel.py` and `jack_secure_entrypoint.py`: inference runtime and secured startup.
- `jack_*.py`: runtime services, security enforcement, policy, compatibility and cognition modules.
- `Harness_Launcher/`: single navigation section for stock harness integrations. Pi and Codex implementation directories are grouped beneath it.
- `Agents/`: all selections under launcher option 3 — Agents. Shared Debugger instructions, templates and report location are in `Agents/Debugger/`; the other modes still share the kernel implementation.
- `tests/`, `.github/workflows/`, `scripts/`: regression and qualification infrastructure.
- `Documentation/`, `docs/security/`, `experiments/`: technical documentation, historical security checkpoints and experimental evidence.

Historical documents are retained for provenance, not treated as current operating instructions. The original [plain-English guide](Documentation/Historical-Build-Record/00_Jack_Kernel_Plain_English_Master_Guide_v0.1.1.docx) is archived unchanged.

## License

See [LICENSE](LICENSE), [COMMERCIAL_LICENSE.md](COMMERCIAL_LICENSE.md) and [NOTICE](NOTICE).
