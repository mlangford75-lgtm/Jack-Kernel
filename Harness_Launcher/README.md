# Harness Launcher

This directory corresponds to **4 — Harness Launcher** in Jack's splash screen. Install the stock harness independently, select it here, select an existing workspace, and start Jack. Windows opens the harness in its own PowerShell console.

| Harness | Implementation and instructions | Scope |
| --- | --- | --- |
| Pi | [Pi](Pi/README.md) | Portable provider and authenticated worker control |
| Codex CLI | [Codex](Codex/README.md) | Opt-in Responses inference; stock native execution remains harness-owned |

Choose None for server-only operation. Codex Desktop and other detected harnesses are not qualified as Jack integrations.

The source adapters and their qualification tools now reside here; shared connection lifecycle code remains in `jack_agent_connections.py` at the repository root. Use the actual runtime listener and identity rather than assuming a fixed port. See [Getting Started](../GETTING_STARTED.md) and [Current Security Status](../CURRENT_SECURITY_STATUS.md).
