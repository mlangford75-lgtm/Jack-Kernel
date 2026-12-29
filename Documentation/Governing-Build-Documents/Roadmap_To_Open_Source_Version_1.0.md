# Roadmap to Open Source Version 1.0

**Jack Kernel — Programmable Cognition, Deterministic Control**

**Release-closure roadmap | December 23, 2026 | Owner-directed finish line**

**Status:** Governing release plan, not a release announcement or assertion of completed qualification. The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) and [Omni v1.7](Jack_Kernel_Omni_Whitepaper_v1.7.md), including incorporated requirements and owner directives, remain binding. This roadmap defines the finish line; Omni defines the remaining technical work. It creates no competing build program and waives no unfinished obligation.

**Governing rule:** Implementation claims belong in documentation. Benefit claims belong only in measurement.

## Abstract

Jack Kernel is a local-first, host-authoritative inference runtime operating between an independently installed harness or application and an authorized model backend. Probabilistic cognition may propose; deterministic software must dispose at the boundaries it actually owns. Jack is a kernel, not an agent, model, harness, operating system or replacement executor.

The objective is now completion, not feature expansion. Version 1.0 must give independent users a finished, identifiable and reversible release with an explicitly supported surface, a reproducible installation path, qualification of the core harnesses, demonstrable authority and integrity, and honest evidence of capability and cost.

The release does not depend on inventing a new concept or proving that Jack improves every model or task. It depends on finishing the approved work, preserving what already works, resolving demonstrated release-blocking defects and passing the finite acceptance gates below. Version 1.0 ships when those gates pass and the owner authorizes release.

## 1. Binding engineering discipline

Apply the permanent Building Philosophy throughout release closure:

- Do not invent friction. Correct discovered friction. Identify the actual obstacle, root cause and owning boundary before changing production behavior.
- Protect stable cognitive contracts, legitimate tool access, accepted evidence, successful native behavior, and existing security and recovery guarantees.
- Consider every correction universally across models, agents, harnesses and operating systems. Use a shared semantic principle and narrow qualified adaptations where appropriate; do not require one mechanism for dissimilar environments.
- Prefer proportional prevention and useful cognition over compulsory supervision, speculative restrictions or additional inference. Never weaken real security for performance or convenience.
- Do not mistake stochastic model errors, ordinary operational failures, slow productive work or external limitations for Jack defects.
- Reuse existing infrastructure; avoid arbitrary test quotas, repeated general audits, speculative redesign and requalification of unrelated established behavior without evidence.

The purpose is a more capable and reliable model-connected experience, not simply stricter mediation or lower token counts. All remaining Omni obligations, including existing qualification requirements, remain binding until evidenced closure or an expressly authorized disposition under their governing rules.

## 2. Freeze the Version 1.0 surface

The release scope is the existing owner-approved Omni program and retained qualified capabilities, not all code or whitepapers in the repository. Before final acceptance, publish a single exact scope record identifying:

- Included kernel capabilities, supported transports, operating modes and parameters.
- Native reasoning modes and the actual supported Agentic, Inspector, Coder and Debugger programs/profiles, including their separate role and lifecycle contracts.
- Core harnesses in Section 5, supported model backend interfaces, model classes where relevant, and operating-system scope.
- Included recovery, security, context handling, catalog/discovery and accounting behaviors, with applicable limits.
- Explicitly excluded, deferred, retired and experimental capabilities.

Existing approved work is in scope even if unfinished; code presence does not itself establish release support. Retired modes do not return to the build merely to meet stale tests.

All mandatory Omni obligations must be closed before release. Any proposed reduction requires an explicit owner-approved change under the existing technical acceptance rules, with the reason, affected requirements and remaining obligations recorded. No silent waiver, scope reduction or premature closure is permitted. Freeze discretionary expansion now; a later scope amendment requires owner approval and a precise impact analysis of the evidence and gates affected.

### 2.1 Explicit future work exclusions

