# Jack Kernel Omni Whitepaper v1.6
## Focused Completion and Evidence-Driven Engineering

**Governing build document | December 17, 2026 | v1.6, policy-only completion-plan revision**

**Programmable Cognition, Deterministic Control.**

### Executive directive

Finish Jack. Stop expanding a nearly completed correction into an open-ended search for hypothetical defects. Development exists to improve real task completion, useful cognition, genuine security, universality and efficiency. It does not exist to maximize source changes, restrictions, regression counts, audit findings or the number of completed checklists.

This revision governs execution discipline and closure, not a replacement of approved cognitive architecture or security contracts.

**Use evidence to decide what needs work. Use live operation to establish what works. Fix real remaining defects and stop when the requirement is satisfied.**

This document is the active execution and closure authority for Omni. The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) remains unchanged and superior to implementation preferences. [Omni v1.5](Jack_Kernel_Omni_Whitepaper_v1.5.md) is incorporated by reference as the retained technical requirements, architecture, acceptance criteria and source lineage (including its retained v1.4/v1.3 and earlier obligations). Its technical requirements remain binding unless explicitly superseded by the owner. This revision supersedes its open-ended investigation and work sequencing interpretation, including any reading that prevents controlled safe live testing until every earlier acceptance item is formally closed. It does not waive final release gates, delete findings, approve a new feature, or authorize a merge except by explicit owner decision (section 9).

## 1. Development baseline

Work from the current owner-approved baseline. Record exact candidate, installed harness, model and runtime configuration in separate qualification records. Preserve a verified rollback point. Do not infer implementation gaps from historical OPEN entries; consult the existing [R13 register](Omni_R13_Failure_Path_Register.md).

## 2. Freeze the program's scope

The goal is completion of the existing owner-approved Omni program. No discretionary scope expansion.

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

The owner directs completion of Omni in the following dependency order. These six work packages organize the existing requirements; they do not replace P0, the technical acceptance matrix, sections 5A–F below, or any retained security and release obligation. Use the current qualified Main development baseline and retain an exact rollback point. Independent work may proceed concurrently where safe. Security exposure containment remains immediate.

| Order and objective | Required work | Exit condition |
| --- | --- | --- |
| 1. **Close P0 — immediate priority** | Group R07 durable recovery with R06 model independence, R13-27 incomplete-handoff continuity and accounting/settlement corrections; group R03 structured output and R02/R10 terminal integrity where they share a boundary. Exercise actual interruptions, restart, receiver changes, supported native/staged format contracts, and preservation of accepted results, frozen answers and safe partial work. Complete remaining consequential R13 dispositions and applicable R01–R13 requirements. Use existing authority, checkpoint and accounting infrastructure; never replay an effect merely to recover evidence. | Every mandatory P0 requirement has a qualified implementation or an explicitly justified, owner-accepted external limitation under the retained acceptance rules. No unresolved verified mandatory defect. |
| 2. **Universal harness compatibility — parallel where safe** | Prioritize stock Codex and OpenCode alongside targeted Pi interruption, restart, model-transition and capability qualification. Complete applicable JanAI CLI/Desktop work; Odysseus/PewDiePie remains set aside in the immediate operating sequence, not removed from the governing disposition. Verify actual MCP, web, vision, tool schemas, native edits, permission/authority, streaming, transports, multi-turn continuity and supported structured outputs. Retain OS portability requirements. Repair only genuine shared-contract or distinct adapter gaps. | Applicable interfaces, native effects and boundaries are independently qualified, with unsupported or unavailable capabilities explicitly disposed of. |
| 3. **Dynamic Reasoning and Synthetic Tokens — next major build** | F1, PCA and BCI: establish exact native channel/token accounting and actual receiver capacity; qualify protected context anchoring and native rolling; complete independent reasoning/output enforcement and continuation accounting without improper allowance renewal; activate only qualified production adapters; finish passive Context Monitor observations of the actual receiving sequence. Start with llama.cpp reference qualification and actual LM Studio interfaces; retain the original applicable server matrix, v1.4 budgets as amended in section 5E and all seven gates. Iterate related prerequisites together if necessary. | Qualified extended inference on supported backends; truthful conventional fallback on unqualified ones; no invented occupancy, control, budget or capability claims. |
| 4. **Remaining agent engineering** | Complete approved Coder-Hybrid independent Architect/Coder model selection at existing stage boundaries, retaining receiving-model capability and context validation, task/authority/evidence ownership, accounting and cognitive separation. Finish A6 Debugger/Deep report ownership, persistence, interruption and continuation, privacy, useful findings and final report assembly under sections 13 and 15. A7 remains conditional. | Applicable hybrid handoffs and Debugger lifecycle/transport requirements qualified without new scheduler, supervisory inference or unnecessary restrictions. |
| 5. **Architectural rationalization** | F2–F4: keep retired One-Shot Max unavailable; remove obsolete mode-specific implementation only after proving active dependencies and recovery/compatibility consequences. Complete existing approved retirement of Ultra, legacy TAS/Deep Research, legacy Deep Reasoning and Agentic Translated as applicable under the retained scope. Preserve shared runtime, security, evidence, active capabilities and safe selector migration. Earlier dependency-safe retirement is permitted where it eliminates obsolete obligations. | Approved retirements are complete, active dependencies remain intact, and migration/compatibility behavior is verified. No obsolete-mode repair merely to satisfy stale tests. |
| 6. **Final combined acceptance and Omni closure** | Resolve all remaining binding K/S/U/A/F and R-series obligations, including K8 retirement, SCI, ACG, applicable backend/harness/OS coverage, real security, performance and version/release requirements. Use one pinned candidate and existing combined gates. Reuse prior evidence only where relevant behavior and conditions remain equivalent; requalify affected contracts, preserve rollback and evidence lineage, and record actual limitations. | All applicable mandatory release gates and dispositions satisfied; explicit owner approval before final closure, Main promotion of subsequent candidates or package publication as applicable. |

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
- A6: finish the approved Debugger/Deep report lifecycle and ownership work actually absent. A7 remains conditional; do not invent a replacement memory contract. Qualify existing ACG domains rather than redesigning prompts.
- Coder-Hybrid and model-independent task continuity: satisfy applicable approved existing requirements; no new scheduler or mandatory model assignment. Do not confuse the future routing capability with a P0 prerequisite beyond the established continuity requirements.
- **Binding Architect isolation clarification (SCI/A2, December 14, 2026):** caller-supplied system/developer instructions, including admission-collected secondary system context and Responses instructions, belong to Coder-Coder only. Do not send them to Architect as system instructions, quoted context or role directives. Architect receives its Jack-owned planning/inspection contract and security/provenance instructions, the exact active user objective as task source data, relevant historical memory and authorized inspection evidence. Coder-Coder receives the intact caller instructions, user objective and advisory plan. Retrospective Stage 2 remains source-only. This supersedes the earlier SCI interpretation requiring caller system context in Architect. Apply to every Coder profile using the shared Architect stage. Preserve security, active-user task integrity, stage authority and native caller behavior. No new prompt or subsystem.

