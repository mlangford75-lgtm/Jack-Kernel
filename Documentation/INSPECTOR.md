# Inspector — Read-Only Cognitive Operation

**Development status:** Inspector Flash/Balanced/Thorough are available on the current Main development runtime v0.5.0-dev.1 (3 — Agents → 9 — Inspector). [PR #188](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/188) is merged. This is an implemented development capability, not a fully live-qualified release.

Inspector is an Agentic-derived cognitive program for read-only investigation, research, code review and evidence-based analysis. It retains Agentic's cognitive architecture and is not a reduced-capability reasoning model.

| Profile | Stage 1 thinking | Memory |
| --- | --- | --- |
| Flash | Off | Deterministic host commit, no additional inference |
| Balanced | On | Thinking-off memory inference |
| Thorough | On | Thinking-on memory inference |

Translated is not an Inspector profile. Stage 1 owns the user-facing answer; memory has no tool or final-answer authority.

## Authority

Authorized inspection can include file reads, listing, search, metadata, image viewing, web and MCP retrieval, goal bookkeeping and user clarification under the applicable contracts. Local writes, edits, patches, mutating command execution and plugin installation are withheld. The shared read-only capability selector admits supported native inspection/research identities or verified host-owned inspection, non-filesystem read and mixed-operation contracts. Unknown operations are withheld unless positively established under those contracts; a name, namespace, description or caller schema alone cannot confer authority. For mixed tools, only the established read operations are eligible. Native execution authority remains a distinct boundary.

Jack's managed inspection service supplements native tools when supported and configured. Exact capability contracts, pending-call identity, path authorization and guarded execution remain mandatory; native tool availability varies by harness. Read-only authority is not universal OS sandboxing.

## Adaptive Corrective Guidance

The Universal Jack Kernel Message describes the actual stage, authority and effective tool catalog. When a deterministically recognized operation fails, shared recovery guidance can identify the boundary and an authorized next step. An ordinary prohibited reach should be withheld and redirected toward legitimate inspection or a useful textual deliverable without discarding valid work. Real security violations retain the required containment.

See [Adaptive Corrective Guidance](ADAPTIVE_CORRECTIVE_GUIDANCE.md) for the shared operational recovery architecture.

ACG does not grant permission, prescribe task strategy, judge model reasoning quality, add an inference stage or replace existing recovery limits. Executor-reported status is not independently verified effect.

## Qualification

Inspector is a dedicated Jack tool: caller-supplied system/developer prompts and Responses instructions do not reach Inspector roles; users supply task instructions in the user request. Stage 2 distills current-turn native reasoning only, not separately supplied prior memory, raw tool results, user request or frozen answer. Flash remains host-commit only. Eligible completed local tool history retires before the next genuine user turn under the authenticated K8 policy, with uncertain/unique evidence retained.

At [a0408d5a](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a0408d5af32524ea3ef1d85089563b69e54f3ee9), the [deterministic gate](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789245) passed 1,401 tests. [Inspector authority tests](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_inspector_authority.py) exercise catalog projection, mixed release, executor admission denial, both stage runners with mock backends, registered operation/schema checks and managed inspection. This is bounded deterministic evidence; it is not an assertion of physical no-mutation across installed native harnesses. Private Antigravity fixtures and logs are not published as reproducible results.

Verify positive reads and negative mutations, legitimate research and MCP tools, malformed and repeated tool calls, text/media streaming, cancellation and continuation, memory boundaries, and native tool differences. Target harnesses: Pi, Codex, OpenCode, JanAI and Odysseus (PewDiePie). CLI and Desktop surfaces require separate evidence where applicable. Existing experimental implementation is not proof of full live support.

[Agent profiles](../Agents/README.md) · [Release Status](RELEASE_STATUS.md) · [Compatibility](COMPATIBILITY.md) · [Security status](../CURRENT_SECURITY_STATUS.md)
