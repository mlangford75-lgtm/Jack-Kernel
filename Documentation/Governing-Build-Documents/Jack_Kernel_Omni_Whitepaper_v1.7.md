# Jack Kernel Omni Whitepaper v1.7
## Focused Completion, Evidence-Driven Engineering and Universal Adaptive Tool Exposure

**Governing build document | December 19, 2026 | v1.7, owner-approved UATE policy amendment**

**Programmable Cognition, Deterministic Control.**

### Executive directive

Finish Jack. Stop expanding a nearly completed correction into an open-ended search for hypothetical defects. Development exists to improve real task completion, useful cognition, genuine security, universality and efficiency. It does not exist to maximize source changes, restrictions, regression counts, audit findings or the number of completed checklists.

This revision retains v1.6 execution discipline and closure, and adds the owner-approved Universal Adaptive Tool Exposure (UATE) requirements in section 19. It does not replace approved cognitive architecture or security contracts. [Omni v1.6](Jack_Kernel_Omni_Whitepaper_v1.6.md) remains the preserved prior governing version; all its outstanding obligations remain binding as explicitly amended here.

**Use evidence to decide what needs work. Use live operation to establish what works. Fix real remaining defects and stop when the requirement is satisfied.**

This document is the active execution and closure authority for Omni. The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) remains unchanged and superior to implementation preferences. [Omni v1.5](Jack_Kernel_Omni_Whitepaper_v1.5.md) is incorporated by reference as the retained technical requirements, architecture, acceptance criteria and source lineage (including its retained v1.4/v1.3 and earlier obligations). Its technical requirements remain binding unless explicitly superseded by the owner. This revision supersedes its open-ended investigation and work sequencing interpretation, including any reading that prevents controlled safe live testing until every earlier acceptance item is formally closed. It does not waive final release gates, delete findings, authorize discretionary features, or authorize a merge except by explicit owner decision (section 9). UATE is the explicit bounded owner-approved addition in this revision.

## 1. Development baseline

Work from the current owner-approved baseline. Record exact candidate, installed harness, model and runtime configuration in separate qualification records. Preserve a verified rollback point. Do not infer implementation gaps from historical OPEN entries; consult the existing [R13 register](Omni_R13_Failure_Path_Register.md).

## 2. Freeze the program's scope

The goal is completion of the existing owner-approved Omni program, including UATE (section 19). No discretionary scope expansion.

- Preserve the existing K1–K8, S1–S7, U1–U7, A1–A7, F1–F4, original F-01–F-20 audit dispositions, R01–R13 (including R13-25–27), ACG, SCI, Dynamic Reasoning v1.4, PCA, BCI, and applicable harness/backend/OS/release requirements. An existing conditional optimization remains conditional, not a required rewrite.
- Do not add a new scheduler, supervisor inference, authority layer, storage system, generalized recovery framework, hard execution limit, prompt rewrite, cognitive stage or backend capability based merely on possible future need.
- No new research or feature program, speculative optimization, arbitrary regression target, generalized architecture refactor, or attempt to achieve support for an external capability that is not actually available.
- New credible security exposures receive immediate proportionate containment. Newly evidenced material functional defects within existing scope may be repaired. These are not permission to expand into adjacent projects. Broader feature changes and genuine scope changes require explicit owner approval.
- OPT-01 remains deferred exactly as in v1.5: no investigation, prototype, benchmarking, prompt changes or implementation before original implementation and applicable validation are complete; subsequent implementation requires owner approval.

Do not interpret scope freeze as permission to ignore actual work loss, authorization failure or a known mandatory defect. Do not interpret a mandate to investigate resilience as a mandate to manufacture a defect.

## 3. Evidence-first change admission

Before altering production code, identify the existing requirement and the real condition that prevents it from working.

| Evidence or condition | Required decision |
| --- | --- |
| Reproduced material defect in actual operation, or clear reachable source-level contradiction of an approved contract | Repair the smallest complete shared root cause. Live reproduction is desirable, not required where the source proof is decisive or unsafe to exercise. |
| Credible exposure or integrity/authority failure | Contain immediately at the real boundary; do not widen the denial to unrelated valid tasks. |
| Existing implementation with no demonstrated defect | Qualify it. Do not rewrite it. |
| Plausible but unproven edge case | Record briefly if material; use the next relevant representative check to distinguish it. No production change merely to eliminate uncertainty. |
| Missing evidence, unsupported external capability, unavailable environment | Record the actual limit. Use existing safe fallback. Do not invent a feature or fabricate a pass. |
| Conditional improvement without measured need | Leave it alone. |
| Work outside approved scope | Defer for owner consideration. |

A source-level finding must identify the actual reachable path, inputs or state, violated contract, resulting consequence and affected scope. Mere exception keywords, ambiguous failure strings, code size, unfamiliar implementation, possible rare timing, or a third-party suggestion are not independently sufficient to authorize a change.

Each proposed repair must satisfy the permanent charter: preserve useful work and legitimate siblings, actual security, user task, cognition and authority separation, receiving-model independence, existing accounting and safe fallback. Fix Jack where Jack owns the behavior; do not demand that Jack repair the model, operating system or harness when it cannot own that boundary.

Prefer subtraction and reuse when they solve the problem. Do not create an elaborate mechanism to make a small optional improvement possible. If the change cannot justify its cost or complexity, preserve the functioning path.

## 4. Finite closure, not perpetual audits

Use the existing register as the single finding/disposition ledger. Do not create another audit register or parallel build program.

For each applicable requirement or consequential failure family, distinguish:

| Status | Meaning and next action |
| --- | --- |
| IMPLEMENTED — VALIDATE | Required production behavior exists; collect applicable evidence, do not redesign it. |
| FIX REQUIRED | A source-confirmed or reproduced material defect, or a clearly missing approved mandatory behavior; fix the identified gap. |
| QUALIFIED | Exact evidence establishes the applicable contract on the recorded configuration and candidate. |
| EXTERNAL LIMIT / UNSUPPORTED | Actual interface limitation; safe Jack behavior and scope documented; obtain the existing required owner disposition before release where applicable. |
| CONDITIONAL / DEFERRED | Not authorized as mandatory development now; preserve original condition and approval requirements. |

Historic entries remain evidence, not new work orders. Record a changed disposition against its existing ID and exact source/evidence. Do not inflate the backlog with sub-items for hypothetical branches. If a genuine new material defect emerges in R13, record and map it to the existing obligation; do not create a new workstream merely because it exists.

Complete the remaining R13 investigation by tracing consequential failure families and actual shared boundaries not yet covered (native execution/settlement, backend admission and routing, structured output/terminal behavior, cross-harness capability and evidence transfer, security and task ownership). The previously generated lexical inventory is an index, not a requirement to rewrite or individually test every occurrence. Cover shared semantics and representative adapters with evidence; explain any genuinely uncovered distinct consequential path. Once applicable outcomes, ownership, safe retention, recovery, security and accounting are established, mark the family disposition and stop revisiting it absent new material evidence. Do not restart the sweep when a small repair lands. Existing mandatory security gates and unresolved verified findings remain binding.

## 5. Focused remaining build order

Do not interpret this order as a new backlog or blanket statement that every listed implementation is missing. Inspect the actual current implementation and existing evidence before any edit.

### Approved remaining completion sequence — December 17, 2026

The owner directs completion of Omni in the following dependency order. These six work packages organize the retained requirements and the owner-approved UATE addition; they do not replace P0, the technical acceptance matrix, sections 5A–F below, or any retained security and release obligation. Use the current qualified Main development baseline and retain an exact rollback point. Independent work may proceed concurrently where safe. Security exposure containment remains immediate.

