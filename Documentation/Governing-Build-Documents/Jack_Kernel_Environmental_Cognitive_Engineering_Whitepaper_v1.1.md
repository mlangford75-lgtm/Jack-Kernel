# Jack Kernel — Environmental Cognitive Engineering and Progressive Tool Discovery
## Whitepaper v1.1 | December 24, 2026

**Concept origin: Jonathan Langford, Lead Architect, Jack Kernel.**
**Disposition: deferred future development; documentation only.**

## Abstract

A model should be able to enter, navigate and, within authorized improvement work, engineer an inspectable cognitive environment. ICM expresses reusable cognition and operational capability through folder structure, concise contracts, executable tools, verified artifacts and progressive context delivery. Jack supplies deterministic control, actual authority, routing, protected role selection and continuity; models perform cognition. Environmental architecture complements UATE, ACG and Jack's existing memory and context contracts rather than replacing them. The practical reference is Aku's working, self-building ICM environment; it demonstrates mechanisms that can be adapted without requiring Aku, a particular directory layout, or a rewrite of Jack.

## 1. Motivation and experimental evidence

The December 24 exploratory Pi sessions used an Agentic Balanced directory containing README.md, Stage1.md and Stage2.md. Explicit README navigation succeeded after relative-path recovery. Merely routing to the directory did not reliably trigger instruction discovery, even on a file-writing task. A general orientation instruction triggered discovery attempts but one run repeatedly confused Windows and Unix paths, despite successful directory listings. Renaming README.md to AGENTS.md was followed by accurate tool-free identification of the two cognitive roles. This supports environmental orientation in the tested Pi configuration, not universal automatic discovery.

Stage 2 was not reliably discovered or followed. One continuous-session trial reconstructed multiple earlier tasks and added unsupported details. A fresh trial supplied a planned HTML task as native reasoning; the model treated that source as executable instructions and wrote HTML rather than distilling it. Neither trial demonstrated retrieval of Stage2.md. These observations establish the need to preserve deterministic cognitive and operational boundaries; they do not establish a defect in the existing Jack memory implementation or prove that folder engineering cannot work.

No controlled comparative performance measurement, cross-harness qualification or production implementation has been completed. The most promising initial application is task-performing specialty agents and tool discovery, not replacement of approved Agentic Memory.

## 2. Architectural thesis

Separate environmental cognitive knowledge from deterministic execution control. A model may navigate a folder, consult instructions, examples and references, and choose an appropriate capability. Jack routes the model to its assigned environment and exposes actual authorized capabilities through existing mechanisms. Jack should not duplicate or reconstruct the cognitive documentation merely to implement navigation. Native harness discovery may be used where qualified; a minimal orientation or explicit map reference may be necessary elsewhere.

The model's assigned cognitive environment is distinct from the user's task workspace. Routing must not silently relocate user artifacts, alter the user's working directory contract, or grant access to unrelated resources.

## 3. Environmental architecture: three primitives and a reusable factory

```text
Jack_Tools/
  MAP.md
  AGENTS.md                 # optional harness-supported orientation
  Vision/
    README.md
    Examples.md
  Research/
    README.md
    References/
  Organizer/
    README.md
  Auditor/
    README.md
    Standards/
```

