# Cognition and Context Management

This guide describes Main. Inspector and One-Shot Max development and qualification are tracked in [Release Status](RELEASE_STATUS.md).

### Native reasoning

| Selection | Behavior |
| --- | --- |
| `off`, `none` | Native thinking off |
| `on` | Native thinking on |
| `minimal`, `low`, `medium`, `high`, `xhigh` | Direct native inference using supported effort equivalents; `xhigh` remains the default |
| `max` | Highest declared supported reasoning level |

Jack owns reasoning settings for Native and engineered agents. Loaded-model capability discovery resolves compatible controls without changing the engineered stage contracts. Actual enforcement depends on the backend; see [qualification evidence](../QUALIFICATION.md#reasoning-control-qualification-december-27-2026).

### Agentic

Agentic separates substantive reasoning and execution from long-horizon working-memory distillation. Stage 1 reasons, uses authorized tools and produces the exact user-facing answer, frozen by the host. Stage 2 has no tool or answer authority.

| Profile | Stage 1 thinking | Stage 2 |
| --- | --- | --- |
| Flash | Off | Deterministic host commit; no second model inference |
| Balanced (default) | On | Thinking-off memory inference |
| Thorough | On | Thinking-on memory inference |

The current retrospective receives only the current turn's native reasoning, including observations the model itself recorded. It receives no separately supplied raw tool evidence, receipts, prior memory, user request or frozen answer; Coder distills Coder-Coder reasoning only. Canonical user request and frozen answer ownership remain host-controlled; neither is replayed as a new task into the memory request. Stage 2 uses its own dedicated instructions, cannot execute tools or revise the completed answer, and does not inherit prior native Stage-2 reasoning. The host projects authenticated working knowledge into later turns, preserving consequential evidence and retiring redundant cognition.

![Simple FIFO versus Jack-managed Agentic context](../assets/agentic-context.svg)

Historical native reasoning is retired from the active projection. Eligible authenticated completed-turn raw tool groups are retired before the next genuine user turn under K8, while active, failed, uncertain, unique or otherwise ineligible evidence remains intact. Canonical history and forensics remain unchanged; Flash retirement is lossless only. The backend still has finite context, and model-authored memory is not a guarantee of perfect recall.

Tool-result continuations use host-owned checkpoints rather than caller-selected stage identifiers. Recovery preserves valid completed work, subject to the active evidence and authority boundaries. A tool result is evidence of a reported outcome, not independent proof of an external effect.

See [Agentic](../Agents/Agentic/README.md) and the [current runtime architecture](CURRENT_RUNTIME_ARCHITECTURE.md).

### Coder

Coder separates architectural design from implementation. Architect is a non-executing specification agent with authorized read-only inspection (read, ls, find/glob, grep). It preserves the user's requirements, investigates the actual workspace and develops an actionable plan. It cannot modify files, execute shell commands or deliver the final answer.

Coder independently evaluates that plan, chooses authorized tools, implements, verifies and answers. Architect's guidance is fallible working knowledge, not new authority or proof of execution. The shared prompts require functional verification, not merely successful parsing or execution, and encourage task-appropriate craftsmanship without invented restrictions.

| Architect profile | Architect thinking | Coder thinking | Stage 2 memory thinking |
| --- | --- | --- | --- |
| Flash (default) | Off | On | Off |
| Balanced | On | On | Off |
| Thorough | On, additional effort-neutral design guidance | On | On |
| Hybrid (Local+Cloud) | Coming Soon | — | — |

Balanced and Thorough request the same native Architect reasoning effort where supported; Thorough adds general design guidance and enables retrospective thinking. Role prompts do not state a named reasoning effort; actual controls are independent.

The current launcher labels Coder experimental for Qwen 3.6–4.0. Hybrid is planned, not a qualified local/cloud implementation. See [Coder](../Agents/Coder/README.md) and the [shared prompt refinement](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/186).

### Debugger

Debugger and Debugger (Deep) are separate report-only forensic review programs. They use user-guided intake and a five-pass fresh-context audit, with Medium and X-High reasoning respectively. Their purpose is defect investigation and a repair specification rather than automatic modification of the codebase.

The original [Debugger demonstrations](Historical-Build-Record/Demonstrations/Debugging/) are retained, including full logs, Medium and Deep reports and rendered examples. These are evidence of the tested configurations, not a claim of fresh qualification for the latest release.

## Experimental programs

[Inspector](INSPECTOR.md) retains Agentic's Flash, Balanced and Thorough cognition with deterministic read-only local authority. One-Shot Max is a reasoning Architect and Coder without retrospective memory; successful completion retires model-facing task history. See [development status](RELEASE_STATUS.md#development-program). Dynamic Reasoning, ACG and completed-turn raw tool evidence retirement remain separate qualification workstreams.

## Evidence and context

Cached tokens still occupy context; memory is not guaranteed recall. Reported outcomes are not proof of external effects. Preserve canonical evidence and active continuations. No extended generation claim follows solely from a model's advertised context.