| Order and objective | Required work | Exit condition |
| --- | --- | --- |
| 1. **Close P0 — immediate priority** | Group R07 durable recovery with R06 model independence, R13-27 incomplete-handoff continuity and accounting/settlement corrections; group R03 structured output and R02/R10 terminal integrity where they share a boundary. Exercise actual interruptions, restart, receiver changes, supported native/staged format contracts, and preservation of accepted results, frozen answers and safe partial work. Complete remaining consequential R13 dispositions and applicable R01–R13 requirements. Use existing authority, checkpoint and accounting infrastructure; never replay an effect merely to recover evidence. | Every mandatory P0 requirement has a qualified implementation or an explicitly justified, owner-accepted external limitation under the retained acceptance rules. No unresolved verified mandatory defect. |
| 2. **Universal harness compatibility — parallel where safe** | Prioritize stock Codex and OpenCode alongside targeted Pi interruption, restart, model-transition and capability qualification. Complete applicable JanAI CLI/Desktop work; Odysseus/PewDiePie remains set aside in the immediate operating sequence, not removed from the governing disposition. Verify actual MCP, web, vision, tool schemas, native edits, permission/authority, streaming, transports, multi-turn continuity and supported structured outputs. Retain OS portability requirements. Repair only genuine shared-contract or distinct adapter gaps. Complete UATE-01–10 (section 19) as a bounded part of this package, starting with stock Codex and preserving Pi core behavior. | Applicable interfaces, native effects, adaptive exposure/discovery and boundaries are independently qualified, with unsupported or unavailable capabilities explicitly disposed of. |
| 3. **Dynamic Reasoning and Synthetic Tokens — next major build** | F1, PCA and BCI: establish exact native channel/token accounting and actual receiver capacity; qualify protected context anchoring and native rolling; complete independent reasoning/output enforcement and continuation accounting without improper allowance renewal; activate only qualified production adapters; finish passive Context Monitor observations of the actual receiving sequence. Start with llama.cpp reference qualification and actual LM Studio interfaces; retain the original applicable server matrix, v1.4 budgets as amended in section 5E and all seven gates. Iterate related prerequisites together if necessary. | Qualified extended inference on supported backends; truthful conventional fallback on unqualified ones; no invented occupancy, control, budget or capability claims. |
| 4. **Remaining agent engineering** | Complete approved Coder-Hybrid independent Architect/Coder model selection at existing stage boundaries, retaining receiving-model capability and context validation, task/authority/evidence ownership, accounting and cognitive separation. Finish A6 Debugger/Deep report ownership, persistence, interruption and continuation, privacy, useful findings and final report assembly under sections 13 and 15. A7 remains conditional. | Applicable hybrid handoffs and Debugger lifecycle/transport requirements qualified without new scheduler, supervisory inference or unnecessary restrictions. |
| 5. **Architectural rationalization** | F2–F4: keep retired One-Shot Max unavailable; remove obsolete mode-specific implementation only after proving active dependencies and recovery/compatibility consequences. Complete existing approved retirement of Ultra, legacy TAS/Deep Research, legacy Deep Reasoning and Agentic Translated as applicable under the retained scope. Preserve shared runtime, security, evidence, active capabilities and safe selector migration. Earlier dependency-safe retirement is permitted where it eliminates obsolete obligations. | Approved retirements are complete, active dependencies remain intact, and migration/compatibility behavior is verified. No obsolete-mode repair merely to satisfy stale tests. |
| 6. **Final combined acceptance and Omni closure** | Resolve all remaining binding K/S/U/A/F and R-series obligations, including K8 retirement, SCI, ACG, UATE-01–10, applicable backend/harness/OS coverage, real security, performance and version/release requirements. Use one pinned candidate and existing combined gates. Reuse prior evidence only where relevant behavior and conditions remain equivalent; requalify affected contracts, preserve rollback and evidence lineage, and record actual limitations. | All applicable mandatory release gates and dispositions satisfied; explicit owner approval before final closure, Main promotion of subsequent candidates or package publication as applicable. |

**Execution discipline.** Freeze discretionary redesign of Agentic, Inspector and Coder cognition, Stage-2 source-only memory, approved prompts and thinking modes, shared ACG and dedicated-role isolation. Continue their outstanding acceptance checks, including K8 timing, unique evidence preservation, actual backend projection and prefill measurements; repair only demonstrated material defects or mandatory missing behavior. Verbatim retention is not itself grounds for imposing a new compression or output constraint. Do not infer universal correctness from scoped qualification.

Use direct source investigation and engineering for repository-owned behavior. Use Antigravity or the operator's installed environment for actual local harness/backend/executor qualification where necessary; request targeted evidence, not redundant general audits. Collect useful combined evidence in representative runs and avoid repeating large campaigns after unrelated changes. Apply section 6 to each batch. Do not wait for the entire cross-harness matrix to finish before independent qualified backend work can begin.

**Scope exclusions.** Endless Context is a separate proposed development program and is not an Omni prerequisite or authorized implementation under this document. CPU/core/thread optimization and OPT-01 remain deferred on their original terms. No new supervisory agents, speculative memory redesign, generalized scheduler or more restrictive model-output filtering. This sequence is the approved execution priority; the detailed binding contracts below and incorporated prior whitepapers remain in force.


### A. Establish a fixed, usable live baseline — now

Pin a usable secured candidate and verify applicable deterministic/security gates. Confirm actual harness, backend, model, loaded context and workspace. Begin with a representative smoke workload; use Ling for rapid qualification and stronger models for hard cases. Use independently checkable disposable artifacts for negative tests.

Controlled live work is authorized by this execution strategy before formal P0 closure where the relevant boundaries are safe for the selected workload. Do not expose a known unresolved security boundary, grant unqualified authority, or use unqualified extended reasoning. A scoped unsupported capability may be excluded from a particular trial with an explicit limitation; that is not release closure or permission to skip its required eventual disposition. A failed local setup is a blocker to that trial, not a reason to rewrite Jack.

Use one useful run to collect evidence for multiple applicable requirements. Begin single-session, then appropriate six-way concurrency and interruption/restart cases. Use actual stock harnesses without upstream changes. The existing required live acceptance matrix remains in force for release. This sequencing replaces waiting for exhaustive source-level investigation before collecting real evidence.

### B. Close only concrete P0 production gaps

The retained evidence identifies these principal remaining engineering questions; they are not instructions to start new subsystems.

| Existing work | Focused closure |
| --- | --- |
| R07 / K1–K3 / U4 | Validate existing durable continuation and accepted evidence through actual interruption/restart. Close a demonstrated settlement or evidence-loss gap using current authority infrastructure. When native external effects cannot be observed independently, preserve evidence and report uncertainty; do not claim physical settlement or replay effects to obtain certainty. Resolve exact unsupported boundaries under existing acceptance rules. |
| R03 / R10 / U1 | Exercise actual supported native and staged structured-output/tool scheduling contracts. Correct a demonstrated loss of supported output or terminal integrity. Do not force incompatible strict formatting through mandatory frozen-answer/Work ID/memory contracts. Explicit truthful incompatibility requires the existing justified disposition and owner acceptance where mandatory. |
| R01–R06, R08–R12, R13-25–27 | Production corrections exist for many applicable cases. Validate current paths (vision, terminal semantics, restricted catalogs, command grammar, model transitions, Architect, tools-off recovery, partial output, Debugger, credentials, stalls, ACG, H). Repair only identified missing or broken behavior. No repeated speculative rewrites. |
| R13 remaining cross-cutting inventory | Close consequential uncovered families by the finite method in section 4; do not reopen already disposed families without evidence. |

Collect actual P0 evidence during the baseline trials. Fix blockers before qualifying their affected paths. Formal P0 closure still requires all binding dispositions and acceptance evidence; controlled safe live testing is not a claim of closure.

### C. K8 — memory-assisted completed-turn retirement

Useful-work preservation governs retirement. Exact historical file state cannot necessarily be reconstructed from the current file; a hash establishes returned-byte identity, not physical effects.

**The governing policy is useful-work preservation, not universal byte-for-byte retention inside the model context.** This amendment explicitly supersedes the unconditional exact-readback requirement in the retained v1.5 K8 durable-commit table for the ordinary local-work class below. It also supersedes earlier K8 execution-to-memory descriptions that would include frozen answers, raw tool payloads or Architect material in the retrospective source. All other retained technical requirements, original acceptance coverage and release gates remain binding.

| Boundary or evidence class | Required disposition |
| --- | --- |
| Active inference, same-turn tool continuation, Architect-to-Coder handoff | Preserve applicable active evidence and valid transactions. No new mid-turn pruning. |
| Retrospective Stage 2 | Agentic/Inspector distill only the current turn's native reasoning; Coder distills only Coder-Coder's current-turn native reasoning. No prior M, original U, frozen A1, raw tool payload or Architect plan/reasoning as additional distillation input. Do not alter the existing approved stage prompts or Flash topology. |
| Successful durable M/E/A1 commit | Bind eligible complete host-owned successful local tool groups to the exact committed memory and existing host receipt. Require authenticated replay and matching call/result identities. |
| Next genuine user turn | Retire eligible raw call arguments and result payloads before first inference. Retain original U, M, existing E and frozen A1. Do not emit another historical receipt for groups retired through M/E. |
| Ordinary local inspection and non-destructive file writes/edits | In memory-bearing profiles, permit retirement on authenticated successful completion with the existing M/E; do not require an exact copy of every result, an archive, a recall tool or an extra model call. Use ordinary authorized inspection if current details are needed later. |
| Failed, unknown, unmatched, ambiguous, incomplete, changed or unauthenticated transactions; media; unique unrecoverable or consequential external evidence | Preserve raw evidence under the existing rules. Retain the exact-source fallback for other independently eligible groups. Do not treat a successful memory as proof of an unknown effect or as a blanket license to discard unique evidence. |
| Flash (Agentic, Inspector and Coder) | Retain the existing lossless-only retirement rule. No retrospective inference or new dependency. |
| Canonical transcript, forensic evidence, files and actual effects | Unchanged. This is a model-facing projection, never deletion of the underlying history, replay of an effect or a grant of authority. |