Names and layout are illustrative, not mandated protocol. The three structural primitives demonstrated in Aku and credited to [ICM Architect](https://github.com/RinDig/icm-architect) are:

- **Sequence:** numbered stages with explicit input/output dependencies; artifacts from a verified stage become the next stage's inputs. Numbering is a navigation cue, not proof of completion or automatic authorization to advance.
- **Shelf:** reusable peers, such as same-shaped specialist contracts, templates or domain references. Select the appropriate member; do not load the entire shelf.
- **Catalog:** a short stable routing map (AGENTS.md, CONTEXT.md or a generated index), pointing to actual capabilities without embedding their content payload.

A reusable factory supplies optional deterministic tools, templates and shared conventions/pitfalls. The model can author these as plain files in an authorized environment, then evaluate and admit a candidate revision through the appropriate owner. Stable references, executable tools, run-local artifacts and privileged kernel state are distinct. A one-file specialist is sufficient when one file solves the problem. Provide exact invocation and output expectations when useful; build larger environments only in response to real work. A simple task can skip the hierarchy. Prefer consistent descriptive headings and a deterministic index rebuild on actual changes, not a recursive document crawl or a new registry on each inference.

Example map (illustrative capabilities, not a claim of availability):

| Capability | Quick summary | Detailed guidance |
| --- | --- | --- |
| Vision | Inspect images and visual interfaces | Vision/README.md |
| Research | Gather and evaluate supporting evidence | Research/README.md |
| Organizer | Organize files within permitted scope | Organizer/README.md |
| Auditor | Independently investigate and verify work | Auditor/README.md |

## 4. Progressive discovery

1. Begin with the existing approved default tool exposure (read, write, edit, bash where supported and authorized).
2. Discover the concise map when a task requires additional capabilities; do not require a map read for ordinary successful work.
3. Select a relevant capability and inspect only its necessary documentation.
4. Invoke through the actual supported tool or specialty-agent interface.
5. Return useful results and evidence to the owning task; retain reusable operational discoveries under existing memory rules.

The map should reflect the existing runtime catalog and effective availability, including user-added tools and harness-specific names where appropriate. Reuse UATE and ACG discovery, adapter and catalog mechanisms. Prefer deriving a session-appropriate map from existing authoritative metadata over a second registry. Documentation cannot make an unavailable tool callable. Do not invent tool names, schemas, successful invocation or authorization. A stale or unavailable map must not prevent ordinary work or bypass existing discovery and fallback.

## 5. Specialty agents as cognitive tools

A specialty agent can perform a bounded cognitive assignment rather than a single mechanical operation. Examples include visual inspection, research, independent audit and workspace organization. The calling task retains ownership of its objective, evidence, progress and accounting. The receiving model is replaceable at qualified inference boundaries and must satisfy existing capability and context admission rules.

A specialty environment may contain task-specific knowledge and procedures without forcing that knowledge into the primary agent's context. Jack may route to an appropriate configured model using existing qualified handoff mechanisms. No new scheduler, supervisor inference, delegation protocol or storage layer is presumed necessary. Avoid recursive delegation or duplicate effects through existing task and authority controls.

## 6. Security and cognitive separation

Environmental documentation is cognitive guidance, never operational authority. Jack must independently enforce actual tool, path, effect and task permissions. Organizer remains move/organize only, with no deletion or editing authority. Auditor or Inspector must not acquire mutation rights through instructions. Vision or Research receives only authorized inputs and capabilities. User-added documentation and external references must not elevate privilege, override protected roles or become authenticated evidence merely by being read.

Preserve source integrity, provenance, caller/task ownership, authorized workspace boundaries and existing recovery and accounting. Distinguish trusted installed guidance from untrusted user or external data using existing mechanisms. Do not add a new security layer unless a demonstrated gap requires it. Treat missing or conflicting instructions as a capability limitation; preserve independent useful work and report material blockers.

Stage 2 remains isolated, non-executing, source-only current-turn native reasoning distillation (Coder-Coder source only for Coder). Preserve frozen A1, host-owned receipts, K8 retirement, existing thinking controls and role-collapse protections. Do not give memory stages general tool access to implement folder navigation. No change to approved cognitive contracts is authorized by this paper.

## 7. Portability and efficiency

Use relative paths within the assigned instruction environment where supported; keep actual workspace paths and harness representations distinct. Qualify Windows and Unix path handling, spaces, native discovery, and tool adapters using actual operation. Avoid model-family-specific prompts or OS-specific policy when a shared solution works; permit narrow harness adaptation when evidence requires it. A harness that lacks native instruction discovery may use existing authorized discovery or minimal orientation, without imposing that mechanism on working harnesses.

Potential benefits are reduced initial context, lower tool-schema overhead, reusable specialist knowledge, easier auditing and extensibility. Potential costs are discovery latency, additional inference/tool calls, context growth, stale maps, role confusion and navigation loops. Measure net benefit rather than assuming that external files save tokens or that a larger model resolves navigation problems.

## 8. Future qualification plan

After owner authorization and appropriate completion of current priorities:

- Establish the current UATE baseline and identify reusable catalog, routing, authority and discovery mechanisms.
- Prototype a documentation-only map and one bounded specialty capability, preferably Organizer in a disposable workspace. Preserve ordinary default-tool behavior.
- Compare matched baseline versus map-assisted tasks with weaker and stronger models, supported thinking modes and actual harnesses. Include tasks needing no extra capability, tasks needing a specialist, unavailable capabilities, user-added tools, and stale or misleading documentation.
- Measure successful task completion, correct capability selection, first-attempt invocation, evidence fidelity, unnecessary reads/calls, input/output tokens, latency, context/cache effects and recovery. Inspect actual artifacts, not just model self-reports.
- Exercise negative authority cases, path escapes, misleading instructions, failed discovery and interrupted handoffs using existing security and recovery tests. Verify no unauthorized effects or loss of accepted evidence.
- Expand only when demonstrated useful. Preserve existing working behavior if benefit is unestablished. No arbitrary campaign size or universal performance claim.

## 9. Governance and disposition

The permanent Jack Building Philosophy and active Omni governing document remain authoritative. Correct discovered friction; do not invent friction. Reuse existing infrastructure, preserve useful work, enforce real security, maintain model independence and cognitive separation, and favor the smallest complete solution.

This proposal is recorded for future work, not a new Omni release gate or authorization to implement, redesign Agentic Memory, expand the current regression correction, or promote experimental changes to Main. Implementation and scope require subsequent explicit owner authorization. Existing UATE obligations remain binding and are not deferred by this proposal.

## 10. Related research and architectural distinction

Van Clief and McDermott, [Interpretable Context Methodology: Folder Structure as Agent Architecture](https://arxiv.org/abs/2603.16021), and the associated [ICM Architect](https://github.com/RinDig/icm-architect) project provide relevant independent architectural precedent. The project describes small routing catalogs, scoped folder contracts, stable reference material separated from run artifacts, sequential stages and cold-start walk tests. These principles are relevant to Jack's independently documented December 24 proposal. See the preserved [v1.0](Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.0.md) for its original formulation.

ICM emphasizes folder-mediated coordination for sequential, inspectable workflows; its project documentation recognizes that concurrency, automated branching and real-time multi-agent coordination require framework code. Jack instead uses environmental structure as a cognitive resource inside a deterministically controlled runtime. No ICM implementation dependency, wholesale workspace migration, or replacement of kernel orchestration is proposed. The research is architectural precedent, not proof of Jack performance. The paper's reported examples and exploratory observations do not establish comparative effectiveness on small local models or on Jack's harness matrix. Independently verify the paper's empirical details before relying on specific quantitative claims.

## 11. Three distinct knowledge domains

| Domain | Function | Integrity boundary |
| --- | --- | --- |
| Environmental knowledge | Discoverable instructions, capability maps, examples and specialist references | Guidance, not permission or proof |
| Acquired working knowledge | Consequential reasoning, discoveries, decisions and reusable operational knowledge | Existing Agentic Memory contracts; distinguish assumptions and established results |
| Authenticated operational evidence | Task ownership, actual authority, accepted receipts, frozen answers and durable progress | Jack-owned canonical state and existing settlement/recovery |

Do not conflate a model's description of an operation with authenticated execution. Do not store a second authoritative copy of task state in editable Markdown. A specialty's references must not become prior-turn memory or independently injected Stage-2 input. Preserve exact existing cognitive and evidence contracts.

## 12. Progressive context architecture

Give the five logical levels concrete jobs, as demonstrated in Aku's native ICM environment:

| Level | Function | Projection rule |
| --- | --- | --- |
| L0 — Entry | Selected role identity and small catalog | Deterministically deliver mandatory trusted orientation at the eligible receiving boundary; no chance-dependent first Read. |
| L1 — Routing | Relevant direct route to a capability or stage | Discover only when needed; accurately resolve actual capability and path. |
| L2 — Contract | One responsibility, inputs, process, outputs, check | Selected scoped role/stage only; distinguish working inputs from reusable references and explicitly indicate irrelevant material. |
| L3 — Factory | Deterministic scripts, templates, shared reference knowledge | Invoke known authorized tools directly; load only necessary reference material. |
| L4 — Working | Current task artifacts, accepted outputs, plans, evidence | Preserve durable source identity and refer to the current accepted revision; do not replay everything into every child. |

These are functions, not required folders, inference stages or hard token budgets. A map or role goal need not become an additional inference. Reuse existing authenticated projections and native discovery, separate instruction root from workspace, keep stable prefixes where practical and preserve mandatory guidance at valid continuation boundaries. In ordinary work, choose the shortest usable path. No fixed 8,000-token limit or new context subsystem.

Jack's complementary context strategy is to prevent unnecessary context consumption, preserve consequential knowledge, and manage remaining context adaptively:

| Mechanism | Purpose |
| --- | --- |
| UATE | Avoid unnecessary tool exposure |
| Environmental discovery (proposed) | Avoid loading irrelevant cognitive instructions |
| Agentic Memory | Preserve consequential working knowledge |
| K8 retirement | Retire eligible redundant tool history at the approved boundary |
| Protected Context Anchoring | Protect essential context |
| Dynamic Reasoning | Manage qualified inference resources |
| Model-independent continuity | Preserve useful progress across valid model transitions |

This is a conceptual integration, not a claim that every listed mechanism has completed qualification. No existing retention, accounting, inference or security obligation is superseded.

## 13. Portable cognitive applications

Investigate whether users can create and distribute a specialty environment independently of a particular model or kernel source modification. A minimal package could describe its purpose, invocation, expected inputs and outputs, limitations, references and examples. Its map entry should point to actual available capabilities, derived from existing authoritative catalog metadata where feasible. A package's claims about tools, permissions, model requirements or results do not establish them. Jack validates actual availability, receiving-model capability, context and authority at existing boundaries. No arbitrary executable package format, new registry, automatic privilege grant or unqualified delegation is authorized.

## 14. Research design and acceptance

Use the existing qualification infrastructure after explicit implementation authorization. The following are research questions, not new release gates.

- Cold-start navigation: in a fresh session with no prior knowledge, can the model locate the correct capability, read its necessary guidance, perform the assignment and report verifiable results? Compare native entry discovery, minimal orientation and existing discovery. Record actual reads and calls; self-reported awareness is insufficient.
- Progressive exposure: compare current qualified UATE baseline with map-assisted discovery, holding task, authority, model, sampler, context, thinking mode and harness constant. Include tasks that need no extra tool, one specialist, multiple capabilities, or an unavailable capability.
- Cognitive portability: compare representative 2B–9B local models, larger local models and frontier models where available, across supported harnesses and thinking-on/off modes. Pin model versions and configurations; distinguish harness navigation defects from model behavior.
- Portable specialty environments: begin with one bounded Organizer assignment and a disposable workspace. Verify useful artifact outcomes and actual no-delete/no-edit authority. Add other specialties only after demonstrated need and benefit.
- Deterministic containment: exercise misleading instructions, stale maps, unavailable tools, path escapes, role confusion and interrupted handoffs. Verify actual authority, independent useful work, receipts, frozen answers and continuity using existing boundaries.

Measure task correctness and completion, first-attempt capability selection and invocation, unnecessary reads and calls, retries, evidence fidelity, unauthorized effects, input/output tokens, peak context, prefill/cache behavior and end-to-end latency. Report discovery overhead and failures, not only successful cases. Use matched workloads and repeat stochastic trials sufficiently to characterize variability without arbitrary campaign targets. No mandatory speedup or universal model success threshold is presumed. Retain the current path where benefit is not established.

## 15. Architectural vision and revision disposition

Jack is a model-independent cognitive operating environment combining discoverable knowledge, specialized cognitive capabilities, adaptive context management and deterministic execution control. Models perform cognition; environmental structure supplies knowledge; Jack owns authority, task continuity and authenticated operational evidence.

**Programmable Cognition, Deterministic Control.**

v1.1 expands the preserved v1.0 proposal with related research, knowledge-domain separation, progressive context architecture, portable cognitive applications and a comparative research plan. It does not authorize implementation, alter Omni priorities, introduce release gates or change Agentic Memory. The permanent Building Philosophy remains authoritative.


## 16. December 28, 2026 — ICM-informed architectural opportunity for Jack

**Owner-directed documentation of future opportunity; not implementation authorization or an additional Version 1 gate.** This addendum records the design insights obtained during the Jill ICM architecture review. It supplements, rather than replaces, the existing environmental proposal. All preceding sections and governing contracts remain intact.

### 16.1 Native cognitive environments, not a new agent framework

The consequential lesson from Interpretable Context Methodology (ICM) is that a human-readable organization of knowledge, role contracts, maps, references and working artifacts can perform much of the cognitive coordination otherwise expressed in application code. Jack's independent December 24 Environmental Cognitive Engineering design already anticipated this distinction. Its opportunity is to use environmental structure as a cognitive resource within its universal inference kernel, not to become a filesystem orchestrator, mandate an ICM user workspace or imitate a harness.

A permanent instruction environment must be independent of a user-selected working directory. A short, appropriate entry map may orient the model; deeper contracts and references should be discovered only when needed. Do not make ordinary successful tasks read a hierarchy, duplicate the native tool catalog in Markdown, or rely on a model finding mandatory instructions by chance. Use qualified native discovery or a minimal host-supplied, source-identified orientation at appropriate stage boundaries. A contract's presence on disk is not proof that the model received or understood it.

Separate:
- **Deterministic kernel services:** actual task/stage selection, model/endpoint admission, inference and context projection, authority, evidence, accounting, recovery and valid transitions.
- **Environmental cognitive resources:** reusable role guidance, capability maps, examples, skills and reference knowledge.
- **Task-local working artifacts:** current objective, inputs, results, accepted progress and authorized outputs.
- **Probabilistic cognition:** the model's interpretation, problem solving and use of actual available capabilities.

Keep maps concise and links resolvable. Preserve native instructions independently of moving workspaces and preserve user-owned modifications. Neither environment text nor a role definition grants execution authority.

### 16.2 Prevent context consumption before managing it

Environmental discovery supplies an upstream complement to Jack's established context strategy:

| Mechanism | Complementary responsibility |
| --- | --- |
| UATE (existing binding program) | Expose the small approved core tool set and discover actual additional authorized capabilities |
| Environmental cognitive guidance (proposed) | Avoid loading detailed irrelevant role and capability instructions |
| Agentic Memory (existing protected contract) | Preserve consequential current-turn native reasoning under the applicable role contract |
| K8 and Protected Context Anchoring | Retire eligible redundant evidence at the approved boundary while protecting essential context |
| Endless Context and EC-0 (separate proposed capabilities) | Selectively restore authorized historical information, with governed fallback where applicable |

Do not confuse avoiding initial context load with retiring information already projected. A folder map does not itself reduce accumulated history, establish recoverability or authorize forgetting. Keep durable evidence and active context distinct. Reuse existing projection, cache, accounting and recovery mechanisms; avoid a competing memory subsystem. Admit only the needed instructions and references; measure whether added navigation/inference overhead outweighs savings. Preserve the current behavior when benefit is unestablished.

A later environmental implementation should favor stable source identity and scope for selected guidance, reproducible provenance and verified availability, rather than repeated full prompt construction or mandatory file reads. Load necessary guidance deterministically where authorized; leave discretionary discovery to the task-performing model. Use version/hash information only where it supports actual integrity, staleness detection or cache correctness. A digest is not a claim of factual correctness or recoverable content.

### 16.3 Portable cognitive applications and optional Jill cooperation

A specialist can be described by a small, inspectable cognitive contract and only the references required for its job. A new role need not require a new compiled agent class, permanent process, unique model or kernel source change. A task-performing model can use a suitable scoped role in ordinary operation; independent inference, concurrency or a separate endpoint is appropriate only when the work genuinely benefits from it and the receiving boundary is qualified.

Investigate portable specialty environments that can be created, previewed, edited, selected and reused in independently capable harnesses. Jill's owner-directed **Create an Agent** product feature is a natural authoring surface, not a Jack runtime prerequisite. Its output should be portable guidance, not implicitly executable code or a second authority model. A Jill-created auditor, researcher or visual specialist could be used through other compatible harnesses when the corresponding Jack interface is qualified. Jack should not depend on Jill's layout, UI, specific filenames, a particular model family or a particular operating system.

Reuse existing task identity, capability admission, caller ownership, evidence transfer and accounting at actual supported handoff boundaries. The caller retains its objective and accepted progress. Confirm receiving context/model capability and intersect actual tool and workspace authority. Imported guidance cannot override Jack's protected roles, write scopes, approval rules or qualified executor boundaries. No new transport, package registry, scheduler or compulsory delegation engine is authorized merely by this opportunity.

### 16.4 Jack Library and Jack Evolution

The existing [Jack Library proposal](../Proposals/Jack_Library_Whitepaper_v1.0.md) and [Jack Evolution proposal](../Proposals/Jack_Evolution_Whitepaper_v1.0.md) are natural complements. An independently verified recurring discovery (for example, a reliable tool invocation procedure within an evidenced compatibility scope) may eventually become reusable, versioned environmental reference knowledge instead of a permanent prompt or hardcoded workaround.

Use the existing proposed knowledge admission and independent evaluation process: distinguish a candidate discovery from verified reference knowledge, record applicability and provenance, validate against an actual independent task or source, and promote only under authorized governance. A failing result is not automatically a knowledge deficiency; a success is not automatically a generalizable rule. No automatic self-editing of kernel instructions, stage contracts, security rules, or active memory is implied. Preserve original evidence and actual scope. The disposable lookup context, persistent admitted knowledge and protected active task are different things.

### 16.5 What must not change

The December 24 folder-based Agentic Balanced exploration demonstrated that merely placing Stage 2 guidance in a folder is insufficient to ensure discovery or role isolation. Mandatory cognitive contracts must remain deterministically selected and protected by Jack. Do not add navigation obligations or tool authority to Agentic Memory, or substitute editable user Markdown for protected stage control.

Preserve frozen A1, exact current-turn source-only Agentic Memory, Coder-Coder native reasoning isolation, thinking controls, authenticated receipts, K8 timing and Flash losslessness, task ownership, security, role-specific exclusions and existing model-independent continuation contracts. Do not inject outside specialist identities or reference documents into protected stages. Avoid additional supervisory inference and competing compaction or retirement. In Jack-connected Jill operation, apply the existing qualified universal harness contract, without a Jill-specific raw-backend bypass or a competing cognitive controller.

### 16.6 Research disposition and evidence requirements

This refinement identifies an opportunity to extend Jack's unique role as a programmable cognitive operating environment: expand cognitive capabilities without proportionately expanding kernel code. It does not supersede the original proposal, the permanent [Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md), the active [Omni program](Jack_Kernel_Omni_Whitepaper_v1.7.md), or Version 1 closure sequence. Complete already authorized UATE and universal compatibility obligations normally; defer environmental/portable specialist implementation until separately authorized. A useful proposal is not a new release requirement.

When authorized, begin with a bounded reusable specialist or capability-documentation case, a working baseline and real observed model-facing discovery. Compare task completion, artifact quality, context/prefill efficiency, tool selection, navigation overhead, authority containment and handoff evidence; include weak local models, thinking-off/on settings, and more than one qualified harness as applicable. Test ordinary work needing no special guidance, unavailable resources and misleading guidance. Do not arbitrarily inflate regression campaigns or assume ICM's reported practitioner benefits transfer to Jack. Preserve useful established behavior and expand only on evidence.

**Related design material:** the owner-reviewed [Understanding ICM for Jill](https://github.com/mlangford75-lgtm/Jill/blob/main/UNDERSTANDING_ICM_FOR_JILL.md), Van Clief and McDermott's *Interpretable Context Methodology: Folder Structure as Agent Architecture*, and [RinDig/icm-architect](https://github.com/RinDig/icm-architect). The external research is complementary architectural precedent, not the origin of Jack's independently documented Environmental Cognitive Engineering proposal, a dependency, or a performance qualification.

**Design intent: models perform cognition; environmental structure supplies the relevant knowledge; Jack governs the execution and continuity. Prevent unnecessary context consumption before managing it. Build sophisticated cognitive capability without unnecessary infrastructure.**

## 17. December 29, 2026 — Aku-informed environmental capability and cooperative boundaries

**Owner-directed design clarification; no additional Version 1 gate.** Aku is an independently useful minimal Rust harness with a model-modifiable ICM environment. Its supplied implementation and operator-reported standalone demonstrations include Vision, Recycle Bin, web research, deterministic Layer 0 insertion, and a visual-verification script repaired by the model after discovering a Windows encoding issue. This is evidence of a promising environmental mechanism, not independent qualification of Jack, all Aku containment modes, or all cooperative combinations. The owner subsequently reported 9/9 Rust unit and 8/8 compiled-binary E2E tests for Aku's answer-preservation, skipped-vision and containment-documentation corrections. Do not transfer these test results to Jack or Jill.

### 17.1 Deterministically provide the entry map, preserve the authorized projection

The harness may supply a compact initial environmental map (for example, AGENTS.md) as source-identified caller guidance. Avoid relying on a model, especially a small model, to discover mandatory orientation through a first tool call. Establish the map's actual source, scope and content at a valid receiving boundary. Keep stable prefixes where practical; an active snapshot may remain stable throughout a task, with explicit or authorized refresh at a later valid boundary. Do not silently mix revised on-disk guidance with an already accepted projection or require hashing on every inference where an existing mechanism suffices.

In cooperative operation Jack must distinguish applicable persistent guidance from ordinary tool results, derived memory, historical evidence and optional discovered documents. Use the existing caller-system selection, context projection, anchoring and K8 retirement mechanisms; verify the exact receiving payload after retirement, not merely a visible message or a file on disk. Preserve legitimate caller guidance in Native, Agentic Stage 1 and the executing Coder role as applicable. Never inject an outside map into protected Architect, Inspector, Debugger or source-only retrospective roles, including as quoted system context. Preserve frozen A1, current-turn-only Agentic Memory, K8 timing, Flash losslessness, and actual authority. No new memory pass, compulsory tool read, new anchor class or extra inference is presumed necessary. An absent or unqualified caller capability is not a license to fabricate guidance or claim retention.

### 17.2 Portable environmental capabilities and independent discovery

Aku's reported self-repair illustrates the distinction between ephemeral reasoning and reusable operational capability. A portable specialist may consist of a concise contract, optional deterministic scripts, selected reference knowledge, verified pitfalls and working artifacts. These files are data and guidance; executable components become available only through the executor's actual authorized capability and installation boundary. A documented tool is not an invoked or installed tool. Prefer existing UATE discovery and actual schemas over adding more upfront tool descriptions. Distinguish executed-and-passed checks, executed-and-failed checks, skipped checks, unavailable capabilities and inconclusive results; an invocation receipt is not proof of verification. Retain scope, evidence and limitations without inventing a new universal result schema or forcing more verification calls.

Aku may evolve its own environment inside its independently enforced containment. Jack's protected environment is not thereby writable. Candidate procedures or scripts may be independently evaluated under [Jack Evolution](../Proposals/Jack_Evolution_Whitepaper_v1.0.md) and admitted to the [Jack Library](../Proposals/Jack_Library_Whitepaper_v1.0.md) where appropriate. Ordinary Jack use must not incur an improvement loop, frontier call or mandatory search.

### 17.3 Three independent products, two narrow seams

Jack, Jill and Aku remain independently deployable and may be combined in any of the seven nonempty configurations. Jack mediates cognition and continuity for compatible clients; Jill owns the ordinary user workspace and its native execution; Aku owns its isolated experimental environment. In a qualified Jack connection, Jack owns staged reasoning, memory and continuity; the harness owns actual tool execution and user/OS authority. Standalone harnesses retain their independent inference and context behavior.

The proposed cooperation seams are (1) existing OpenAI-compatible HTTP with actual verified cooperative headers/contracts where supported, and (2) optional stdio NDJSON and separately reviewable Git workspace/environment patches from Aku to a caller, including Jill. Neither seam requires a shared runtime, shared database, circular dependency, suite installation, or new Jack-specific Aku protocol. Identity is not admission. Export is not application. A child may never enlarge its parent's actual authority or bypass the authorized inference route; the executor's real confinement is decisive. Network-disabled container operation, network-authorized container operation and unsafe-local execution are different qualification conditions. Never infer one from another.

Retain the existing Version 1 completion order. The immediate shared engineering concern is truthful verification, answer preservation and actual compatibility; future environmental and Evolution research remains separately authorized. Qualify each claimed interface, relevant role and operating configuration with concrete work and affected negative cases, reusing equivalent prior evidence instead of reopening settled qualification. No claim that all seven configurations, Endless Context, automatic discovery or delegation are already qualified.

## 18. December 30, 2026 — Portable ICM capability environments

**Owner-directed future design clarification; no additional Version 1 gate.** Develop portability as a property of existing inspectable specialist environments, not as a compulsory package manager or new instruction language. A capability may be a folder containing a concise entry contract, scoped references, optional deterministic scripts, templates, verification instructions and demonstrated pitfalls. Keep the user's ordinary repository independent of the harness environment. Numbered stages may guide navigation; accepted artifacts and actual verification, not folder names, establish progress. Do not require a fixed workflow or a large up-front catalog for simple work.

A versioned transferable capability may carry a small machine-readable identity/manifest where needed for installation: capability ID/version, content identity, origin and licensing/attribution, intended role and compatibility requirements, dependencies, requested resources or permissions, entry map, verification basis and known limitations. Use plain files and existing recipient extension/install boundaries; an optional descriptor does not grant authority or require every local agent to use packaging. Host-side observed availability and actual schemas determine calls. Guidance files are data with scoped relevance; executable scripts need separate actual authorization and verified execution conditions. Imported content must not overwrite protected maps, executable kernel code, credentials, the user's workspace, or independent evaluation artifacts. Do not treat a signature or digest as correctness.

A recipient verifies scope, format, provenance, compatibility and actual dependencies before admission; stage imports/updates with reversible version lineage where useful. Distinguish editable drafts and proposed patches from installed/enabled capability. Bind the applicable entry map snapshot to the authorized run and deterministic initial projection where necessary, preserving role isolation and context retention. No package may install or execute itself, elevate privileges, expose private data, or automatically spawn an inference. Reuse existing discovery and actual execution mechanisms; an independent package can remain a useful set of documents without its scripts.

Jill's Create an Agent, review/install and workspace authority make it a natural user-facing creation and management surface. Aku's model-modifiable environment and separate patch outputs make it a natural experimental author and consumer. Jack may admit and invoke an appropriate capability in an eligible role through a qualified executor, preserving all protected stage contracts. These are independent roles, not dependencies, not exclusive ownership of a file format, and not authorization to combine both native cognitive environments.

For governed improvement, use [Evolution](../Proposals/Jack_Evolution_Whitepaper_v1.0.md) to evaluate independently proposed changes, and [Library](../Proposals/Jack_Library_Whitepaper_v1.0.md) for independently admitted reusable knowledge where appropriate. Prove portability in actual receiving environments, not by copying a folder name: load the minimal map, exercise the real authorized tools, verify artifacts, distinguish skipped/unavailable/inconclusive checks and compare useful work, prefill/active context, total inference and overhead. A package should preserve or improve capability without increasing the default baseline for unrelated tasks. No registry, suite installer, shared runtime, or mandatory promotion pipeline is needed.

## 19. December 30, 2026 — Aku as a working reference for self-building cognitive capabilities

Aku's implementation changes the engineering starting point: ICM is not merely a proposed way to organize instructions. It can provision operational specialists, reusable tools and workflows, select isolated workers, consult another model and improve its own working environment. Updated December 31 against [Aku whitepaper](https://github.com/mlangford75-lgtm/Aku/blob/1abf23f90856b65f75d215ad428ee5ede738fda9/aku-rs/WHITEPAPER.md), [environment construction](https://github.com/mlangford75-lgtm/Aku/blob/1abf23f90856b65f75d215ad428ee5ede738fda9/aku-rs/src/env_icm.rs), [host loop](https://github.com/mlangford75-lgtm/Aku/blob/1abf23f90856b65f75d215ad428ee5ede738fda9/aku-rs/src/loop_engine.rs) and [delegation](https://github.com/mlangford75-lgtm/Aku/blob/1abf23f90856b65f75d215ad428ee5ede738fda9/aku-rs/src/delegate.rs) at commit `1abf23f90856b65f75d215ad428ee5ede738fda9`. Its release gauntlet reports 19/19 unit tests, seven Docker qualification categories, a local/cloud consultation and implementation task, three-worker fan-out (73/73 pytest, reported 1.8× speedup) and two context handoffs (16/16 pytest). These are reported scoped Aku results, not a fresh independent rerun, proof of zero information loss, or qualification of Jack/Jill receiving routes.

Use this as the reference architecture for future Jack subagents and tool discovery:

- **Orientation:** the host deterministically supplies the selected lean entry map, including the real capabilities and endpoints relevant to that role. Keep its authorized revision available through context retirement and fresh windows. Separate trusted role contracts from user workspace content. Do not inject the entire catalog or let incidental workspace instructions enter a protected cognitive stage.
- **Operational capabilities:** a discoverable contract can point to an ordinary script, workflow, reference or native host operation. Prefer a small tested environmental tool over repeated model-generated commands. For vision, combine capture, a configured main or separate vision model, and a scoped result; report unavailable/skipped verification rather than claiming a pass. For internet research, resolve an authorized search/fetch route, return evidence and provenance, and distinguish denied networking from failed retrieval. FauxNet is a separately available offline source, not a silent live-web substitute.
- **Atomic consultation:** a bounded explicit question can go to a selected authorized endpoint with only the information needed, producing advisory output without an execution tool loop or inherited transcript. This differs from a full specialist invocation or an isolated worker. The host owns route selection, accounting, cancellation and data-destination permission; a caged worker cannot grant itself network access by requesting consultation.
- **Reusable evolution:** on explicit improvement work, distill a demonstrated operational obstacle into a candidate script, concise pitfall or workflow correction, rebuild the map and test the candidate. Keep environment changes separate from task workspace changes. Admit an immutable qualified revision through the receiving project's authority; retain a rollback route. No automatic installation, indiscriminate accumulation of instructions, or model authority over kernel policy.

This is a common engineering pattern, not a required directory format, runtime or dependency. Jack may implement its own host mediation and may optionally invoke Aku for suitable work. Jill can independently implement or consume the same environmental capabilities. Follow [Orchestrator](../Proposals/Jack_Orchestrator_Whitepaper_v1.0.md#11-aku-derived-implementation-foundation), [Native Tools](../Proposals/Jack_Native_Tools_Whitepaper_v1.0.md#11-environment-first-native-capability-implementation) and [Evolution](../Proposals/Jack_Evolution_Whitepaper_v1.0.md#operational-improvement-through-icm--december-30-2026). Keep approved Jack modes, cognitive separation, authenticated evidence and stage transitions deterministic. No current Version 1 gate is added.

### 19.1 Authoring, qualification and continuation discipline — December 31, 2026

The important advance is **harness inversion**: let an authorized model build the environment that supports its work rather than accumulating one-off kernel features. An environmental contract specifies a single job, working versus stable inputs, material not to load, a short process, explicit outputs and a concrete check. If five steps are deterministic, make them one reusable tool; do not turn the five steps into a mandatory prompt. Give the model the tool's actual invocation, not a requirement to read its source every time. Use the same principles for vision, research, Atomic Chat and specialist execution. A short orientation (Aku's authoring guide suggests roughly 50 lines for a catalog and roughly 30 for roles) is a practical heuristic, not a hard limit, required scaffold or permission to truncate material constraints. See [Authoring Rails](https://github.com/mlangford75-lgtm/Aku/blob/1abf23f90856b65f75d215ad428ee5ede738fda9/docs/AUTHORING_RAILS.md).

**Prevent before managing context:** an immutable host-held original objective, accepted artifact identities, verified facts with sources, ruled-out approaches, optional ordered plan and a fresh frontier are distinct from the chat log. At a valid stage or context boundary, a new task-performing context can load the selected role and only the accepted state it needs. A stale, empty or insufficient frontier is not authorization to clear useful context; preserve or recover it under Jack's approved admission and continuity contracts. Aku's safety-net handoff pauses without a fresh frontier or legacy handoff; its explicit stage-boundary path can synthesize a fallback from Git state. Neither proves semantic continuity by itself. Jack must preserve its existing K8, Endless Context, frozen A1, Agentic Memory and protected-role contracts, not imitate periodic lossy resets or add a new authoritative Markdown ledger. Use the artifact pattern for new authorized staged jobs and specialist outputs, with actual receiving evidence.

**Checks are evidence, not incantations.** A scoped check can return a concise pass/fail/blocked artifact, but a model-written verdict or checklist is self-attestation unless verified. For independent reviews, give a fresh role the original acceptance criteria and complete relevant evidence, not the builder's reasoning. Aku now pauses when its automatic critic cannot read the diff or would pass a truncated one; apply this principle at the receiving review boundary. Preserve partial work, state what was actually checked and distinguish host-observed checks, model review, skipped and inconclusive results. No compulsory critic for unrelated tasks or additional review after a protected Jack answer is frozen.

**Front-run, distill, reuse, prune:** use a stronger model or human to build a useful candidate from representative work; distill recurring friction into tools, contracts and reference facts, qualify on the intended local model under matched settings, and separately review environment and task changes. Refresh indexes deterministically; remove obsolete workarounds from the admitted environment with recoverable history rather than accumulating prompt rules. Intersect actual parent/child rights and configured routes. Aku's current host mediation validates bounded regular request files, selects the configured vision model rather than trusting sandbox model IDs, and clears inherited extra headers/body on cross-endpoint consultation. For Jack, use equivalent existing execution/identity/credential controls, consumption and settlement semantics; an environment cannot confer access, duplicate an effect, or authorize cross-endpoint disclosure. Preserve its stock harness compatibility. No new mandatory tool, dependency or current release gate follows.

## 19.2. Aku front-running Jill — beta qualification reference (December 31, 2026)

The owner has established Aku as the front-runner for Jill. The intended public sequence is Aku, then Jill, then Jack; this is a release strategy, not a dependency graph or a new Version 1 gate. Aku explores and qualifies reusable environmental capabilities; Jill makes suitable capabilities accessible through its own user-owned environment and authority; Jack retains independent model cognition, protected roles, evidence and continuity. All remain independently deployable.

At [Aku beta candidate 985e5be](https://github.com/mlangford75-lgtm/Aku/commit/985e5bee262d43768db443915d1ba7c3e7cffa8d), the repository reports 15/15 Lite, 6/6 Deep and 2/2 Final deterministic gauntlet scenarios (77 seconds combined), 22/22 Rust unit tests and 7/7 Docker qualification categories. The [committed reports](https://github.com/mlangford75-lgtm/Aku/tree/985e5bee262d43768db443915d1ba7c3e7cffa8d/aku-rs/qualification_lite) exercise the release executable with real Docker and scripted inference. Ten consecutive handoffs preserved ten required state markers; a four-worker run retained sibling identifiers in its receipt despite one HTTP 500 failure. These do not prove lossless semantic continuity or independently establish every worker patch's correctness. Deep checks cover scoped consultation and credential isolation, vision byte delivery, critic correction, environment lifecycle and failed-run resumption. These are Aku-reported results, not Jack or Jill qualification, independent reproduction, or evidence of unrestricted production readiness. Extended endurance, uncertain side-effect interruption, interactive and broader provider qualification remain separate. The beta tag is prepared; do not infer public availability or downloadable binaries from a tag.

Use the demonstrated mechanisms and focused deterministic qualification approach when authorized work reaches the relevant Jack boundaries. Transfer only reviewed, scoped capabilities and independently qualify receiving behavior. Preserve all existing Omni, UATE, ACG, K8, Agentic Memory, frozen-answer, Endless Context and authority contracts. No runtime change, compulsory Aku installation, extra inference or new release prerequisite follows.