The governing harness families remain Pi, Codex, OpenCode, JanAI CLI/Desktop, and Odysseus/PewDiePie; the latter may remain set aside in the current operational sequence as directed by the owner, without silently dropping its governing disposition. Do not repeat a qualified shared invariant for every permutation solely to increase test volume; independently establish genuinely different interfaces, capabilities and executor boundaries.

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

Extend existing shared operational observation and role-aware ACG to identify repeated accepted exact operations with unchanged evidence, independent of reported success or failure. Give concise advice at meaningful thresholds, preserve authorized repetition and useful work, and do not treat unknown effects as success. No tool-, model-, harness- or OS-specific recovery policy, arbitrary retry ceiling, read denial, semantic validator, new mandatory inference, supervisor, prompt rewrite or recovery subsystem. Preserve existing security, stage authority, accounting, mutation-cycle containment and independently valid siblings. Do not reopen this correction without new material evidence.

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

Retain universal operational and provenance guidance based on actual authority and capabilities, not a Jack-assigned cognitive role or inferred tool semantics. Preserve the caller's instructions and tool schemas; when a backend requires a single-system representation, retain attributed caller records using the existing compatibility projection. Do not add ordinary synthetic user turns to an assistant-ended Native request merely because a different template requires them. Use established bounded recovery on observed empty generation; retain and report actual backend limitations. Preserve accepted evidence, role authenticity, security and tool-continuation ownership. Do not force Preserve Thinking on Native continuations when the operator disabled it. Native must not acquire specialized agent plans, review, Extension or retrospective memory stages.

Provide backend-default sampling (omit sampler fields) and operator-configured sampling using existing supported backend adapters. Retain legacy saved sampler values and explicit environment settings; do not silently reinterpret them. The selected inference environment and budgets remain Jack-owned; unsupported reasoning controls must be distinguished from demonstrated native behavior. A caller's stop sequence is request-local, survives internal retries of that request, and is forwarded for supported Native Chat Completions without silently stripping a rejected value. Other modes retain their existing contracts. Qualify the actual backend wire, both transports, all four profiles, authorized tools and same-task continuations, unsupported controls and security-equivalent behavior; do not claim universal backend capability from request construction alone.

---

### Document control

This is the active governing policy. Retain all original mandatory requirements and acceptance obligations through the incorporated technical baseline. Keep test reports, logs, metrics, CI results, commit history and evidence locations outside this document. Record qualification and defect dispositions in the existing appropriate records; change governing policy only with explicit owner authorization. Historical material is preserved in the [separate non-governing qualification record](../Historical-Build-Record/Omni_v1.6_Qualification_History_2026-12-16.md).