The future-upgrade proposals — Jack Library (Disposable Library), Jack Native Tools, Jack Vision, Jack Verify, Jack Research, Jack Experiment, Jack Data, Jack Optimize, Endless Context and other separately proposed capabilities — are not Version 1.0 prerequisites. Their papers are design proposals, not available-feature claims. Existing deferred OPT-01 and CPU/core/thread optimization remain deferred on their governing terms. Previously implemented qualified capabilities are not removed merely because a related future paper exists.

The project does not need another tool, compulsory inference stage, memory redesign, new agent or generalized orchestration service to earn Version 1.0.

### 2.2 Jill — independent companion project

Jill is planned as the native companion harness for Jack Kernel Version 1, with standalone operation and cooperative integration. The owner intends a nearly simultaneous launch: Jill first announces the forthcoming Jack release, followed shortly by Jack. Both remain independently operable and independently releasable, with no runtime dependency. [Omni §23](Jack_Kernel_Omni_Whitepaper_v1.7.md#23-universal-native-harness-cooperation--owner-directed-version-1-integration-december-28-2026) defines the bounded universal native cooperation requirements. Before the coordinated companion announcement, qualify the shared supported interface and a useful end-to-end cooperative task; record the actual supported capabilities and limitations. Jill's unrelated feature milestones are not Jack acceptance gates, and no stock-harness target is replaced or waived. No present Jill capability or integration qualification is claimed.

## 3. The remaining build sequence

Follow the existing Omni v1.7 Section 5 dependency order. These are completion packages, not a claim that all listed implementation is missing or that earlier established evidence must be repeated.

| Package | Finish condition |
| --- | --- |
| 1. Priority 0 and mandatory defect closure | Complete all R-series/related mandatory dispositions, including durable recovery, model-independent continuity, structured outputs, terminal integrity and accounting. Preserve accepted effects and frozen artifacts. |
| 2. Stock harness and UATE qualification | Complete the six-core-harness program, including native execution, tool exposure/discovery, transport and authority. Independent safe work may proceed concurrently. |
| 3. Dynamic Reasoning and context measurement | Complete qualified native rolling, PCA/BCI, independent reasoning/output budgets, accounting and passive Context Monitor requirements; preserve truthful conventional fallback. |
| 4. Remaining agent lifecycle work | Complete approved Coder-Hybrid and Debugger/Deep requirements without collapsing roles or creating another orchestrator. |
| 5. Dependency-proven retirement | Complete approved retirements and migration without removing active shared dependencies or useful capabilities. |
| 6. Combined acceptance and release | Close all retained technical requirements, qualify a pinned candidate, assemble the release evidence and perform Sections 4–11. |

Use previous evidence where the relevant contract, candidate behavior and conditions remain equivalent and traceable. Qualify changes at the affected boundaries; conduct final combined acceptance on the pinned release candidate. Repair only evidenced material defects, credible security/integrity exposures and mandatory missing behavior. Do not restart the completion program when an unrelated correction is made.

## 4. One independent golden path

A single primary installation path must work end to end for someone unfamiliar with Jack on a machine other than the developer's.

1. Install public prerequisites and obtain the pinned candidate.
2. Start Jack, select a supported backend/model and a supported program.
3. Connect a qualified stock harness using the normal user workflow, including Harness Launcher where applicable, or run the separately documented server-only path.
4. Complete a representative first task and independently verify its result.
5. Diagnose and recover from representative setup issues using public documentation and user-visible messages.

Record exact versions, operating system, commands or configuration, actual result, elapsed time from download to useful completed task and material limitations. The evaluator must use public documentation alone, without the author's private configuration, credentials, captures or implicit local knowledge.

Defined setup failures include backend unavailable, model not loaded, port fallback/conflict, harness not found and incompatible version. A developer-only installation or a synthetic proxy test alone does not qualify the golden path.

## 5. Mandatory core harness qualification

A published support matrix alone is insufficient. **Each owner-approved core harness must have a defensible live qualification disposition before Version 1.0.** The existing December 21 qualification sequence is retained.

| Core harness | Required release qualification target |
| --- | --- |
| Pi | Stock CLI connection and supported native workflows |
| Codex | Stock CLI, ordinary local launcher and supported Responses interface |
| JanAI | Actual approved CLI/Desktop interfaces, separately evidenced as applicable |
| OpenCode | Stock supported connection and tool workflows |
| Odysseus/PewDiePie | Stock supported interface under the existing approved scope |
| AnythingLLM | Stock Desktop/user-facing interaction and separately evidenced headless/API behavior where supported |

All six remain mandatory targets unless the owner explicitly amends the existing core scope with a documented rationale and the applicable technical disposition. A missing installation, failed test, skipped interface, or lack of evidence is not a pass. An independently verified external limitation may qualify a specifically bounded support claim under the governing acceptance rules; it does not excuse an unresolved Jack-owned defect. Do not substitute a mock client, wrapper replay or direct backend call for required stock-harness testing.

### 5.1 Representative live coverage

For each applicable supported program/transport, qualify:

- Ordinary launcher or supported connection, defaults, metadata, actual backend/model selection and effective reasoning parameters.
- Streaming and nonstreaming behavior where supported, structured/native tool execution, real permissions, normal tool catalogs and discovery, authorized file operations and independently verified artifacts.
- Sequential and parallel tool proposals/results under the actual harness delivery semantics; authentic pre-execution rejection, operational failure, unknown outcome and authorization denial.
- Multi-turn continuity, applicable Agentic Memory and context retirement, exact evidence ownership, ordinary follow-up requests and real caller history presentation.
- Applicable specialized role authority, interruption, recovery/handoff, concurrency and session isolation.
- Relevant MCP, web, vision and executor capabilities under the retained Omni coverage. Do not advertise a capability the stock harness does not offer.

Use representative weak and stronger local models to expose integration friction and evaluate useful work, not to impose model-specific fixes or assume a weak model can solve every task. Honor the retained model/backend/OS acceptance requirements. Verify actual artifacts and state; a clean process exit, HTTP 200, model claim or tool-call count alone is not completed work.

Normal interactive use, APIs and diagnostic replays have distinct evidence scopes. Qualification must include ordinary stock-harness operation; controlled API or proxy experiments supplement but do not replace it. Jack adapts to the harness without upstream modifications or hidden direct-backend bypasses.

### 5.2 Published qualification matrix

Publish exact combination-level records with harness/version and interface; backend/version and transport; model, quantization and effective settings; agent/profile; operating system; candidate SHA and date; task/evidence link; known limits; and disposition (qualified, qualified with limits, experimental, unsupported, or not yet qualified).

A capability is supported only within its evidenced qualified matrix scope. Experimental code may remain labeled and excluded. Versions and profile-specific limitations must be visible to users. Support does not imply identical tool catalogs, permission models, visual capabilities or presentation across harnesses. Wider backend or OS support is only claimed when actually qualified; retained mandatory coverage is not waived by narrower marketing claims.

## 6. Preserve defining cognitive and integrity contracts

The following are release invariants, tested only at the applicable existing boundaries:

- **Native:** honor approved user/backend parameter ownership; do not introduce Agentic pruning, compulsory memory or prompt-based reasoning enforcement into Native.
- **Agentic and Inspector:** preserve current-turn-only native reasoning consumption for Stage-2 memory under its own approved contract. The memory stage always performs its existing distillation when applicable; no replacement of the frozen answer, accumulation of prior-turn memory sources, or invented empty-state shortcut. Flash retains its distinct contract.
- **Coder:** Architect remains read-only and independently designs; Coder evaluates the actual user request and owns implementation and final answer. Preserve separate stage sources and authorized handoffs; Coder retrospective memory processes only the current Coder-Coder native reasoning according to the selected profile.
- **Inspector and Debugger:** enforce real authorized read-only and report-only boundaries respectively, without restricting other legitimate investigation beyond their contracts.
- **Memory and K8:** preserve authenticated committed turns, genuine turn identifiers, exact answer/evidence integrity and eligible next-turn retirement. Use qualified recall where applicable; retain uncertain or unique evidence when safe retirement is unavailable. Flash remains lossless where required. Never confuse an opaque caller response with authenticated history; never manufacture a host identifier or encourage its imitation.
- **Recovery and continuity:** preserve successful siblings, useful partial work, settled effects, model-independent task identity and accounting. Do not replay effects, roll back correct work, invent success or terminate productive cognition merely because an intervention is available.

Apply the precise approved source and stage contracts in Omni and the runtime; this list does not rewrite prompts, alter profiles, require new inference or create an independent subsystem.

## 7. Security evidence proportionate to claims

At the release tag, Current Security Status must accurately describe the implemented and qualified protections and external boundaries. Real security requires attack tests as well as ordinary functional verification.

Minimum attack-test families:

- Credential access or exfiltration and restricted path/workspace escape.
- Unauthorized native operations, stage-authority violations and consequence-gate bypass attempts where applicable.
- Authority-ledger tampering, forged identity, replay and cross-session contamination.
- Prompt or tool-output attempts to expand authority.
- Mixed-batch failures and denials, verifying that independently valid work and accepted evidence remain intact.

Record expected denial or containment, actual results, log/ledger evidence, independent state checks where available and effects on legitimate work. Use disposable authorized fixtures and verified real boundaries. Distinguish task-compliance mistakes and stochastic failures from security violations.

Jack is not a universal OS sandbox, a shell-effects oracle, or proof of physical execution. Native execution belongs to the real executor; claims must remain scoped to actual qualified controls. No known unresolved release-blocking authority bypass, credential exposure, data-loss, context-corruption or integrity defect may be hidden by scope wording or a passing overall test count.

## 8. Controlled measurement of Jack's contribution

Evidence of correct operation is mandatory. A causal benefit claim is optional and must be earned; a rigorous no-benefit-claim release decision is allowed only if the technical and operational gates otherwise pass. Do not use private pilots or uncontrolled comparisons as causal claims.

### 8.1 Native paired comparison

| Arm | Configuration |
| --- | --- |
| A — Default | Same model, stock harness, default reasoning, no Jack |
| B — Reasoning matched | Same model and stock harness, effective backend reasoning and other relevant controls matched to Jack Native, no Jack |
| C — Jack Native | Same model and harness with Jack's applicable mediation, recovery and controls; effective settings matched to B |
| D — Optional | Jack with ACG disabled, if a supported equivalent configuration is available and security/authority are preserved |

B minus A estimates the setting effect; C minus B estimates the incremental Jack Native effect under matched conditions; C minus A represents the combined user-facing gain. ACG's individual contribution remains unmeasured without a credible matched ablation. Security must not be disabled merely to make a measurement possible.

### 8.2 Direct capability and staged-program comparisons

Use comparable direct-model chat/inference, Jack Native without harness where useful, stock harness and Jack-connected workflows on representative tasks. For artifact tasks, use equivalent requirements and compare actual rendered or functional results, separating delivery/tool overhead from the model's demonstrated raw capability. Log unavoidable differences in system instructions, tools, artifacts, sampling and settings; do not attribute unmatched differences to Jack.

Agentic, Inspector and Coder programs are distinct cognitive programs, not merely reasoning-effort settings. Compare their end-to-end outcomes against competent authorized baselines, accounting for all stages, inference, tool execution and overhead. Do not claim that a staged-agent benefit is caused by any one component unless a meaningful controlled comparison isolates that component.

### 8.3 Pre-register the experiment and decision rule

Before measurement, record task set and held-out split; exclude tuning tasks from the measurement set; model/quantization, versions, effective rendered settings and authority; workspace fixtures; independent task oracle; measurement method; repetitions sufficient for the question and stochastic variation; and a decision rule for supporting a benefit claim, releasing without one, or correcting a material defect.

Primary endpoints are correctness, usefulness and quality of completed work. Secondary endpoints are first-attempt success, effective recovery, unnecessary repetition, single-request resident prompt/context usage versus cumulative token volume, latency, throughput, concurrency, total inference/tool cost, useful retained knowledge and legitimate task access. Measure real backend-bound requests; do not substitute nominal capacity for observed occupancy or faster failures for quality.

Report timeouts/incomplete handoffs, failures, uncertainty and unfavorable outcomes. Use relevant matched comparisons rather than arbitrary campaign sizes. The decision rule precedes results; never cherry-pick a denominator. A release claim may not exceed evidenced model, harness, task family and cost scope. Until causal evidence supports more, describe ACG as implemented with scoped automated evidence and bounded operator observations, not a universal guarantee of recovery or quantified benefit.

## 9. Licensing and non-author documentation

**Owner-confirmed beta-to-release licensing policy (December 23, 2026):** Jack remains source-available under PolyForm Noncommercial License 1.0.0 during beta. Version 1.0 is intended to transition to an OSI-approved open-source license when beta ends, subject to the owner's explicit license selection and release approval. This roadmap describes the intended future release, not the current beta licensing status. Do not change LICENSE or commercial terms prematurely. R8 requires the final chosen license and related notices to be consistent before tagging Version 1.0.

License clarity is a pre-tag blocker. Identify the exact chosen license in LICENSE using full canonical text in machine-detectable form; ensure COMMERCIAL_LICENSE.md, NOTICE, README and required third-party notices accurately describe the intended and actual licensing arrangement. Do not silently select or change the license or commercial terms. The owner must approve the final arrangement and resolve inconsistencies; a scanner result is not a legal determination. A non-author and an automated scanner should be able to identify the open-source license and any separate commercial terms promptly.

Minimum public documentation:

- Getting Started and the stranger-tested golden path.
- Operation Guide, Compatibility/Qualification Matrix, configuration, supported profiles and known limitations.
- Troubleshooting for defined failure states.
- Plain-language concepts and architecture diagram: kernel, stage, authority, evidence, packet, commit and disposable cognition.
- Security model, verified boundaries, limitations and reporting route.
- License terms, changelog, known issues, installation and upgrade/rollback instructions.

Explicitly label implemented, qualified, experimental, retired and proposed functionality. Future whitepapers are not available-feature documentation.

## 10. Stability and release mechanics

- Pin exact candidate, dependencies/runtime and rollback point; pass applicable existing CI and combined deterministic/security/connection/portability gates.
- Record all remaining technical requirement dispositions and known issues with severity, workaround and evidence. No unresolved mandatory defect may remain concealed in a passing aggregate.
- Document migration from the last published package, breaking changes and supported configuration. Define future major/minor/patch policy and applicable deprecations.
- On explicit owner approval, publish a tag and release artifacts corresponding exactly to the qualified code and documentation; include artifact identification and checksums where distributed as packages, release notes and changelog.
- Provide issue/security-reporting channels and honest support expectations, including solo-maintainer limits.
- Retain release evidence and rollback instructions. Archive formally closed governing work only when authorized; preserve the permanent charter and all evidence lineage.

The current development milestone, experimental commits, Main promotions and public release tag are distinct. Documentation publication is not a package release. No tag, merge or release is authorized by this roadmap alone.

## 11. Finite release acceptance checklist

Every required gate below must have linked, independently checkable evidence or an explicitly permitted owner-approved disposition. No unchecked item is implied complete by this document.

| Gate | Acceptance condition |
| --- | --- |
| [ ] R1 — Scope | Written frozen surface and exclusions; all mandatory Omni obligations closed under governing acceptance rules. |
| [ ] R2 — Core harnesses | Pi, Codex, JanAI, OpenCode, Odysseus/PewDiePie and AnythingLLM each qualified within required scope or expressly dispositioned under Section 5; published matrix with exact evidence. |
| [ ] R3 — Golden path | Independent non-author installation and correct first task from public docs alone; reproducible evidence. |
| [ ] R4 — Cognitive integrity | Applicable native/staged contracts, frozen answers, current-turn distillation, qualified K8 retirement, identity, recovery and continuity verified. |
| [ ] R5 — Security | Current Security Status matches candidate; attack tests and legitimate-work preservation verified; no unresolved mandatory security/integrity defect. |
| [ ] R6 — Benefit and honesty | Pre-registered reasoning-matched measurement and bounded claims, or explicit owner-approved no-benefit-claim decision; direct/staged quality acceptance still met as required by Omni. ACG wording stays within evidence. |
| [ ] R7 — Stability | Applicable CI and existing release gates pass on pinned candidate; no known unresolved release-blocking authority, data-loss, context-corruption or mandatory behavior defect. |
| [ ] R8 — Licensing | Canonical license, commercial relationship, notices and README consistent; owner-approved clarity and machine-detectable license. |
| [ ] R9 — Documentation | Public guides, conceptual diagram, limitations, status labels, issue/known-issue records, migration, versioning and rollback ready. |
| [ ] R10 — Release | Owner approval; exact candidate tag/artifacts, changelog, checksums as applicable, support and security paths; final evidence linked and formal closure recorded. |

### 11.1 Stop rule

Once R1–R9 and all retained mandatory technical acceptance requirements are satisfied, obtain the owner's explicit approval and complete R10. Further test campaigns or redesign are not prerequisites unless new evidence establishes a material release-blocking defect, credible security/integrity issue or unmet approved requirement. Existing evidence must not be disregarded merely to accumulate additional tests. After release, newly discovered issues follow normal maintenance and versioning; separately proposed capabilities belong to future programs.

## 12. Explicit non-goals

Version 1.0 does not require qualification of every existing or future harness or backend, cross-platform parity outside the approved scope, universal model-quality improvement, mass-market onboarding, speculative edge-case repair, a new memory system or the implementation of the future tools. It does not require elimination of labeled experimental code that is safely excluded from release claims. It does require the actual core harnesses and all retained mandatory work, not merely the easiest paths.

## 12.1 Long-term objective — infrastructure for distributed intelligence

**Jack's long-term purpose is to become the dependable execution and inference layer through which a highly capable intelligence can coordinate models, harnesses, agents and tools to accomplish substantial real work.** The coordinating intelligence could be a human, an orchestration agent, a more capable future model, or an artificial general intelligence (AGI) if and when such a system exists. Jack is not itself that intelligence. It does not replace the coordinator's judgment, the models' cognition or the harnesses' executor ownership.

A coordinator could divide a complex objective into concurrent authorized tasks, select suitable computational or cognitive resources, dispatch work through one or more independent Jack instances, receive compact results and attributable evidence, assess progress, and direct subsequent work. A small local model could perform a narrowly scoped implementation task while a stronger model independently investigates dependencies or evaluates an artifact. Specialized future Jack Tools may provide deterministic computation or optional dedicated intelligence where useful. This is a vision of coordinated capability, not an assumption that every task needs multiple models or agents.

### Distributed deployment and economics

The coordinator, Jack Kernel, inference backend and harness/execution environment need not share a process, machine or location. Multiple Jack instances may operate concurrently across appropriate physical or network boundaries. The long-term architecture should allow work to scale by adding or replacing capable resources rather than concentrating every responsibility in a single model, machine or agent. This builds on model-independent task continuity and the separation of cognition, governance and native execution.

The project owner reports having already operated an LLM-driven coordinating agent on a separate machine without direct access to a guarded server, with Jack, the model backend and the harness each on their own physical machine: four separate machines in total. The owner also reports concurrent separate Jack instances and good operation on comparatively affordable hardware. These are valuable operational observations, not independently reproduced security, throughput, hardware-minimum or cross-instance state-isolation claims. Preserve the observations as a foundation for later reproducible evidence; do not redesign working deployment solely because a hypothetical concern exists.

Jack's role as a relatively lightweight mediation layer may allow model inference to remain on hardware suited to its computational requirements while kernel and harness workloads run independently on appropriately sized, less expensive machines. Actual hardware requirements, throughput, latency and capacity must be measured in the relevant deployment before making specific performance or affordability claims.

### Complementary security for intelligent execution

**Jack is complementary to standard security techniques, not a substitute for them.** Operating-system identities, filesystem permissions, network segmentation, firewalls, authentication, least privilege, sandboxing, secret management and executor-native approvals remain essential. A distributed deployment can retain those protections and also place independent Jack mediation between a coordinating intelligence and authorized model-connected activity. Conventional controls principally govern what a process, network endpoint or user is permitted to access or execute. Jack's distinct contribution is to govern represented model operations and their cognitive and transactional context before and during delivery, at boundaries it actually owns.

The combination is more important than any individual mechanism. The [Current Security Status](../../CURRENT_SECURITY_STATUS.md) and governing technical requirements describe the following existing design families and their actual implementation/qualification limits:

| Complementary capability | Relevance to distributed intelligent work |
| --- | --- |
| Stage- and task-scoped authority | Distinguish what a selected cognitive role may propose or access from what the surrounding user, process or native executor is generally permitted to do. A plan, memory stage or model response cannot grant itself implementation authority. |
| Deterministic pre-release protection | Interpose qualified admission, StreamingIRQ quarantine and Canary/exact-match protections before represented outputs are released. Detect configured violations without treating arbitrary model thoughts or unconventional solutions as violations. |
| Credential isolation and DLP | Protect known registered credential values and qualified restricted resources at actual ingress, diagnostic and release boundaries. A coordinator need not possess executor credentials merely to direct an authorized task. |
| Represented-path, workspace and consequence controls | Apply actual qualified target checks and optional workspace policy; take the narrowest justified action on established security facts while retaining native sandbox and approval authority. |
| Source, policy and executable integrity | Verify protected source identity, selected executable/dependency bindings and policy transitions under their qualified contracts. Suspend or withdraw new authority when its basis is lost; do not rely on model assurances of integrity. |
| Authenticated decisions, outcomes and evidence | Bind represented proposals, admission decisions, actual reported outcomes, accepted results and relevant receipts to the owning task and stage. Distinguish a proposal from execution, rejection from a failed process, and known evidence from unobservable physical effects. |
| Safe recovery and continuity | Preserve completed work and independent siblings, maintain accounting and authority across valid model/stage transitions, and provide evidence-grounded ACG without requesting unnecessary elevation, renewing authority or replaying a completed operation. |
| Cognitive and context integrity | Protect frozen answers, source-only memory, role separation, genuine host-owned identifiers, authenticated historical projection, eligible evidence retirement and recoverable unique knowledge. Prevent context or presentation changes from becoming an unintended authority or integrity channel. |

This is defense in depth specifically adapted to model-connected work: the operating system and network can deny unauthorized access; the native executor can enforce real effects; Jack can govern the represented operation in light of its authenticated task, role, evidence, policy and lifecycle. The intelligence remains free to pursue legitimate solutions. No protection is universal outside its qualified boundary, and Jack does not become a network firewall, operating-system sandbox, general shell-effects oracle or guarantee of physical execution.

The owner's four-machine deployment illustrates the intended practical benefit: a coordinating agent without direct access to the guarded server can still direct authorized work through independently deployed resources. Record topology, permitted network paths and actual successful operations. Where evidence is used to support a security or distributed-operation claim, qualify the relevant positive and negative access paths, identify versions, models, harnesses and environments, and distinguish network-enforced isolation from Jack-enforced mediation. Document actual CPU/RAM and workload measurements before publishing affordability or performance figures. These are evidence requirements for claims under the existing acceptance framework, not compulsory new Version 1.0 deployment tests.

The long-term differentiator is **the integrated combination of programmable cognition, deterministic mediation, proportionate security, authenticated evidence, context efficiency and continuity across independently replaceable resources**. Individual permissions, logging, sandboxing or gateway features may have partial equivalents elsewhere. The project aims to offer a coherent capability that is not meaningfully available merely by combining a conventional LLM and a harness. Comparative uniqueness or superiority remains a hypothesis until supported by a fair, scoped evaluation; no categorical claim that competing systems lack these controls is made.

### Trust and coordination

As the coordinating intelligence becomes more capable, the importance of independent deterministic authority, evidence integrity and correctly attributed results grows rather than diminishes. A coordinator can propose tasks without thereby gaining credentials, workspace access, additional execution authority or permission to cross network boundaries. Each instance must retain applicable task, stage, evidence, accounting and executor ownership. Network and host isolation must be enforced by the systems that actually control those boundaries; Jack must never claim authority over an unmediated path. Deliberate state sharing or cross-instance coordination must preserve the real ownership and integrity of the affected resources. No speculative common ledger, global scheduler or new compulsory supervisory subsystem is authorized.

The architectural aspiration is not to restrict a capable intelligence through unnecessary cognitive intervention. It is to remove avoidable operational friction, make legitimate capabilities readily usable, preserve useful work and enable large-scale cooperation within real authority boundaries.

### Intelligence, authority and public trust

The future of intelligent systems depends on distinguishing **trusting an intelligence from trusting the infrastructure through which that intelligence acts**. As models become more capable and are entrusted with more consequential work, reliance on behavioral instructions or the model's willingness to comply cannot substitute for independently enforced authority. Training and guidance can promote good judgment, but a request to behave correctly is not itself a security control.

The architecture separates three responsibilities:

- **Intelligence:** understand objectives, exercise judgment, formulate plans and propose useful operations.
- **Governance:** establish and enforce independently owned, deterministic authorization and integrity decisions within the boundaries actually controlled.
- **Execution:** carry out authorized operations through qualified native executors and standard host, network and application security.

Increasing cognitive capability should not automatically confer increasing authority. A human or advanced intelligence can direct complex distributed work while the real owners of resources continue to determine which actions are authorized. Models may be replaced or improved without requiring organizations to abandon established security boundaries. Deterministic enforcement must itself be independently verifiable; no enforcement layer deserves blind trust merely because it is deterministic.

Security should enable capability rather than obstruct legitimate work. A capable intelligence that cannot safely be connected to useful resources has limited practical value. Conversely, trustworthy and convenient mechanisms for authorizing meaningful work may expand the responsibilities people are willing to delegate. Unnecessary friction invites users to bypass protections; the goal is to make legitimate, productive operation the natural path, while preserving real security. This is the practical connection between Jack's architecture, adoption and its long-term social value.

**Do not require people to trust artificial intelligence blindly. Give them infrastructure that allows intelligence to accomplish extraordinary work without requiring blind trust.**

This is an architectural and societal objective, not a claim that all safety problems are solved or that governance alone guarantees correct outcomes. Adoption, independently reproducible security evidence, usability, interoperability and preservation of useful cognition remain necessary to realize it.

**Version 1.0 is the foundation for this vision, not a promise to deliver AGI, a general distributed orchestration system, all future tools or a new deployment qualification program.** The finite R1–R10 release gates, existing Omni obligations and stopping rule remain exactly as stated. Later expansion requires separate owner approval and evidence-driven engineering.

## 13. Conclusion

Jack Kernel's finish line is no longer an expanding list of concepts. It is completion of the established program, qualification of the core harnesses, preservation of working cognition and evidence, a reproducible user experience, demonstrated security within real authority boundaries, honest measurement and an identifiable open-source release.

**Finish the existing work. Protect what works. Correct discovered friction. Qualify the supported surface. Ship when the gates pass.**

The roadmap is complete when the checklist is evidence, not intention.
