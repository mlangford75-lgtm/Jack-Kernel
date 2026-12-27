# Harness Launcher

Corresponds to **4 — Harness Launcher** on Jack's splash screen.

Select an independently installed harness, then an existing workspace, then **1 — Start Kernel**. On Windows the harness opens in a separate PowerShell console. Select None for server-only operation.

| Harness | Current integration |
| --- | --- |
| [Pi](../Pi/README.md) | Normal configured Pi with session-local Jack provider; separate portable worker/test launch |
| [Codex CLI](../Codex/README.md) | Normal configured Codex with scoped Responses API inference; native sandbox, approvals and execution remain Codex-owned |

**Interactive launch contract for every harness:** use the independently installed normal harness, preserve its user configuration, extensions/plugins, MCP, native tool policies and session history, select the workspace, and apply only the session-local settings required to connect to the verified Jack runtime. Do not substitute a clean-test home or disable unrelated capabilities. Isolated test and worker profiles are explicit and separate. Retain Jack credential isolation and document any necessary provider compatibility exceptions.

The menu follows Omni v1.7 §22: Pi, Codex CLI, OpenCode, Jan.ai, Odysseus, and None (server only). The numbering is independent of installed software. OpenCode, Jan.ai and Odysseus are displayed as coming soon until their launch adapters are implemented; missing Pi or Codex installations are marked not detected. AnythingLLM uses server-only operation. Other detected executables do not expand the launcher menu.

Codex Desktop, OpenCode, JanAI CLI/Desktop and Odysseus (PewDiePie harness) remain unqualified; apply this same contract when implementing them. See [Compatibility](../Documentation/COMPATIBILITY.md). Use the actual bound Jack endpoint and verify runtime identity.

This is the single documentation entrance for harness integrations. Existing `Pi/` and `Codex/` implementation paths remain unchanged for compatibility and security. There is no second copy of either implementation.

See [Getting Started](../GETTING_STARTED.md), [Current Security Status](../CURRENT_SECURITY_STATUS.md), and [optional Pi orchestration](../Documentation/Orchestration/README.md).