Use the existing K8 commit manifest and next-turn projection. Preserve exact-source fallback where required. No new archive, index, recall service, model pass, duplicated receipt or storage prerequisite; absence of optional recall is not a reason to retain eligible ordinary local work raw.

Verify retirement timing, authenticated M/E/A1, preserved active and unique evidence, stage isolation and independently observed effects across all nine applicable profiles; preserve historical One-Shot Max evidence without reopening the retired mode. Distinguish actual retained context, input and prefill, cache reuse and cumulative usage. Preserve original acceptance coverage, including failures, media and integrity; no arbitrary test counts or performance targets.

### D. Complete original kernel, security, universal and agent obligations

After P0 disposition, use the original K/S/U/A dependencies rather than repeating the whole program. Continue independent work earlier only where it supports safe P0 closure.

- K1–K4 and S1/S3–S5: use existing implementations and qualify actual behavior; patch only failures. K5/K6/K7 and S7: rationalization and optimization only where proven relevant, with the original conditions. K8 follows section C.
- S2/S6, U2/U6 and A3: focus on real read-only/executor authority, legitimate tool schemas, actual loaded context/vision evidence and useful Inspector access. Inspect the installed interface and resolve specific missing capability or security seams. Do not infer authority from names or impose blanket bans.
- U1/U3–U5/U7 and A1/A2/A4/A5: qualify existing shared mediation, SCI, multimedia/outcomes, task identity, native edit, reasoning streaming, stage separation and Pi lifecycle. Extend to actual target harnesses using narrow adapters where required.
- A6: finish the approved Debugger/Deep report lifecycle and ownership work actually absent. A7 remains conditional; do not invent a replacement memory contract. Qualify existing ACG domains rather than redesigning prompts; extend shared ACG with the approved catalog-driven guidance in section 19.
- Coder-Hybrid and model-independent task continuity: satisfy applicable approved existing requirements; no new scheduler or mandatory model assignment. Do not confuse the future routing capability with a P0 prerequisite beyond the established continuity requirements.
- **Binding Architect isolation clarification (SCI/A2, December 14, 2026):** caller-supplied system/developer instructions, including admission-collected secondary system context and Responses instructions, belong to Coder-Coder only. Do not send them to Architect as system instructions, quoted context or role directives. Architect receives its Jack-owned planning/inspection contract and security/provenance instructions, the exact active user objective as task source data, relevant historical memory and authorized inspection evidence. Coder-Coder receives the intact caller instructions, user objective and advisory plan. Retrospective Stage 2 remains source-only. This supersedes the earlier SCI interpretation requiring caller system context in Architect. Apply to every Coder profile using the shared Architect stage. Preserve security, active-user task integrity, stage authority and native caller behavior. No new prompt or subsystem.

UATE (section 19) is a binding cross-harness compatibility requirement, including core-name mappings, dynamically generated catalog lists, qualified discovery/dispatch, ACG integration and safe fallback. The governing harness families remain Pi, Codex, OpenCode, JanAI CLI/Desktop, and Odysseus/PewDiePie; the latter may remain set aside in the current operational sequence as directed by the owner, without silently dropping its governing disposition. Do not repeat a qualified shared invariant for every permutation solely to increase test volume; independently establish genuinely different interfaces, capabilities and executor boundaries.

**Dedicated-tool role isolation (owner clarification, December 14, 2026).** Inspector (all profiles), Debugger and Debugger Deep (intake, each of the five investigative passes and final reporter), Architect and retrospective memory are dedicated Jack tools rather than freely reassignable conversational personas. Caller-supplied system/developer prompts and Responses instructions must not reach these roles, including as quoted system context. Users specify investigation targets, diagnostic requirements, constraints and desired findings through user requests. Preserve the exact applicable user task or established source-only projection, legitimate history, tools, Jack-owned prompts and security/provenance. General native, Agentic Stage 1 and Coder-Coder continue to receive the caller contract. Existing legacy Thesis/Antithesis preparatory roles also exclude outside prompts through the same shared selector, while Synthesis retains applicable execution instructions; standalone Translator remains disabled and the existing source-only translation continuation remains unchanged. This does not expand or reopen approved retirement work. Use one existing actual-stage selector consistently in native and Responses composition. This clarifies SCI, not a new architecture or grant of tool authority.

### E. Complete original features and rationalization

F1: preserve the v1.4 Dynamic Reasoning stage budgets as amended below, independent accounting and all seven gates including PCA, plus BCI. Qualify the reference llama.cpp implementation and actual applicable server interfaces; use truthful conventional operation where extension is unqualified. Do not force every backend to support rolling context or independently extended budgets.

**Owner-approved F1 amendment (December 17, 2026):** Coder-Coder (Flash, Balanced and Thorough) has an independent default output ceiling of 150% of actual loaded physical context X; adaptive reasoning remains at most 99% X. Architect remains 75% output and memory remains 50% output, with their existing thinking switches and reasoning ceilings. No other stage allowance changes. Before each qualified inference, after existing evidence retirement, require the existing `Jack Kernel Message: Compaction Required` at exact rendered input of at least 95% X when a second exact diagnostic projection excluding only eligible retained output restores input below 95% X. If unavailable or unable to restore that headroom, do not classify an otherwise fitting input as overflow. Actual overflow retains existing compaction-versus-Max-Context classification. Include system instructions, tools, user objective and admission overhead; protect essential evidence. Do not interrupt ongoing qualified rolling generation solely for cumulative output exceeding X or 95% X. No automatic destructive compaction, guessed measurements, additional inference, new security denial, or bypass of backend qualification. Conventional fallback and all other F1 gates remain binding.

F2: Owner-directed One-Shot Max retirement supersedes the mode-specific qualification obligation. Preserve shared Architect/Coder contracts, evidence, and historical records; reject new startups in the retired mode. F3/F4: complete only approved dependency-proven retirement and safe selector migration; no repair of obsolete modes simply to satisfy stale tests. Preserve shared working infrastructure, security, native harness behavior and active contracts. Earlier retirement is allowed where it safely eliminates an otherwise obsolete repair obligation under the original build rules.

### F. Combined acceptance and release

Pin one exact candidate, reuse the existing deterministic, combined security and independent harness gates. Collect applicable independent live evidence for task correctness, actual protected boundaries, supported transports, model transitions, failure recovery, concurrency, context and performance, across the retained matrix. Record unavailable environments and unsupported capabilities honestly; a skipped test is not a pass. Rebind affected evidence to the final candidate and retain evidence lineage for unaffected behavior, without claiming old runs tested changed code. Resolve all verified mandatory defects and obtain required owner dispositions for actual limitations. Explicit owner authorization is required before Main merge.

## 6. How to work efficiently and safely

A development batch has one real objective, the relevant current code and existing test or live oracle, an exact rollback point, and a clear stopping condition. Make related repairs together where coherent. Review the diff for new dependencies, failure gates, unnecessary restrictions, useful-work loss, stage interference and added cost. Preserve approved prompts, thinking modes and mandatory protections. Prefer updating an existing representative oracle when necessary; add a new case only if an important missing invariant cannot otherwise be verified. Never weaken a test to hide an actual failure.

Run existing qualification at meaningful candidate boundaries. Avoid a sequence of trivial commits and repeated full-suite campaigns that do not advance production behavior. Do not modify production simply to keep the work session active. If the existing implementation satisfies the requirement, report that and move to the next governing task or live check. If live access is unavailable, report that limitation, perform available justified work, and give the operator the concrete next check; do not fill the gap with speculative changes.

Report each batch in a compact format: exact SHA, verified change or disposition, evidence, remaining limitation, and next approved step. Distinguish qualified source from unqualified live behavior. No invented percent complete, numerical test-count target, promises of future work or arbitrary deadline. Use the existing register rather than multiplying documents.

## 7. Non-negotiable invariants

Keep actual security (StreamingIRQ, Canary, Consequence Gate, Authority Ledger, Credential Isolation/DLP, Source Drift Guard, Runtime Code Integrity, Static/Dynamic Policy Integrity, Diagnostic Privacy, Workspace Lock and NEVER roots). Preserve authorized task and evidence, model-independent task identity, stage authority, exact active user objective and applicable instructions for task-performing stages, source-only cognitive memory, native execution ownership, truthful terminals, no duplicate effects or improper budget renewal. Preserve useful work despite partial failure, absent optional capability, unavailable model or imperfect output. No unqualified extended inference, unauthorized transfer or security theater.

The release objective is a better functioning Jack, not a perfectly uniform universe. External variation is expected; legitimate differences should be accommodated without inventing support. A real security concern must be addressed; an arbitrary possible problem must not derail completion.

**Stop developing when the approved requirement is met. Stop investigating when the applicable risk has a defensible disposition. Move from implementation to verification as soon as evidence allows. Finish the program without creating another program.**

