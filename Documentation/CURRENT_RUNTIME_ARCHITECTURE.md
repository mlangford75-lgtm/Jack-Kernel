# Current Jack Kernel architecture — December 7, 2026

Source baseline: [Main `321b0d0`](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/321b0d0177ac633d7b08d52560282a30a7428509). Integration qualification remains scoped to [PR #184](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/184); subsequent [PR #186](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/186) is prompt-only.

![Current architecture](../assets/architecture.svg)

## Product boundary

Jack is the deterministic inference mediation runtime, not the harness or model. The configured client sends requests through Jack; Jack resolves the backend, shapes requests and stage topology, projects evidence and context, governs represented tool release, and composes mandatory security protections. Ports are transport locators; verify the actual runtime identity.

Harness Launcher selects an independently installed Pi or Codex CLI and a workspace. Codex's native sandbox, approvals and execution remain Codex-owned. Optional Pi orchestration uses Jack's public supervision routes and a private authenticated bridge. Neither capability is universal OS containment. See [Current Security Status](../CURRENT_SECURITY_STATUS.md).

## Agent selections (option 3)

See [Agents](../Agents/README.md). X-High is default; Low is disabled. Agentic Flash alone uses a deterministic host Stage-2 result instead of a second model inference. Other Agentic profiles use tools-off memory inference, with Balanced thinking off and Thorough/Translated thinking on. Translated has the separate translation continuation. Coder adds a non-executing Architect with read-only inspection, followed by independent implementation and final response authority. Coder Flash/Balanced have thinking-off memory inference; Thorough permits thinking. The source distinguishes thinking off from absence of an inference (see stage profiles and Agentic completion paths in `jack_kernel.py`). Legacy TAS/Deep Reasoning/Ultra code is not a present launcher choice. Debugger selections remain, with current live qualification deferred.

## Documentation status

| Material | Classification |
| --- | --- |
| Root README, Getting Started, Current Security Status | Current public summaries |
| Agents and Harness Launcher | Current launcher navigation; existing runtime paths deliberately preserved |
| Security Center and StreamingIRQ guides | Current operator policy; old frozen security records remain historical |
| Orchestration Gateway v2 and Pi worker guides | Optional control-plane contract; historical bridge digests are not current identity |
| September 2026 four release DOCX documents | Historical design: retired XML memory and TAS topology, old setup, old qualification claims |
| Dated Agentic architecture papers | Historical research, superseded where current source differs; obsolete test runs removed from current documentation |
| Original two orchestration PNGs | Historical deployment diagrams, not full product architecture |

Retained historical records preserve their original substantive content; removed obsolete demonstrations and reports remain in Git history. This reconciliation is a documentation review, not a new runtime qualification or exhaustive review of every research/test artifact.
