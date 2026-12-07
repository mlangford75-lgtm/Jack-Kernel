# Agents

This directory corresponds exactly to **3 — Agents** in Jack's launcher. The harness is selected independently under **4 — Harness Launcher**.

| Menu | Agent | Documentation |
| --- | --- | --- |
| 1 | Off | [Off](Off/README.md) |
| 2 | Low (Disabled) | [Low](Low/README.md) |
| 3 | Medium | [Medium](Medium/README.md) |
| 4 | X-High (Default) | [X-High](X-High/README.md) |
| 5 | Agentic | [Agentic](Agentic/README.md) |
| 6 | Coder (experimental) | [Coder](Coder/README.md) |
| 7 | Debugger | [Debugger](Debugger/README.md) |
| 8 | Debugger (Deep) | [Debugger (Deep)](Debugger-Deep/README.md) |

These are the current launcher selections, including the explicitly disabled Low entry. Historical TAS, Deep Reasoning and Ultra are not separate current selections. The Kernel retains universal runtime and security authority.

The shared Debugger instructions, report template and output directory reside in `Debugger/`, used by both Debugger variants. Other modes still share the implementation in `jack_kernel.py`; extracting those security-sensitive paths is a separate refactor.