## 8. Universal operational recovery and corrective guidance

Extend existing shared operational observation and role-aware ACG to identify repeated accepted exact operations with unchanged evidence, independent of reported success or failure. Give concise advice at meaningful thresholds, preserve authorized repetition and useful work, and do not treat unknown effects as success. No tool-, model-, harness- or OS-specific recovery policy, arbitrary retry ceiling, read denial, semantic validator, new mandatory inference, supervisor, prompt rewrite or recovery subsystem. Section 19 authorizes catalog-driven tool discovery and corrective guidance within this shared contract; verified harness mappings are capability data, not separate recovery policies. Preserve existing security, stage authority, accounting, mutation-cycle containment and independently valid siblings. Do not reopen this correction without new material evidence.

- Model-generated incorrect paths, prose, weak distillation or disregard of an ordinary natural-language read-only request in a write-authorized Coder stage do not alone establish a Jack defect. Verify an actual kernel contract violation before imposing restrictions. Preserve frozen A1 and Stage 2's current-turn native-reasoning-only contract.
- K8 and SCI retain their full acceptance obligations (section 5C/D), including actual backend-facing projection and role isolation. Measure actual backend-facing behavior.
- Separate CPU/core/thread optimization and OPT-01 remain deferred on their original terms.
- MCP, web, vision, unknown schema variants, other harnesses/OS, model transitions, Dynamic Reasoning, durable restart/settlement, excluded agents and all original unfinished requirements remain binding.

Windows runtime compatibility guidance is operator-facing and non-blocking. Recommend CPython 3.14.11 on Windows; warn on Windows CPython 3.14 before 3.14.11, and label other interpreters outside the pinned baseline informationally. Preserve compatible fallbacks, recreate virtual environments explicitly when updating, and do not alter event loops, cancellation semantics, security or admission.

## 9. Main baseline and release authority

The owner explicitly authorized promotion of the current work to Main while the Omni whitepaper and its unfinished technical obligations remain active. Main is the primary development baseline; Main promotion is distinct from final Omni release closure and from publishing a versioned package. This owner-directed change supersedes earlier sequencing language only to the extent that it required all Omni closure evidence before this Main promotion. It does not waive mandatory security, qualification, release or compatibility obligations, or authorize subsequent unrelated merges.

## 10. Universal context observation

The Context Monitor must observe the actual receiving sequence, not present cumulative token usage as occupied context. The existing shared backend boundary and authenticated runtime-status tracker must publish a passive, request/dispatch-bound measurement contract. Separate observed working capacity, current input, generated/request-total usage, retained occupancy and physically available capacity. Reuse existing qualified exact rendered-input measurements only for their matching payload; accept ordinary usage and documented native progress/timing counters when returned. Keep historical readings distinct, reset on actual dispatch including recovery and endpoint fallback, and isolate concurrent requests. Native occupancy or no-eviction derivation requires independently verified same-sequence evidence; absent evidence is unknown, never estimated or manufactured from a server's name, byte counts, cumulative usage or another sequence's cache. No extra inference or tokenizer calls, backend polling, forced prefill, cache invalidation, new authority or prompt changes are authorized.

Native occupancy and exact accounting remain subject to backend-specific qualification under F1/BCI. Do not claim exact live occupancy from completed-request usage. Preserve independent Dynamic Reasoning budgets.

## 11. Versioning

The owner-approved development milestone is v0.5.0-dev.1, distinct from the published package and final release. Preserve version/tag lineage; versioning grants no change in protocol, configuration schema, cognitive or security authority.

## 12. Native inspection catalog

Use the authenticated runtime flow and existing tool-allowance controls to activate genuine supported native inspection tools. For Pi, expand ordinary default selection with registered inspection tools only; preserve explicit tool selection, resolved settings, different active selections and user removal of added tools. Retire only Jack-added tools when switching away or losing tool capability. Preserve stage projection, native admission, security and separately managed capabilities. No upstream harness change, fabricated schema, prompt, inference or authority. Qualify actual installed interfaces.

## 13. Debugger continuation and report ownership

Capture the exact caller-origin user artifact at intake and accepted clarification, retain it in the owned run and seal it with existing Debugger tool checkpoints. Compare replayed authority with that artifact rather than rendered pass context. Preserve run ownership, shared call/result seals, result-only continuation, independent passes, security and report durability. Preserve the existing non-Debugger authentication and seal contract. Report location remains `Debugging/Reports/` relative to Jack source. Validate both variants and transports, successive parallel tool batches, conflicting authority and final report persistence; remaining lifecycle and privacy obligations are retained.

## 14. Executor-side operational preflight

Following existing security admission, use positively identified native tool origin, actual executor configuration and bounded executor-local diagnostics to recognize concrete operational obstacles. For Pi native Bash, identify the specific Windows App Installer Python redirector using actual shell resolution and reparse metadata without launching it. Return recoverable guidance rather than rewriting commands; preserve authorized independent work. Genuine interpreters and unknown, unsupported or custom environments remain unaffected. No general stall-prevention claim, blanket restriction, task timeout, extra inference, service or shared protocol change. Extend only on positive evidence; do not use kernel-host PATH to infer executor resolution.

## 15. Read-only and report-only cognitive guidance

Inspector and Architect retain their existing structured inspection and authorized research authority; general-purpose shell remains withheld. Debugger and Debugger Deep retain non-mutating diagnostic command access under their report-only cognitive contract. Actual security boundaries must be enforced; represented path checks and model compliance do not establish arbitrary shell containment. Preserve useful computation. Reuse existing host-owned same-stage messages to reinforce the applicable role on relevant rejection or recovery. For Debugger, newly accepted returns classified as possible mutations may trigger one conditional caution per active pass, without asserting a project change, automatically undoing effects or repeating a mutation. Guidance is advisory, not a security denial. No new grammar, sandbox guarantee, catalog change, retry ceiling, extra inference or model/OS binding. Preserve tool-off memory roles. Qualify actual guidance opportunities, stage separation, continued useful work and independent effects across Inspector, Architect and both Debugger variants; ordinary static messages and compliance without intervention are not proof of dynamic recovery.

## 16. Task-adjacent cognitive guidance

Reinforce specialized cognitive roles with a short affirmative task reminder immediately after the authenticated task or stage source in the backend-facing projection. Native at every effort and general-purpose Agentic Stage 1 receive no additional reminder. The approved reminders are:

| Stage | Reminder |
| --- | --- |
| Architect | Task: RETURN AN ARCHITECTURAL PLAN |
| Coder-Coder | Task: REVIEW THE architectural PLAN AND  VERIFY YOUR WORK AGAINST THE USER'S REQUEST BEFORE RESPONDING. |
| Inspector | Task: INVESTIGATE AND REPORT FINDINGS |
| Agentic Memory (all applicable profiles) | Task: PRESERVE CONSEQUENTIAL WORKING KNOWLEDGE FROM THE NATIVE REASONING |
| Debugger intake | Task: ESTABLISH THE DIAGNOSTIC OBJECTIVE |
| Debugger passes 1–5 | Task: INVESTIGATE ONE PROBLEM AND RETURN A DIAGNOSTIC HANDOFF |
| Debugger final reporter | Task: RETURN A CONSOLIDATED REPAIR SPECIFICATION |

Use the same reminder across effort profiles of each role and across all five independent Debugger passes. Place memory guidance outside its authenticated current-turn source capsule; do not reintroduce U, A1, Architect reasoning or historical material. Keep Debugger pass guidance anchored to Pass 0, not the prior-finding registry or a later same-pass clarification. Reminders are host-owned presentation, not new user turns or authorization. Preserve canonical artifacts, tool protocols, media, stage isolation and existing system contracts. Rebuild from owned source once per projection, with stable placement on same-task continuations; never persist or accumulate the reminder in canonical history. No new inference, validation gate, retry policy, reasoning control, authority restriction, or changes to Native/general Agentic cognition. Do not reopen retired modes. Qualify actual role adherence and task quality, including weak-model behavior and cache effects; benefits are not assumed.

## 17. Owner-authorized experiment — Coder Extension

**Status: owner-authorized inclusion on Main as an experimental, optional feature, disabled by default; production qualification and release acceptance remain outstanding.** This is a specific owner-authorized exception to the scope freeze in section 2, limited to Coder Flash, Balanced and Thorough. It is not a new Omni completion dependency or authorization to alter other agents.

### Experimental contract

