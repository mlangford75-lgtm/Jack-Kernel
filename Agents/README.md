# Agents

This directory describes **3 — Agents** on Main. The harness is selected independently under **4 — Harness Launcher**.

| Menu | Agent | Documentation |
| --- | --- | --- |
| 1 | Native Reasoning | [Native controls](../Documentation/COGNITION_AND_CONTEXT.md#native-reasoning) |
| 2 | Agentic | [Agentic](Agentic/README.md) |
| 3 | Coder | [Coder](Coder/README.md) |
| 4 | Inspector (read-only) | [Inspector](Inspector/README.md) |
| 5 | Debugger | [Medium and X-High effort](Debugger/README.md) |

### Coder-Hybrid (Local+Cloud)

Listed under Coder's Architect submenu as **Coming Soon**. It cannot currently be selected; this is not a qualified hybrid integration. See [Coder profiles](Coder/README.md).

Native Reasoning opens a submenu with `off`, `on`, `none`, `minimal`, `low`, `medium`, `high`, `xhigh` (default), and `max`. The selected backend determines the supported equivalent; Jack retains reasoning authority. Debugger opens a submenu with Medium (default) and X-High effort; both retain their existing report-only behavior. Historical TAS, Deep Reasoning and Ultra are not separate current selections. Coder One-Shot Max is retired and cannot start. The Kernel retains universal runtime and security authority.

This is the documentation entrance for all five top-level agent selections. The shared implementation and runtime-consumed Debugger instructions remain at their existing paths. No duplicate implementation or source relocation is introduced.

See [Cognition and Context](../Documentation/COGNITION_AND_CONTEXT.md), [Inspector technical overview](../Documentation/INSPECTOR.md) for agent architecture and qualification status. The complete development program is tracked in [Release Status](../Documentation/RELEASE_STATUS.md).
