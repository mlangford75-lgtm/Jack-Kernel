# Compatibility and Integration Scope

Main contains the promoted Omni development baseline; final release qualification remains open. A successful model request is not proof of native execution control.

| Harness | Current scope |
| --- | --- |
| [Pi](../Pi/README.md) | Scoped Windows portable provider, context synchronization and authenticated worker lifecycle. |
| [Codex CLI](../Codex/README.md) | Scoped Windows Responses inference; native sandbox, approvals and execution remain Codex-owned. Native admission and operation-level child-process cancellation unqualified. |
| Codex Desktop | Independent qualification outstanding. |
| OpenCode | Development target; provider, tools and lifecycle require qualification. |
| JanAI Desktop / CLI | Development target; qualify each independently. |
| Odysseus (PewDiePie harness) | Development target; same integration under two names. |

Integration evidence distinguishes inference (L0), represented proposals (L1), verified execution boundaries (L2), and orchestration (L3). No level grants blanket authority.

LM Studio, Ollama, Jan, llama.cpp and custom compatible endpoints are connection options. Jan as a server is distinct from JanAI as a harness. Actual loaded model, context, token accounting, native rolling, optional controls and multimodal transport require evidence; API compatibility does not establish extended generation.

Windows is the principal live qualification environment. Native-path and connection contract checks cover Windows, Linux and macOS; complete live POSIX serving and native harness lifecycle remain unqualified. Python 3.14.11 and Node.js 24.16.0 are pinned Windows regression and Pi bridge test baselines respectively. The Python 3.14.11 listener correction passed targeted Windows stress validation; updated-baseline full CI remains to be established. The separate Python 3.12 connector portability check remains unchanged.

[Release status](RELEASE_STATUS.md) · [Harness Launcher](../Harness_Launcher/README.md) · [Operation Guide](OPERATION_GUIDE.md)
