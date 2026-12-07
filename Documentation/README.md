# Jack Kernel Documentation

This directory contains architectural, research, orchestration, security and historical documentation. Dated v0.1.1 documents remain evidence of their original design; use the current root guides for operating behavior.

For a new user, read in this order:

1. [`../README.md`](../README.md) — what Jack Kernel is, what it owns, and the current architecture.
2. [`../GETTING_STARTED.md`](../GETTING_STARTED.md) — installation and operational setup.
3. [`../CURRENT_SECURITY_STATUS.md`](../CURRENT_SECURITY_STATUS.md) — current implemented controls and qualification evidence.

## Current architecture

- [Current runtime architecture and documentation status](CURRENT_RUNTIME_ARCHITECTURE.md) — source-aligned December 7 overview.
- [Agents](../Agents/README.md) and [Harness Launcher](../Harness_Launcher/README.md) — current launcher navigation.

## Historical release documents (September 2026)

- [Original plain-English guide](Historical-Build-Record/00_Jack_Kernel_Plain_English_Master_Guide_v0.1.1.docx) — historical reference, not current operating instructions.

- [`Jack_Kernel_Runtime_Specification_v0.1.1.docx`](Historical-Build-Record/Release-v0.1.1/Jack_Kernel_Runtime_Specification_v0.1.1.docx) — original v0.1.1 specification; read subsequent amendments and current status before applying.

### Historical overview

- [`Overview/Jack_Kernel_Preview_Programmable_Cognition_Runtime_v0.1.1.docx`](Historical-Build-Record/Release-v0.1.1/Jack_Kernel_Preview_Programmable_Cognition_Runtime_v0.1.1.docx) — concise public overview of Jack as a programmable cognition runtime.

### Historical research

- [`Research/Jack_Kernel_Long_Horizon_Cognition_Technical_Whitepaper_v0.1.1.docx`](Historical-Build-Record/Release-v0.1.1/Jack_Kernel_Long_Horizon_Cognition_Technical_Whitepaper_v0.1.1.docx) — research and architectural treatment of long-horizon cognition.

## Local Agentic (Preserve Thinking)

- **Current runtime:** see the [current runtime architecture](CURRENT_RUNTIME_ARCHITECTURE.md#agent-selections-option-3) for the source-only, tools-off retrospective, authenticated history, current profile selectors and read-only Coder Architect contract.
- **Historical implementation:** [`October 21 operating contract`](Agentic/AGENTIC_PRESERVE_THINKING_2026-10-21.md) preserves the earlier one-hop bridge and Phase 3E cache-append design; these are not current runtime guarantees.
- **Local Phase 3E test checkpoint:** [`October 22 three-turn cache and memory findings`](Agentic/LOCAL_AGENTIC_PHASE3E_CHECKPOINT_2026-10-22.md) — observed cache reuse with no demonstrated functional regression in the tested workload; not a controlled A/B speedup.
- **Historical precursor:** [`October 15 retrospective-memory release candidate`](Agentic/AGENTIC_RETROSPECTIVE_MEMORY_RELEASE_2026-10-15.md) — retained for design provenance only; its unmerged status is superseded by [PR #57](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/57). Prior DOCX descriptions of the XML-based predecessor are dated references, not the current mode.

## Legacy Deep Reasoning

- **Deep Reasoning** — historical Thesis → Antithesis → Synthesis program, not a current launcher selection.

## Orchestration

- [`Orchestration/README.md`](Orchestration/README.md) — current navigation and interaction notes.
- [`Orchestration/ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md`](Orchestration/ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md) — canonical protocol, lifecycle, authority, and compatibility contract.
- [`Orchestration/ORCHESTRATOR_INSTRUCTIONS.md`](Orchestration/ORCHESTRATOR_INSTRUCTIONS.md) — supervisory-agent operating instructions.
- [`Orchestration/Historical/`](Orchestration/Historical/) — dated acceptance evidence.

## Security

- [`Security/README.md`](Security/README.md) — current security-document map.
- [`Security/Jack_Kernel_Security_Hardening_Architecture_2026-09-26.md`](Security/Jack_Kernel_Security_Hardening_Architecture_2026-09-26.md) — full hardening design and implementation-status history.
- cumulative governing amendments for Phases 0–6 remain in [`Security/`](Security/).
- exact detailed phase checkpoints remain under [`../docs/security/`](../docs/security/).

See [Current Security Status](../CURRENT_SECURITY_STATUS.md) for the current implementation and scoped qualification evidence. [Phase 9A research closed without enforcement](../docs/security/SECURITY_LAYER_PHASE9A_RESEARCH_CHECKPOINT_2026-10-14.md) is a dated checkpoint, not a statement of the current enforcement boundary. The [independent audit register](Independent_Audit_Remediation_Register.md) records dated remediation and qualification; the accepted consolidated releases are PRs #183 and #184.

## Historical Build Record

[`Historical-Build-Record/`](Historical-Build-Record/) preserves demonstrations, generated reports, superseded root checkpoint summaries, and exact pre-cleanup user-facing documents.

Historical evidence is retained for provenance and reproducibility. It does not supersede the active README, Getting Started guide, current security status, or current source-aligned documentation.
