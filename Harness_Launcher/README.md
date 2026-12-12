# Harness Launcher

Corresponds to **4 — Harness Launcher** on Jack's splash screen.

Select an independently installed harness, then an existing workspace, then **1 — Start Kernel**. On Windows the harness opens in a separate PowerShell console. Select None for server-only operation.

| Harness | Current integration |
| --- | --- |
| [Pi](../Pi/README.md) | Portable provider and authenticated worker-control bridge |
| [Codex CLI](../Codex/README.md) | Scoped Responses API inference; native sandbox, approvals and execution remain Codex-owned |

Codex Desktop is not independently qualified. OpenCode, JanAI Desktop/CLI and Odysseus (PewDiePie harness) are development targets, not qualified Main integrations. See [Compatibility](../Documentation/COMPATIBILITY.md). Use the actual bound Jack endpoint and verify runtime identity.

This is the single documentation entrance for harness integrations. Existing `Pi/` and `Codex/` implementation paths remain unchanged for compatibility and security. There is no second copy of either implementation.

See [Getting Started](../GETTING_STARTED.md), [Current Security Status](../CURRENT_SECURITY_STATUS.md), and [optional Pi orchestration](../Documentation/Orchestration/README.md).