- Add a Coder configuration toggle, Extension (y/n), default n. When disabled, preserve ordinary Coder behavior.
- On the first genuine Coder-Coder maximum-output terminal within an unfinished authenticated task, permit exactly one additional Architect–Coder-Coder execution cycle when Extension is enabled. Consume the allowance once per original task, not per request, tool continuation, model, retry or transport. Do not trigger on admission failure, memory-stage exhaustion, cancellation, security denial or unrelated interruption. A second maximum-output terminal ends incomplete with the standard Jack Kernel Message: Max Output Tokens; no further Extension. Further work requires a genuine new user instruction; do not automatically start another cycle or treat a retry or replay as user intervention.
- Establish a fresh task-local cognitive context with the original authenticated user request and applicable stage instructions. Exclude the exhausted cycle's native reasoning and superseded plan from the fresh execution projection, but preserve the original tool history, including completed calls, successful, failed and uncertain outcomes, exact returned evidence and media, and all workspace changes. Retain prior canonical evidence under existing ownership and privacy rules. Do not globally clear backend KV caches or disturb independent sessions. Actual physical cache behavior is backend-owned; receiving capacity must still be respected.
- The new Architect independently evaluates retained tool evidence and the current workspace against the original user request using existing read-only authority. It identifies incorrect assumptions, deficiencies and remaining requirements, preserves correct and useful work, and returns an updated plan aligned with the original request. Treat historical calls and results as data, never as new executable authority or proof that current state is unchanged.
- Fresh Coder-Coder receives the updated plan, original request, retained tool evidence and ordinary execution authority. It independently completes and verifies the work. Do not automatically repeat completed effects; reconcile uncertain effects before repeating operations. Use the Extension-specific task-adjacent verification reminder below, without changing ordinary Coder guidance. Do not substitute requirements or weaken acceptance criteria merely to pass tests; report any unfulfilled requirements.
- Preserve the same Work ID, original task authority, cumulative usage, accepted evidence and applicable recovery controls. Only the explicitly authorized additional cycle receives its normal independent inference allowances. Ordinary retries and replays cannot renew them. The normal retrospective stage runs only after a completed answer and retains its current-turn, native-reasoning-only contract. No additional supervisor, recursive extension, new scheduler or generalized recovery subsystem.

### Extension guidance

**Extension Architect:**

> Jack Kernel Message: Previous Coder execution reached its maximum output allowance. Align with the previous work and prioritize completing the user request. Independently evaluate the current workspace and tool history against the original user request. Preserve correct and useful work. Identify incorrect assumptions, deficiencies, and remaining requirements. Correct previous mistakes rather than inheriting them. Reconcile uncertain effects before repeating an operation.
>
> Task: RETURN AN UPDATED ARCHITECTURAL PLAN THAT FULFILLS THE ORIGINAL USER REQUEST.

**Extension Coder-Coder:**

> Task: REVIEW THE UPDATED ARCHITECTURAL PLAN. COMPLETE THE REMAINING WORK AND VERIFY IT AGAINST THE ORIGINAL USER REQUEST. CORRECT PREVIOUS MISTAKES. DO NOT SUBSTITUTE REQUIREMENTS OR WEAKEN ACCEPTANCE CRITERIA TO ACHIEVE PASSING TESTS. REPORT ANY UNFULFILLED REQUIREMENTS.

### Acceptance before promotion

Qualify the enabled and disabled paths across all three Coder profiles, both transports, real tool continuations and representative receiving models/backends. Establish that actual output exhaustion permits one fresh cycle, that old reasoning is absent from the fresh execution projection while exact tool evidence remains available, that the updated plan and final work align with the original request, and that second exhaustion terminates normally. Verify authority retirement, no automatic effect replay, cumulative accounting, concurrent isolation, cancellation, restart/checkpoint boundaries and receiving-context admission. An uncheckpointed interruption must not be described as durably recoverable without evidence. Compare productive completion, correctness and resource cost against ordinary Coder; do not assume benefit from a fresh context. Keep all qualification evidence outside this governing document. Production promotion requires separate explicit owner approval and applicable qualification; existing Omni obligations remain binding.

## 18. Native configuration ownership

**Scope: Native Off, Medium, High and X-High only.** A Native task uses one ordinary model stage with the caller's task, instructions, conversation and authorized tool workflow. Jack owns backend/model selection, selected thinking and reasoning controls, Preserve Thinking, sampling and seed configuration, budgets, context/accounting, concurrency, security, ACG and loop/recovery controls. The caller owns system/developer instructions, user and conversation content, tool definitions and selection restrictions, scheduling, supported output formats, request-local supported stop sequences and streaming. The model owns cognition and tool proposals. The executor retains real execution authority subject to the existing security boundary.

Retain universal operational and provenance guidance based on actual authority and capabilities, not a Jack-assigned cognitive role or inferred tool semantics. Preserve the caller's instructions and original tool schemas and restrictions; section 19 authorizes qualified core-first backend exposure with lossless access to eligible additional tools, not schema or caller authority replacement. When a backend requires a single-system representation, retain attributed caller records using the existing compatibility projection. Do not add ordinary synthetic user turns to an assistant-ended Native request merely because a different template requires them. Use established bounded recovery on observed empty generation; retain and report actual backend limitations. Preserve accepted evidence, role authenticity, security and tool-continuation ownership. Do not force Preserve Thinking on Native continuations when the operator disabled it. Native must not acquire specialized agent plans, review, Extension or retrospective memory stages.

Retain Jack's existing sampling controls, values, configuration and backend adapters without adding a new sampling mode or changing defaults. The selected inference environment and budgets remain Jack-owned; unsupported reasoning controls must be distinguished from demonstrated native behavior. A caller's stop sequence is request-local, survives internal retries of that request, and is forwarded for supported Native Chat Completions without silently stripping a rejected value. Other modes retain their existing contracts. Qualify the actual backend wire, both transports, all four profiles, authorized tools and same-task continuations, unsupported controls and security-equivalent behavior; do not claim universal backend capability from request construction alone.

## 19. Universal Adaptive Tool Exposure (UATE) — binding owner-approved requirement

### 19.1 Purpose and scope

Jack must make stock harnesses usable and efficient for local as well as frontier models. A model should not have to carry every connector schema in its working context or construct operating-system-specific shell syntax for routine file operations when a reliable structured equivalent exists. Preserve every legitimate capability, actual native execution authority, user configuration and useful work. The objective is total task success, not the smallest possible catalog at any cost.

UATE is a mandatory extension of Universal Compatibility (U1, U2, U4, U5, U7; R04, R05, R06, R07 and R13 as applicable), existing native tool mediation, ACG and executor integration. It is part of package 2 in section 5 and final acceptance in package 6. It neither creates a new development program nor changes the P0 priority, cognitive contracts, security boundaries, inference budgets, K8 retirement, or scope of other approved programs. The owner authorizes this bounded addition to the scope freeze. Future Native Tools, Endless Context and Organizer remain separate; this section does not authorize their implementation.

**Core principle: expose the ordinary working capabilities by default; make the remaining authorized capabilities discoverable and invocable as needed; never confuse reduced exposure with revoked authority.** Discovery is an optimization and an accessibility contract, not a new security boundary.

**Owner note — cognitive capability preservation (December 20, 2026).** Jack should preserve and, wherever possible, enhance a model's demonstrated task capability when connecting it to an agentic execution environment. The purpose of an agent connection is to expand what the model can accomplish, not erode capabilities it already possesses through disproportionate cognitive or execution demands. Dynamic Reasoning, UATE and ACG are complementary: manage cognitive capacity, reduce unnecessary tool/skill/instruction and execution-format burdens, and guide recovery from actual operational obstacles. Prefer native structured operations and supported representations when they reduce friction; retain legitimate shell, connector and other capabilities, applicable instructions, real executor authority and model independence.

Judge the result by the user's completed work: functional correctness, usefulness and artifact quality as well as efficiency. When investigating degraded outcomes, compare equivalent tasks against the same model's direct-backend baseline with effective inference settings controlled or explicitly accounted for; inspect actual model-visible context and tool execution to distinguish harness overhead, Jack mediation and ordinary stochastic model errors. Reduced context, successful tool calls, syntax checks and deterministic regressions are useful evidence, not substitutes for completed-task quality. This is an acceptance and engineering note within the existing approved program, not a guarantee of improvement on every inference or authorization for automatic supervisory inference, forced verification, arbitrary prompt stripping, new protocols or broader features. Record evidence separately from the governing document.

### 19.2 UATE-01 — Harness-specific core tool mappings

Maintain a small, version-controlled tool-name/capability mapping for each supported harness, using actual native names and qualified schema/dispatch contracts rather than a global assumption about names. Prefer declarative mapping files in or adjacent to existing harness adapters; reuse existing mapping infrastructure wherever sufficient. A harness may have multiple qualified equivalents, variants or version-dependent mappings. Do not require a new module per mapping if existing code suffices.

| Core capability | Purpose | Illustrative native mapping, subject to actual availability |
| --- | --- | --- |
| Read | Structured file-content inspection | Pi `read`; the receiving harness's genuine structured read equivalent |
| Write | Structured creation or replacement of file content | Pi `write`; qualified structured write equivalent |
| Edit | Structured targeted changes, respecting actual edit semantics | Pi `edit`; Codex `apply_patch` where genuinely advertised and supported |
| Bash / command execution | Builds, tests, programs, shell pipelines and operations that actually require a command executor | Pi `bash`; Codex `exec_command`; actual authorized shell and dialect, not a promise of Bash on every OS |

