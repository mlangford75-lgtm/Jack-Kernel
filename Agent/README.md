# Agent

Jack's cognitive programs control inference and stage behavior independently of the connected harness. The agent/harness chooses the task and the model supplies cognition; Jack retains host authority over the configured topology, evidence and release boundaries.

## Native reasoning

| Mode | Behavior |
| --- | --- |
| Off | Native thinking disabled |
| Medium | Native Medium reasoning |
| X-High | Default native X-High reasoning |
| Low | Disabled |

## Agentic

| Profile | Stage 1 | Stage 2 |
| --- | --- | --- |
| Flash | Thinking off | Deterministic host commit; no additional model inference |
| Balanced (default) | Thinking on | Thinking off |
| Thorough | Thinking on | Thinking on |
| Translated | Thinking on plus translation continuation | Thinking on |

Stage 2 is working-memory distillation, not a second answer or an executor. The host preserves the completed response, authenticates evidence and projects working knowledge to future turns. Historical alternative memory layouts do not define the current profile contract.

## Coder (experimental)

Architect is the non-executing specification agent with authorized read-only inspection. Coder independently evaluates the specification, implements, verifies and answers with its own authorized tools.

Flash, Balanced and Thorough are selectable Architect profiles. Balanced does not run the Stage-2 inference. Preserve the accepted prompts and authority boundaries.

## Other programs

Debugger and Debugger (Deep) are report-only launcher selections; their latest live qualification is deferred. TAS/Deep Reasoning and Ultra are legacy implementations outside the current launcher selection. Retirement of their code requires a dependency audit, not just deletion of files with historical names.

See [current README](../README.md#agents-and-reasoning), [Getting Started](../GETTING_STARTED.md) and [historical Agentic research](../Documentation/Agentic/).
