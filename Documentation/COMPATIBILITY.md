# Compatibility and Integration Scope

Main contains the promoted Omni development baseline. Experimental production candidate `97bb556b` includes additional changes not promoted to Main. Final release qualification remains open. A successful model request is not proof of native execution control. The table describes scoped evidence and development targets, not a completed Version 1.0 support matrix.

| Harness | Current scope |
| --- | --- |
| [Pi](../Pi/README.md) | Scoped Windows portable provider, context synchronization and authenticated worker lifecycle. Operator-reported K8 nine-profile recall and canary preservation at `caed50a8`, including positive retirement in Agentic Balanced and Inspector Balanced; complete release acceptance remains open. |
| [Codex CLI](../Codex/README.md) | Scoped Windows Responses inference; native sandbox, approvals and execution remain Codex-owned. Experimental client-search and discovery corrections implemented; live authority qualification remains outstanding. Operator-reported `caed50a8` recall passed with retained shell exchanges, not positive K8 retirement. Native admission and operation-level child-process cancellation unqualified. |
| Codex Desktop | Independent qualification outstanding. |
| OpenCode | Development target; provider, tools and lifecycle require qualification. |
| JanAI Desktop / CLI | Development target; qualify each independently. |
| Odysseus (PewDiePie harness) | Development target; same integration under two names. |
| AnythingLLM | Experimental sequential-call and authenticated historical-wrapper compatibility. Operator-reported `caed50a8` recall passed on a follow-up without tool history; positive K8 retirement, stock Desktop and headless/API qualification remain outstanding. |

Integration evidence distinguishes inference (L0), represented proposals (L1), verified execution boundaries (L2), and orchestration (L3). No level grants blanket authority.

LM Studio, Ollama, Jan, llama.cpp and custom compatible endpoints are connection options. Jan as a server is distinct from JanAI as a harness. Actual loaded model, context, token accounting, native rolling, optional controls and multimodal transport require evidence; API compatibility does not establish extended generation.

Windows is the principal live qualification environment. Native-path and connection contract checks cover Windows, Linux and macOS; complete live POSIX serving and native harness lifecycle remain unqualified. Python 3.14.11 and Node.js 24.16.0 are pinned Windows regression and Pi bridge test baselines respectively. The Python 3.14.11 listener correction passed targeted Windows stress validation. Exact experimental candidate `97bb556b` passed [full CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296099998) (1,548 tests) and agent connection checks; its native path portability passed on Windows/Linux but macOS was cancelled. This is automated evidence, not final stock-harness qualification. The separate Python 3.12 connector portability check remains unchanged.

The six core harnesses and exact combination-level fields required for final qualification are defined in the [Version 1.0 roadmap §5](Governing-Build-Documents/Roadmap_To_Open_Source_Version_1.0.md#5-mandatory-core-harness-qualification). The [operator-reported qualification history](Historical-Build-Record/Omni_v1.6_Qualification_History_2026-12-16.md) records the evidence boundaries above; private captures have not been independently reviewed.

[Release status](RELEASE_STATUS.md) · [Harness Launcher](../Harness_Launcher/README.md) · [Operation Guide](OPERATION_GUIDE.md)