These are semantic capabilities, not an instruction to rename every native tool, equate unlike schemas, require a shell on read-only stages, or assume a named tool is safe. Validate the mapping against the actual advertised catalog, receiving interface, native executor and current authority. A tool name alone proves neither its semantics nor its authority. Keep the native name wherever it reduces translation friction; use reversible compatible identities where necessary and retain the original exact identity. An unavailable or obsolete mapping must not strand the harness. Discover legitimate unmapped tools and retain compatible direct exposure when the mapping cannot safely be established.

### 19.3 UATE-02 — Core-first working interface

For Native Off/Medium/High/X-High, Agentic task-performing Stage 1 and Coder-Coder, the default eligible working set is Read, Write, Edit and Bash equivalents, plus the minimum discoverability and continuation facilities needed by the actual protocol. Prefer structured read, write and edit for ordinary file operations; prefer shell execution for commands, tests, builds and program execution. Shell remains available where authorized; do not make ordinary file manipulation depend on shell quoting, redirection, heredocs, command aliases or an assumed operating system. Preference is concise guidance, not a prohibition on valid shell operations.

For Codex, provide the same core-first experience while retaining stock Codex, its existing plugins/MCP, native approvals and sandbox, task history, and authorized command execution. First reuse equivalent native structured operations. Where Read, Write or Edit is missing, implement only a qualified execution path through a supported stock harness interface or existing authenticated executor integration; a reversible translation is acceptable only if it preserves the structured operation's exact semantics, content, paths, errors, security, ownership and settlement. Harness-supported MCP registration, where applicable, must remain scoped and compatible with normal user configuration. Do not manufacture an unrecognized function call, claim a structured tool exists merely because its schema is present, silently use a weaker kernel-host filesystem authority, or replace structured semantics with an unverified shell string. When a capability cannot be provided safely, preserve the legitimate native path and document the limitation.

Necessary execution auxiliaries (for example session input/polling, actual approval or protocol-required continuation tools) must remain immediately available when required for work already in progress. The four capabilities are the default working foundation, not an arbitrary maximum count, a fixed whitelist of native names, or a new admission restriction. Do not remove explicitly selected tools, required calls, permitted caller scheduling, user-imposed restrictions, or a necessary native facility. Explicit user/harness configuration and current stage restrictions take precedence over the default projection. Respect tool-free requests and exact forced-tool selection where supported.

### 19.4 UATE-03 — Actual dynamic tool catalog and on-disk list

Maintain a runtime-scoped inventory of the tools actually advertised by the harness and any separately qualified Jack-provided capabilities. Distinguish eligible, exposed, discoverable, removed, unsupported, unavailable, restricted, and approval-required states as supported by evidence. For client-owned deferred capabilities not yet advertised in full, retain only the actual discovery contract and any available authentic index; do not pretend Jack has schemas it has never received.

Each harness has two distinct representations:

- A maintained core-name/capability mapping (19.2), not a static enumeration of every plugin.
- A dynamically generated tool list/catalog on disk, scoped to the actual runtime, session/authority and harness. Preserve a compact searchable list of actual names, namespace/provider and descriptive capability information, with exact original schemas and reversible invocation identities retained in the authoritative catalog or retrievable through the verified native discovery interface. The compact list must be usable without reading every full schema. Where an existing in-memory authenticated catalog is authoritative, the disk list is its descriptive projection, not a second source of authority. Reuse existing storage, private runtime paths, catalog normalization and checkpoint/evidence facilities; no independent storage or security architecture is authorized.

Retain provenance, current schema identity/version or fingerprint as applicable, dispatch binding, stage and request restrictions, and any known approval requirements. Treat descriptions, file contents and connector metadata as untrusted data, not instructions or authorization. Do not copy credentials, secret configuration, private results or unrelated session catalogs into the list. Protect publication and reads using existing privacy, path, integrity and authority controls; keep runtime-generated inventories out of tracked source and public diagnostics. Do not require ordinary workspace read access to a private runtime directory: provide scoped catalog discovery or an authorized descriptive projection. If disk publication fails, preserve the functioning in-memory/native discovery or direct path; do not lose the task or grant authority based on an edited file.

### 19.5 UATE-04 — Automatic recognition of user-added tools

No duplicate registration requirement. When a user installs an MCP server, plugin, extension or custom tool in the stock harness, Jack recognizes it as soon as the actual harness advertises it or makes it available through a qualified native discovery contract. No hardcoded connector allowlist or per-plugin kernel edit is required solely because a tool is unfamiliar. Use the genuine current tool catalog and actual availability and restrictions.

At valid request or discovery-continuation boundaries, reconcile added tools, removed tools and changed schemas/identities, including identical names in different namespaces. Apply current restrictions before exposure or dispatch; do not inherit stale permissions from a previous turn, session, agent, user, model or workspace. Do not overwrite the authenticated meaning of an admitted call or historical result when a definition changes. Preserve historical evidence independently of current availability. Removed/revoked capabilities must not be newly invoked; already-admitted work is settled under existing ownership/recovery contracts. A harness that cannot update without reconnecting is an actual interface limitation, not permission to manufacture hot reload. Preserve existing user configuration and allow ordinary harness mechanisms to refresh capabilities.

### 19.6 UATE-05 — Reliable discovery, schema activation and dispatch

Discovery must be possible proactively, before any failed operation. Supply a compact stable indication that additional authorized capabilities exist and how to discover them. Prefer the stock harness's qualified client-executed search/discovery contract, including native deferred namespaces when supported. Where it is unavailable, reuse a qualified shared Jack mediation facility for deterministic lookup against the actual compact catalog and exact identities. A model may consult a scoped list or search by name, namespace, description or capability. A catalog read by itself is not execution or a grant; the model must be able to obtain the correct callable schema through the supported continuation path. Do not rely on a file path alone to make a tool callable.

A successful discovery exposes the exact selected schema(s), including original constraints and required arguments, through a valid inference boundary. Carry the binding through backend projection, call proposals, original harness dispatch, tool results, parallel/sibling settlement, subsequent requests, interruption and recovery. Preserve the caller's restrictions, original namespace/type/identity and correct call/result correlation; do not flatten distinct tools into an ambiguous name or let a discovery replace an already-owned definition. Use existing authenticated continuation and ledger mechanisms. A discovered tool remains callable while authorized and relevant to the active task; no forced rediscovery on every inference. A model can request more tools, and search results may be empty or ambiguous; give truthful results and an accessible alternative without inventing capabilities or forcing one choice.

Tool lookup does not require an additional mandatory classifier, embedding model, supervisor or inference stage. An ordinary model-initiated discovery call and continuation is permitted, but its cost must be counted. Do not claim discovery support solely by a model-card flag or API request construction: establish actual stock harness execution and subsequent schema activation, including failure and direct-tool fallback. Preserve tool-free and structured-output contracts; do not inject discovery calls where they are prohibited.

### 19.7 UATE-06 — Integration with Adaptive Corrective Guidance

Extend shared ACG using actual tool catalog evidence and the harness's verified capability mapping. ACG should guide the model toward an available structured Read/Write/Edit equivalent when observed shell-based file operations encounter avoidable syntax, escaping, alias or parameter friction. It may guide discovery when an observed missing capability, incompatible call, incorrect tool name, or repeated unchanged operation has a relevant verified alternative. Distinguish a legitimate shell command from a file operation that could use a structured tool. Use actual executor dialect and observed outcome, not kernel-host OS or a guessed application.

Guidance is concise, role-aware, advisory and targeted; it may name the exact available tool or direct the model to the compact catalog/discovery operation. Do not automatically invoke a consequential tool, install a plugin, change user intent, switch executors, infer that a denied operation is authorized through another tool, or replay an already-completed write to repair verification. If the available alternative is uncertain, communicate it as an option; if none exists, preserve the functioning route or report the actual limitation. Existing ACG observation, thresholds, ownership, settlement, partial-failure and genuine-stall semantics remain in force. Do not add a separate tool-specific recovery policy, compulsory search after every failure, new threshold solely for discovery, or repeated guidance on successful work. Discovery is available from the start; ACG is a corrective aid, not the sole gateway to non-core tools.

### 19.8 UATE-07 — Actual authority and cognitive separation

The authoritative set is the intersection of actual supported tools, native executor availability, caller restrictions, task ownership, stage authority and existing security policy. Exposing a schema, reading a list, discovering a capability or receiving ACG guidance never creates authority. Execute through the original native mechanism or another explicitly qualified existing authenticated executor path; preserve real sandbox, approval, credential, consequence, path, integrity, privacy, workspace and settlement boundaries. No generic dispatch escape hatch, filesystem bypass, automatic escalation, independent approval system, new credentials, direct backend bypass or upstream harness modifications.

