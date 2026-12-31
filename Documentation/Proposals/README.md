# Jack future architecture — research whitepapers and proposed upgrades

This directory preserves proposed capabilities for engineering investigation and community review. A proposal is not a governing build document, a production release commitment, or authorization to expand the mandatory Omni program. The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) and active [Omni Whitepaper](../Governing-Build-Documents/README.md) remain the governing authorities.

## Architectural direction

Jack is an independent inference kernel for local and frontier models, providing shared deterministic services between AI applications or agent harnesses and inference backends. The [Kernel Responsibility Principle](../../JACK_BUILDING_PHILOSOPHY.md#62-kernel-responsibility-principle) separates probabilistic cognition from operational infrastructure. These future papers explore complementary ways of extending that architecture; they are not a mandatory pipeline or a collection of features already implemented.

| Research area | Complementary future capabilities |
| --- | --- |
| Distributed intelligence and adaptive cognitive effort | Orchestration: external coordination of independently governed runtimes and model-independent cognitive resources. Orchestrator: native Jack flagship agent that composes cognitive modes, tools and specialists as disposable logical child invocations across authorized connected endpoints. |
| Persistent AI memory and virtual context | Endless Context: authorized historical retrieval into finite context. EC-0: governed fallback compaction to maintain long-running task continuity where full retrieval is unavailable. |
| Offline knowledge retrieval and selective Kernel Memory | FauxNet: standalone, source-backed offline knowledge infrastructure for any compatible client; Jack Library (The Disposable Library): selective verified facts and procedures and admitted reference sources; disposable lookup context, persistent admitted knowledge. |
| Governed continuous and recursive self-improvement | Evolution: frontier-assisted local-model improvement, isolated experiments, independently governed knowledge/artifact promotion and protected evaluation. |
| Universal capability integration | Native Tools: a qualified capability surface for specialized providers without replacing the harness's native execution responsibilities. |
| Specialized cognitive resources | Vision, Verify, Research and Experiment: visual interpretation, independent checking, source-grounded investigation and bounded empirical work. |
| Deterministic computation | Data and Optimize: typed computational resources for analytics and constraint solving. |
| Operational resilience | Recycle Bin: proposed transparent file recovery at supported operations. |

The shared foundation is scoped authority, authenticated evidence and task continuity, role separation, actual receiving-context validation and recoverable work. [Endless Context](Jack_Endless_Context_Whitepaper_v2.0.md) retains authorized historical evidence; [Jack Library](Jack_Library_Whitepaper_v1.0.md) retrieves established reusable knowledge and offline references; [Jack Evolution](Jack_Evolution_Whitepaper_v1.0.md) governs how candidate improvements are evaluated and promoted. These are distinct complementary capabilities, not three competing memory architectures. Capabilities should be independently usable where qualified; no universal implementation or automatic dependency across all proposals is assumed. The existing optional [Orchestration Gateway v2](../Orchestration/ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md) is distinct from the future distributed orchestration paper.

FauxNet is a separate product proposal: a shared offline reference and search provider that can complement Jack Library without requiring either runtime or duplicating generic corpus infrastructure. Ordinary retrieval is deterministic, while optional ICM specialists may conduct bounded investigation. No Jack Version 1 release obligation is introduced.

## Whitepapers in this directory

| Proposal | Status |
| --- | --- |
| [Jack Native Tools Whitepaper v1.0](Jack_Native_Tools_Whitepaper_v1.0.md) | Proposed experimental architecture; implementation and qualification not established |
| [Jack Endless Context Whitepaper v2.0 — Virtual Context and Persistent Agentic Memory](Jack_Endless_Context_Whitepaper_v2.0.md) | Consolidated future upgrade; deterministic history and retrieval foundation with optional semantic enrichment and later Kernel Memory |
| [Jack Endless Context Backup Whitepaper v1.1 — Governed Compaction Fallback (EC-0)](Jack_Endless_Context_Backup_Whitepaper_v1.1.md) | Post-Version 1 companion to Endless Context; preserves qualified Coder rolling continuation, governs approved session-history compaction and optional thinking-off model substitution when full Endless Context is unavailable |
| [The Disposable Library — Jack Library v1.0: Governed Offline Search and Selective Knowledge](Jack_Library_Whitepaper_v1.0.md) | Standalone post-Version 1 proposal; model-independent offline search/fetch, independently verified reusable knowledge, snapshot lifecycle and disposable lookup context; not implemented or measured |
| [FauxNet Whitepaper v1.0 — The Offline Internet for AI](FauxNet_Whitepaper_v1.0.md) | Owner-directed standalone future product; selectable offline corpora, source-grounded search/fetch, native ICM, optional cognitive retrieval and universal provider compatibility; not implemented or a Version 1 gate |
| [Jack Evolution Whitepaper v1.0 — Governed Continuous and Recursive Self-Improvement](Jack_Evolution_Whitepaper_v1.0.md) | Post-Version 1 research proposal; bounded frontier-assisted local-model experiments, verified Library knowledge, independent evaluation and owner-controlled promotion; not implemented or measured as a complete system |
| [Jack Vision Whitepaper v1.0 — Reasoning-Controlled Visual Cognition](Jack_Vision_Whitepaper_v1.0.md) | Proposed optional visual inspection resource; user-controlled pass count, experimental inspection methods, no current release obligation |
| [Jack Verify Whitepaper Version 1](Jack_Verify_Whitepaper_v1.md) | Proposed optional independent correctness and task-alignment verification; deterministic checks first, isolated cognition as appropriate |
| [Jack Research Whitepaper Version 1](Jack_Research_Whitepaper_v1.md) | Proposed optional scoped source investigation; deterministic retrieval first, source-linked findings and operator-controlled cognitive depth |
| [Jack Experiment Whitepaper Version 1](Jack_Experiment_Whitepaper_v1.md) | Exploratory bounded empirical investigation using actual authorized providers; preserves project authority and accepted evidence |
| [Jack Data Whitepaper Version 1](Jack_Data_Whitepaper_v1.md) | Proposed optional out-of-context tabular analytics, statistics and forecasting; qualified computational providers and compact evidence |
| [Jack Optimize Whitepaper Version 1](Jack_Optimize_Whitepaper_v1.md) | Proposed optional constraint solving and optimization; independently checked feasibility and truthful solver status |
| [Jack Recycle Bin Whitepaper v1.3 — Transparent Pre-Execution Shadow Recovery](Jack_Recycle_Bin_Whitepaper_v1.3.md) | Owner-directed post-Version 1 future upgrade candidate; optional recovery of deleted and overwritten files, feasibility and implementation approval pending; no Omni release obligation |
| [Jack Orchestration Whitepaper v1.1 — Distributed Cognition, Deterministic Governance](Jack_Orchestration_Whitepaper_v1.1.md) | Post-Version 1 proposal for external coordination of independently governed runtimes; builds on existing optional Gateway v2, with future qualified cross-instance handoffs and adaptive cognitive resource selection |
| [Jack Orchestrator Whitepaper v1.0 — Composable Cognitive Architectures](Jack_Orchestrator_Whitepaper_v1.0.md) | Owner-directed future native flagship agent; independently contextualized logical child calls, kernel-directed endpoint coordination and result-only parent projection; not implemented and not a Version 1 gate |

## Related deferred architecture outside this directory

- [Jack Organizer Whitepaper v1.0](../Jack_Kernel_Organizer_Whitepaper_v1.0.md) — proposed non-destructive filesystem organization; implementation and qualification outstanding.
- [Environmental Cognitive Engineering Whitepaper v1.1](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md) — deferred task environments, capability discovery and on-demand documentation; not an active Version 1 requirement.

For the current runtime and release status, see [Technical Facts](../../FACTS.md), [Qualification](../../QUALIFICATION.md) and the [Version 1 roadmap](../Governing-Build-Documents/Roadmap_To_Open_Source_Version_1.0.md). When reviewing future architecture, verify the current Main commit and read the relevant whitepapers in full; disclose stale snapshots or partial coverage.

**Future exploratory experiment:** [Endless Context §17.1 — stable turn identity and retired Agentic Memory retrieval](Jack_Endless_Context_Whitepaper_v2.0.md#171-exploratory-experiment--retrieve-retired-agentic-memory-through-stable-turn-identity). Prefer a Jack-owned deterministic baseline, with optional semantic discovery and AnythingLLM only as a comparison. No current release requirement or dependency is created.

Keep test reports and experimental evidence separate from governing policy. Production adoption requires evidence and explicit owner approval.

**Aku-informed implementation foundation (December 30, 2026):** [Environmental Cognitive Engineering §19](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#19-december-30-2026--aku-as-a-working-reference-for-self-building-cognitive-capabilities), [Orchestrator §11](Jack_Orchestrator_Whitepaper_v1.0.md#11-aku-derived-implementation-foundation), [Native Tools §11](Jack_Native_Tools_Whitepaper_v1.0.md#11-environment-first-native-capability-implementation) and [Evolution's operational improvement section](Jack_Evolution_Whitepaper_v1.0.md#operational-improvement-through-icm--december-30-2026) now identify the demonstrated environmental framework as the starting point for these proposals. Reuse narrow host-mediated capabilities, role maps, atomic consultations and reviewed environment improvements; preserve existing deterministic contracts and independent operation. No new release gate.

**Ecosystem release direction (December 31, 2026):** Aku front-runs Jill; intended public sequence Aku → Jill → Jack. See [ECE §19.2](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#192-aku-front-running-jill--beta-qualification-reference-december-31-2026) for the pinned beta evidence, limitations and independent responsibilities. This is a release direction, not a dependency, release authorization, or change to Jack's governing build order.