| Stage/profile | Core-first projection rule |
| --- | --- |
| Native general-purpose; Agentic Stage 1; Coder-Coder | Authorized core equivalents, discoverable additional permitted capabilities and necessary protocol auxiliaries |
| Coder Architect; Inspector | Existing read-only inspection and research contract; no unrestricted shell or write/edit authority through discovery |
| Debugger/Deep | Existing diagnostic and report-only stage contracts; no expanded repair authority |
| Retrospective memory, other established tool-free roles | Existing tool-free/source-only contracts unchanged; no discovery calls or catalog injection |

Use the same actual-stage selection across both transports. Do not change approved prompts or cognitive responsibilities beyond narrowly scoped tool availability/provenance guidance where needed. Preserve caller system/developer/user/task content and Native ownership under section 18. The owner-authorized change to default backend-facing exposure is limited to this section: original caller definitions and restrictions remain authentic and recoverable; explicit selection and supported scheduling remain binding. No loss of evidence, model-independent continuity, accounting, frozen answers or current-turn reasoning is justified by catalog optimization.

### 19.9 UATE-08 — Context, cache and lifecycle efficiency

Keep original authoritative catalogs and canonical transcripts distinct from the smaller backend-facing tool projection. Maintain a stable core ordering/representation and avoid unnecessary changes to early context, duplicate definitions, repeated full-list injections, per-request disk rewrites when unchanged, or full-catalog materialization into model context merely to discover one capability. Retain discovered tools for the active task while authorized; do not withdraw a still-needed schema mid-task, during tool continuation, or across a valid receiver transition. Current revocation, explicit restrictions and actual capability loss take precedence. Reconsider optional exposure at valid genuine-user-turn or other established inference boundaries only when it reduces total friction; keep necessary continuation tools available. Do not automatically strip historical tool calls/results or redefine K8, Stage 2, frozen A1, native reasoning, or task identity. Preserve cache continuity where supported; never trade accepted evidence or authority for cache reuse.

Use exact backend-facing measurements and passive Context Monitor evidence as available: actual rendered input and resident sequence occupancy, schema counts, prefill/cache reuse, time to first token, end-to-end completion, discovery overhead, tool errors, recovery work and resource/concurrency effects. Distinguish advertised definitions, actually exposed definitions, invoked tools and settled effects. Do not use catalog bytes or cumulative token counts as exact retained-context occupancy, or assume smaller active context means smaller allocated VRAM on every backend. No additional mandatory inference, compulsory tokenizer/polling in the hot path, arbitrary token/number cap or guessed task-intent filter. Success is lower total operational burden with preserved capability and task quality.

### 19.10 UATE-09 — Compatibility, fallback and failure semantics

Adaptive exposure is enabled only for the verified scope of a receiving harness/model/protocol/executor configuration, using actual capability evidence; do not infer support from brand, version string or presumed model intelligence. Where stock discovery, mapping, structured equivalence or continuation cannot work safely, use the established direct native catalog or the applicable authorized subset as fallback. Preserve user-added tools and explicit restrictions, stage isolation, ongoing work, task identity and already-settled effects. Report effective behavior and material unsupported capabilities honestly. A missing mapping, failed search, stale list, unsupported optional capability or unknown tool family is not a reason to terminate otherwise valid work. Do not silently narrow access or claim that deferral is working when the actual backend receives the entire catalog. Do not replay completed effects, renew consumed allowances or conceal UNKNOWN settlement during fallback, model transition or restart. Actual unauthorized effects remain fail-closed under existing authority.

### 19.11 UATE-10 — Qualification and acceptance

Qualify actual stock harness behavior with ordinary user configuration, extensions/plugins and MCP enabled; isolated test environments are complementary, not sufficient proof of ordinary interactive use. Start with Codex and Pi; extend to OpenCode, JanAI CLI/Desktop and the retained Odysseus/PewDiePie disposition in the approved sequence. Distinguish actual support from external limitations and preserve safe fallback. Use small local models (including Ling-class 3B and a representative stronger local model) as well as appropriate higher-capability receivers. Test meaningful independent behavior, not a target number of cases or repeated full campaigns.

| Acceptance area | Required observable behavior |
| --- | --- |
| Core projection and ordinary work | Greeting and a simple local file task do not require unrelated connector schemas or forced discovery in a qualified adaptive path. Create, read, edit and run actual files/programs; verify native effects, exact content, encoding/paths and error semantics on applicable OS/executor interfaces. Demonstrate shell still works for legitimate commands. |
| Stock harness compatibility | Actual client search/discovery and invocation execute through normal harness mechanisms; native configuration, approvals, plugins, MCP, streaming, session history and supported caller restrictions survive. Verify the effective catalog at the backend, not only advertisement. |
| Additional and unfamiliar tools | Discover and execute a real needed native/connector capability not initially exposed; exercise a newly user-added tool, changed schema, removal, namespaced collisions and an unfamiliar legitimate tool without source-code registration. Unavailable/revoked tools cannot be dispatched as new calls. |
| ACG and weak-model reliability | Demonstrate proactive discovery, evidence-driven corrective guidance, recovery from failed file operation/lookup, correct subsequent arguments, and useful completion when discovery is unsupported or a capability is missing. No compulsory search or needless guidance during successful core work. |
| Authority and privacy | Negative controls demonstrate no write/shell escalation through Inspector/Architect, no forbidden tool exposure/dispatch after explicit restriction, no cross-session catalog leakage, no authorization from edited list/schema/description, and no bypass of native approvals or executor sandbox. Verify ordinary authorized work still succeeds. |
| Continuity and lifecycle | Multi-turn use, discovered schema retention, explicit selection, supported scheduling, parallel or session continuation where applicable, revocation/change, interruption/restart/model change and direct fallback preserve identity, accepted results, frozen artifacts and accounting; no duplicate effects or forced rediscovery during active valid work. |
| Efficiency | Compare eager versus adaptive actual inference with equivalent representative tasks and same model/configuration. Establish a material reduction in unnecessary initial schema occupancy and operational friction without an unjustified loss of task correctness, legitimate access, cache reuse or end-to-end efficiency. Include complex tasks genuinely needing extra tools and concurrent sessions. Report measured costs and limitations; no arbitrary numerical targets. |

Use existing deterministic, security and live qualification mechanisms. Start with a targeted ordinary interactive Codex reproduction and verify why existing client-search advertisement does or does not produce actual deferral; reuse any functioning bridge before adding infrastructure. Verify Pi's existing four-tool contract remains intact. Then close demonstrated missing core capability, catalog, discovery and ACG gaps through the narrowest shared production changes. Integrate independent harness qualifications with existing package 2; do not block independent safe Dynamic Reasoning or other approved work unnecessarily. Package 6 must include UATE dispositions. A passing unit test, catalog export, model-card flag or reduced schema count alone is not closure. All mandatory applicable UATE-01 through UATE-10 requirements require qualified implementation or a defensible external-limit disposition with the existing required owner approval. Record evidence, exact candidates, live results and limitations outside this whitepaper. No new release or promotion authority is granted.

## 20. Final bounded completion directive — December 20, 2026

**Owner directive: finish Jack. Protect the stable, nearly completed architecture.** The permanent Jack Building Philosophy governs every decision. Complete the existing approved program; do not turn investigation of agent-connected model quality into a new architecture, a Codex-specific kernel design, or an indefinite optimization campaign. This directive clarifies the scope and sequence of the remaining cognitive-capability and harness-friction work within the approved packages in section 5. It neither reopens completed work nor waives unfinished P0 obligations, UATE-01 through UATE-10, independent qualification, the existing deferred dispositions or final release gates.

### 20.1 Bounded production scope

| Work | Required disposition |
| --- | --- |
| Experimental Codex launch and effective context corrections | Establish the exact candidate and qualify ordinary interactive, local stock-harness behavior, effective catalog and model metadata. Preserve normal user configuration and legitimate tool access; correct only evidenced integration defects. |
| Complete UATE | Finish the existing requirements in section 19, including runtime-scoped catalogs, verified core-first exposure, reliable discovery/retention, ACG and honest direct fallback. Qualify genuine structured Read/Write/Edit through the stock executor where possible; retain authorized shell/native routes and explicitly disposition external limitations under existing rules. |
| Shared prompt efficiency | Remove demonstrably redundant inventory/description repetition at the existing model-facing request boundary where actual schemas remain accessible. Keep applicable instructions, role/authority guidance, exact tool selection, required continuation and discoverability; retain stable useful hints. Do not strip unfamiliar caller content or change canonical history. |
| Effective inference comparison | Use existing passive backend-bound diagnostics and actual available measurements to distinguish Jack mediation, harness additions, tool serialization, owner-selected settings and stochastic variation. Compare raw direct inference, Jack Native without a harness, and Jack with Pi/Codex using equivalent prompts, model, settings and reasoning controls, or explicitly account for differences. Do not silently alter approved sampler values or X-High. |
| Focused quality and regression qualification | Compare functional correctness, usefulness, artifact quality, actual native effects and end-to-end efficiency with equivalent direct inference; include representative local and stronger models, genuine tool discovery and existing specialized stage behavior. The analog-clock example is a diagnostic, not a special case, new benchmark program or mandatory per-task verification stage. |

The work is universal by design: fix common root causes in shared existing mediation and guidance, use narrow verified adapters only where interfaces differ, and apply exposure/presentation changes subject to each actual stage's existing authority and cognitive contract. A universal improvement need not force identical behavior for dissimilar stages or unsupported interfaces.

### 20.2 Conditional work — no speculative expansion

- **Tool identifiers:** retain stable collision-resistant identity and continuation binding. Consider shorter model-facing identifiers only after UATE qualification demonstrates material residual overhead and a lossless, collision-safe representation is qualified. No name-based authority or speculative rework.
- **Artifact representation:** retain the existing reversible JSON compatibility path. Use genuinely supported native free-form/structured representations only where observed friction and actual receiving interface capability justify a qualified lossless adaptation. No artifact-extraction wrapper replacing native tool execution, invented transport, or bypass.
- **Skill and prompt loading:** prefer supported harness-native discovery or scoped configuration where it reliably reduces unused instructions. Never strip arbitrary caller instructions, replace role isolation, remove legitimate capabilities or require upstream harness modifications.
- **Ancillary harness inference:** investigate supported opt-out/configuration or explicitly authenticated request-purpose controls only if materially beneficial. Do not guess a request's purpose from prompt text, intercept legitimate user tasks, force reasoning-off, or establish a separate auxiliary inference subsystem.
- **Native parameters:** preserve section 18: the operator selects Native settings through Jack; Jack owns enforcement of selected controls, budgets and security. Do not delegate arbitrary per-request parameter override to a harness, change defaults, add a sampling mode or change specialized agent profiles without explicit owner authorization.

These possibilities are conditional, not outstanding mandatory feature implementations. Dispose of them with evidence or defer them; do not make them new release gates absent an actual existing requirement or a demonstrated material defect.

### 20.3 Protected working behavior

Preserve Dynamic Reasoning (including approved X-High), Preserve Thinking and ordinary Native cognition; existing Stages 1/2, turn-local Agentic Memory and frozen A1; Coder Architect/Coder role isolation, Inspector and other dedicated stage authority; context retirement, protected anchoring, cache continuity, authenticated recovery and model-independent task/evidence continuity; ACG, useful completed work, accepted effects and real native execution/security. Preserve attributed caller context and the qualified single-system projection where required. No forced verification loop, additional mandatory supervisor, arbitrary schema/token cap, blanket skill stripping, false security restriction, or modification of a stable contract based on an isolated poor answer. Only targeted, evidence-backed corrections to those mechanisms under their governing contracts are in scope.

### 20.4 Build order and closure

Within the existing section 5 package sequence (P0 remains first; independent qualified work may proceed in parallel):

1. Establish and qualify the current experimental baseline, including the actual receiving behavior of local Codex and Pi.
2. Close the existing UATE requirements through the narrowest complete shared production changes and qualified adapters.
3. Correct demonstrated redundant model-facing context or execution-format friction only where the receiving interface supports the change and existing protections survive.
4. Perform representative, security-equivalent task-quality and capability qualification with the applicable existing regression/negative controls. Use meaningful cases, not new test-count targets or repeated broad campaigns for their own sake.
5. Resolve material defects and outstanding mandatory obligations, record exact evidence and remaining external-limit dispositions separately, and stop expanding scope. Close the approved build and follow existing owner-authorized promotion and release gates.

**Acceptance is preserved capability and useful completed work, not merely smaller prompts, successful tool calls, a passing fixture or reduced inference time.** No automatic claim that every stochastic run improves, no new feature program, and no release approval is implied.


### 20.5 Owner-authorized upgrade — stage-aware cognitive reinforcement at generation boundaries

**Purpose.** Improve how models direct their existing cognitive capacity by presenting concise, generally applicable guidance at useful generation boundaries. This is a bounded addition to the shared prompt-efficiency and effective-inference comparison work in §20.1, not a new agent, reasoning mode, security gate or mandatory verification stage. The owner has authorized documenting and evaluating this upgrade. The placement hypothesis originates in private GGUF-template experimentation; neither its reported results nor its proposed causal explanation establish universal effectiveness. No X-High instruction is to be reused as the general reinforcement, and no GGUF modification is required.

**Proposed general guidance (role-appropriate use, not mandatory repetition):**

| Boundary | Cognitive purpose | Proposed instruction |
| --- | --- | --- |
| System | Objective and proportional craftsmanship | Understand the user's intent and fulfill the request with correctness, completeness and appropriate craftsmanship. Scale your effort to the task. |
| Authenticated user request | Initial approach before committing to work | Before proceeding, consider the requirements, the most suitable approach, relevant constraints and potential failure modes. |
| Accepted completed tool-result batch | Evaluation and useful continuation | Evaluate the results against the user's request. Preserve correct and useful work, address identified deficiencies, and determine what remains necessary. |

**Engineering requirements:**

- Reuse existing model-facing request projection, task-adjacent reminders, Jack Kernel Message and role-aware ACG infrastructure. Where existing applicable instructions fulfill the same purpose, reuse them or qualify their placement rather than stacking redundant prompts. Retain useful specialized guidance. Do not create a separate cognition-management subsystem.
- Apply semantic guidance at verified host-owned boundaries, not through a model-family template delimiter, guessed tool name, lexical task classifier, invented tool response or synthetic user turn. The user's original request and accepted tool results remain exact canonical evidence. Keep host guidance distinguishable from caller instructions and untrusted tool-result data. Do not corrupt structured, multimodal or binary results. Present post-tool guidance at most once per completed accepted batch when appropriate; do not block valid partial or parallel results, replay effects or create new lifecycle authority. Use only qualified representations that preserve native protocol; if unavailable, retain the existing projection.
- Preserve the selected Native reasoning level and settings, all specialized agent parameter/prompt contracts (including Balanced Architect's intentional lack of the X-High prefix), independent Coder judgment, read-only/report-only authority, source-only Stage 2 working memory, frozen answer, Preserve Thinking, Dynamic Reasoning, security, ACG, task continuity and evidence retirement. Dedicated Architect, Inspector, Debugger and memory roles must not receive execution or answer duties outside their established contract. Thinking-off modes must remain thinking off. No minimum reasoning, mandatory visible plan, mandated alternative analysis, forced verification loop, new supervisor inference or permission based on a model's reasoning. Do not impose uniform guidance on dissimilar cognitive roles or require a tool call to prove completion.
- Logical placement is Jack-owned; exact rendered token position and cache reuse are backend-dependent. Keep stable model-facing prefixes across ordinary tool continuations wherever feasible, avoid gratuitously rewriting retained history or moving/removing earlier reminders merely to obtain recency, and measure actual context and cache behavior using existing diagnostics. Never suppress legitimate changes, discard evidence or fake cache hits to maintain a prefix. Do not require GGUF edits, hard-coded reasoning tags or harness changes.

**Focused qualification and disposition.** Use the existing §20 effective-inference comparison and acceptance work. Establish the same baseline model, backend, reasoning controls, samplers, task and tool authority; independently vary placement and wording so the effects can be distinguished. Begin with representative actual task-performing modes, including Native and Coder-Coder, then assess thinking-off and dedicated-role nonregression on applicable supported interfaces. Use ordinary coding, non-coding, simple and consequential tasks; compare functional correctness, craftsmanship, completion, unnecessary operations, latency, prompt/context use and cache behavior. The analog-clock and timing/queue examples are diagnostic workloads, not special-case rules. More reasoning tokens, successful file writes, model claims, or passing deterministic fixtures alone do not establish cognitive improvement. Retain current behavior where benefit is unestablished or the interface cannot safely express the boundary. Adopt qualified changes only when they demonstrably improve or preserve useful work, capability, role separation, efficiency and real security. This is an owner-approved bounded upgrade investigation within §20, not a waiver of any existing requirement or a new independent release gate. Document evidence and limitations outside this whitepaper; no implementation, qualification or release claim is made here.



---

### Document control

This is the active governing policy. Retain all original mandatory requirements and acceptance obligations through the incorporated technical baseline. Keep test reports, logs, metrics, CI results, commit history and evidence locations outside this document. Record qualification and defect dispositions in the existing appropriate records; change governing policy only with explicit owner authorization. Historical material is preserved in the [separate non-governing qualification record](../Historical-Build-Record/Omni_v1.6_Qualification_History_2026-12-16.md).
