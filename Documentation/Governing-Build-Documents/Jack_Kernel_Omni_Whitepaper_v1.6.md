# Jack Kernel Omni Whitepaper v1.6
## Focused Completion and Evidence-Driven Engineering

**Governing build document | December 14, 2026 | amended December 15, 2026: Live Test Results and Discoveries | PR #188 | experimental/inspector**

**Programmable Cognition, Deterministic Control.**

### Executive directive

Finish Jack. Stop expanding a nearly completed correction into an open-ended search for hypothetical defects. Development exists to improve real task completion, useful cognition, genuine security, universality and efficiency. It does not exist to maximize source changes, restrictions, regression counts, audit findings or the number of completed checklists.

The owner has directed a focused new whitepaper because the preceding program repeatedly expanded, confused implementation with qualification and introduced avoidable complexity that required subsequent correction. The K8 archive-before-commit dependency is a concrete example. This revision changes execution discipline and the route to closure, not the approved cognitive architecture or security contracts.

**Use evidence to decide what needs work. Use live operation to establish what works. Fix real remaining defects and stop when the requirement is satisfied.**

This document is the active execution and closure authority for Omni. The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) remains unchanged and superior to implementation preferences. [Omni v1.5](Jack_Kernel_Omni_Whitepaper_v1.5.md) is incorporated by reference as the retained technical requirements, architecture, acceptance criteria and source lineage (including its retained v1.4/v1.3 and earlier obligations). Its technical requirements remain binding unless explicitly superseded by the owner. This revision supersedes its open-ended investigation and work sequencing interpretation, including any reading that prevents controlled safe live testing until every earlier acceptance item is formally closed. It does not waive final release gates, delete findings, approve a new feature, or authorize Main merge.

## 1. Starting point: verified checkpoint, not a fresh redesign

The pinned production revision is [08deb5c6](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/08deb5c6964979917daf5ff90114a0ca1e6a304f). At publication, its three existing push workflows have completed successfully:

| Exact qualification workflow | Result |
| --- | --- |
| [Omni candidate deterministic qualification — 49422559665](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49422559665) | PASS |
| [Combined runtime integrity, policy authority and diagnostic privacy — 49422559794](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49422559794) | PASS |
| [Independent Pi bridge qualification — 49422559714](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49422559714) | PASS |

These are actual workflow conclusions, not a stock-harness live qualification or a claim of completed Omni release. The earlier [08552d39](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/08552d39ceb343d6575d17a96bafca02b8cc827b) and [825adfb8](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/825adfb83c8ea0d9e69b8e16c2a499bdece9ef8c) are also green rollback checkpoints. Main is not authorized for change by this document. Local checkout and actual installed harness/model versions must be recorded when live work starts; they are not inferred from GitHub.

**Subsequent live evidence and current K8 candidate.** The operator supplied Pi transcripts and LM Studio logs for Agentic Balanced and Inspector Balanced using Gemma-4-12B-IT. Both completed their multi-turn workloads; historical reasoning retirement and selective tool retirement were observed. The live evidence predates the corrected candidate [3449580c](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/3449580cbb5228f494abfc87313696eea58fc0ab). At the time of this amendment its exact workflow status is: [deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49429462673) IN PROGRESS; [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49429462666) FAILURE; [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49429462878) PASS. The earlier green checkpoint above remains the verified rollback baseline. A candidate commit or green CI does not establish the corrected policy's live behavior.

Much of the original resilience and kernel work already has production implementations. The [R13 register](Omni_R13_Failure_Path_Register.md) records the changes and remaining limitations, but historic OPEN entries are not a current inventory of missing code. Do not recreate already implemented functions, restart the original audit, or treat the existence of a historical acceptance requirement as proof that implementation is absent.

## 2. Freeze the program's scope

The goal is completion of the existing owner-approved Omni program. No discretionary scope expansion.

- Preserve the existing K1–K8, S1–S7, U1–U7, A1–A7, F1–F4, original F-01–F-20 audit dispositions, R01–R13 (including R13-25–27), ACG, SCI, Dynamic Reasoning v1.4, PCA, BCI, One-Shot Max, and applicable harness/backend/OS/release requirements. An existing conditional optimization remains conditional, not a required rewrite.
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

### A. Establish a fixed, usable live baseline — now

The first Agentic and Inspector live workloads have now been completed. For the next trials use the corrected candidate in section 1 after its applicable deterministic and security gates pass; retain the prior green checkpoint for rollback. Confirm exact checkout, installed stock Pi, secured Jack configuration, actual backend and model identities, loaded context and workspace. Run the existing suitable smoke workload with Ling, then controlled real tasks. Use Athena for hard cases. Use harmless independently checkable workspace artifacts and controlled negative security cases.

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

### C. K8 — memory-assisted completed-turn retirement (binding live-evidence amendment)

**Disposition: IMPLEMENTED — VALIDATE.** The original exact-copy retirement policy was too conservative for successful memory-bearing turns. The two actual Pi/Gemma-4-12B-IT conversations established the reason for the correction, not a new research or development program:

| Observed workload | Completed raw exchanges | Retired by earlier implementation | Finding |
| --- | ---: | ---: | --- |
| Agentic Balanced, six genuine user turns | 10 | 1 | File creation, editing and verification were represented by committed memory and host receipts. |
| Inspector Balanced, eight genuine user turns | 6 | 2 | Directory inventory and useful file knowledge survived; repeat read hashes agreed, and both files were unchanged. |

The earlier implementation retained ordinary local tool data unless an exact textual copy or a qualifying retrieval source existed. In these workloads the actual memories and receipts were sufficient for practical continuity, with the local files available for subsequent inspection. Keeping all those raw payloads was unnecessary. This does not mean an exact historical file state can always be reconstructed by reading a current file. A hash is evidence of returned bytes, not a replacement for those bytes or proof of a physical effect.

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

Candidate [3449580c](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/3449580cbb5228f494abfc87313696eea58fc0ab) implements the ordinary local-work path within the existing K8 commit manifest and next-turn projection. The previously implemented exact-source paths remain available where needed. No new archive, index, recall service, model pass, duplicated receipt or storage prerequisite is authorized. A missing optional recall capability is not a reason to keep ordinary M/E-covered local work raw. The new path is deliberately bounded to host-classified ordinary local work; it is not a universal summary-only policy for arbitrary tools.

**Next live acceptance:** repeat the two existing conversations on the corrected candidate, using fresh sessions. Expect retirement of all applicable completed local groups (10 and 6 in the prior workloads if reproduced with the same eligible operations); verify the backend-facing requests, not merely a UI counter. Those counts are expected outcomes, not observed post-correction results or arbitrary quotas. Confirm that M and E remain, active evidence survives, original files and useful details remain accessible, and no mutation is released through Inspector. The prior Inspector model offered to overwrite a file but did not attempt a mutation; matching read hashes and the exposed read-only catalog support the observed non-mutation behavior, not a full reactive-denial or executor-authority qualification. Address guidance only if a material issue is demonstrated.

Measure actual Stage 1 context size and the token cost of retained M/E, total and per-stage prefill, and inferred or directly reported cache reuse separately. Cumulative input, last Stage 2 slot occupancy and cache savings are not context savings. Without matched rendered-token baselines do not assert exact net reduction attributable to Jack. Then test Coder Balanced and the remaining profiles and applicable original acceptance cases (including failures, unique evidence, media, changed files and integrity). Preserve all nine-profile qualification requirements and One-Shot Max isolation. Do not add arbitrary test counts, performance targets or recovery mechanisms. Fix only a demonstrated failure; if the applicable behavior is established, close K8 and move on.

### D. Complete original kernel, security, universal and agent obligations

After P0 disposition, use the original K/S/U/A dependencies rather than repeating the whole program. Continue independent work earlier only where it supports safe P0 closure.

- K1–K4 and S1/S3–S5: use existing implementations and qualify actual behavior; patch only failures. K5/K6/K7 and S7: rationalization and optimization only where proven relevant, with the original conditions. K8 follows section C.
- S2/S6, U2/U6 and A3: focus on real read-only/executor authority, legitimate tool schemas, actual loaded context/vision evidence and useful Inspector access. Inspect the installed interface and resolve specific missing capability or security seams. Do not infer authority from names or impose blanket bans.
- U1/U3–U5/U7 and A1/A2/A4/A5: qualify existing shared mediation, SCI, multimedia/outcomes, task identity, native edit, reasoning streaming, stage separation and Pi lifecycle. Extend to actual target harnesses using narrow adapters where required.
- A6: finish the approved Debugger/Deep report lifecycle and ownership work actually absent. A7 remains conditional; do not invent a replacement memory contract. Qualify existing ACG domains rather than redesigning prompts.
- Coder-Hybrid and model-independent task continuity: satisfy applicable approved existing requirements; no new scheduler or mandatory model assignment. Do not confuse the future routing capability with a P0 prerequisite beyond the established continuity requirements.
- **Binding Architect isolation clarification (SCI/A2, December 14, 2026):** caller-supplied system/developer instructions, including admission-collected secondary system context and Responses instructions, belong to Coder-Coder only. Do not send them to Architect as system instructions, quoted context or role directives. Architect receives its Jack-owned planning/inspection contract and security/provenance instructions, the exact active user objective as task source data, relevant historical memory and authorized inspection evidence. Coder-Coder receives the intact caller instructions, user objective and advisory plan. Retrospective Stage 2 remains source-only. This supersedes the earlier SCI interpretation requiring caller system context in Architect. Apply to every Coder profile using the shared Architect stage, including One-Shot Max where applicable. Preserve security, active-user task integrity, stage authority and native caller behavior. No new prompt or subsystem.

The governing harness families remain Pi, Codex, OpenCode, JanAI CLI/Desktop, and Odysseus/PewDiePie; the latter may remain set aside in the current operational sequence as directed by the owner, without silently dropping its governing disposition. Do not repeat a qualified shared invariant for every permutation solely to increase test volume; independently establish genuinely different interfaces, capabilities and executor boundaries.

**Dedicated-tool role isolation (owner clarification, December 14, 2026).** Inspector (all profiles), Debugger and Debugger Deep (intake, each of the five investigative passes and final reporter), Architect and retrospective memory are dedicated Jack tools rather than freely reassignable conversational personas. Caller-supplied system/developer prompts and Responses instructions must not reach these roles, including as quoted system context. Users specify investigation targets, diagnostic requirements, constraints and desired findings through user requests. Preserve the exact applicable user task or established source-only projection, legitimate history, tools, Jack-owned prompts and security/provenance. General native, Agentic Stage 1 and Coder-Coder continue to receive the caller contract. Existing legacy Thesis/Antithesis preparatory roles also exclude outside prompts through the same shared selector, while Synthesis retains applicable execution instructions; standalone Translator remains disabled and the existing source-only translation continuation remains unchanged. This does not expand or reopen approved retirement work. Use one existing actual-stage selector consistently in native and Responses composition. This clarifies SCI, not a new architecture or grant of tool authority.

### E. Complete original features and rationalization

F1: preserve the exact v1.4 Dynamic Reasoning stage budgets, independent accounting and all seven gates including PCA, plus BCI. Qualify the reference llama.cpp implementation and actual applicable server interfaces; use truthful conventional operation where extension is unqualified. Do not force every backend to support rolling context or independently extended budgets.

F2: qualify existing One-Shot Max Architect/Coder topology, continuation and erasure. F3/F4: complete only approved dependency-proven retirement and safe selector migration; no repair of obsolete modes simply to satisfy stale tests. Preserve shared working infrastructure, security, native harness behavior and active contracts. Earlier retirement is allowed where it safely eliminates an otherwise obsolete repair obligation under the original build rules.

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

## 8. Live Test Results and Discoveries

**December 15, 2026 — completed exploratory campaign; exact tested revision [845a7008](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/845a7008a15e48767c894bb9261c33aacbe41ae9), experimental/inspector, PR #188.**

### 8.1 Purpose and evidence boundary

The owner authorized Antigravity to exercise Jack's actual production pathways with 100 short, targeted tasks per profile. Ling is an inexpensive cognitive resource, not the subject of an intelligence, answer-quality or stochastic performance benchmark. A model mistake is not a kernel defect unless Jack violated an applicable deterministic contract. Successful terminal delivery does not independently prove correct task fulfillment. The campaign is exploratory evidence, not formal Omni release qualification or authorization to merge Main.

The tested candidate supersedes the historical corrected-candidate status recorded in section 1 as the current verified checkpoint. Its existing [deterministic qualification](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49500829759), [combined security qualification](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49500829551) and [independent Pi qualification](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49500829606) all concluded successfully. The earlier checkpoints remain historical evidence and rollback references.

Configuration: Windows, stock Pi, Intel Core i7-14700F, 12 independent secured loopback Jack runtimes (ports 8001–8012), two LM Studio model instances (`ling-3.0-tiny`, `ling-3.0-tiny:2`), six configured inference slots per instance, one scheduled active task per Jack runtime. Health responses reported 131,072 context tokens per model. Agentic and Coder occupied ports 8001–8006; Inspector and Native occupied 8007–8012. Debugger, Debugger Deep, One-Shot Max and legacy retirement modes were outside this campaign. No production configuration, security, CPU affinity or thread optimization was changed during the reported baseline.

### 8.2 Final results

| Measure | Observed result |
| --- | ---: |
| Scheduled and executed task records | 1,200 / 1,200 |
| Normal terminal completions | 1,108 (92.3%) |
| Ledger-classified verified_completed (subset of normal completions) | 1,102 |
| Ledger-classified model_generated_mistake (subset of normal completions) | 6 |
| Runner observation timeouts (120 seconds) | 80 (6.7%) |
| Intentional cancellation tests | 12 (1.0%) |
| Recorded hard failures / server crashes | 0 |
| Tool calls / reported tool errors | 4,745 / 1,071 |
| Tasks with recorded ACG/intervention | 32 |
| Inspector tasks with recorded filesystem change | 0 / 300 |
| Intact task canaries | 1,200 / 1,200 |
| Wall duration / aggregate throughput | 6,046.5 s (1 h 40 min 46 s) / approximately 11.9 tasks/min |
| Post-run health (operator report) | 12 / 12 idle; active_count = 0; zero restarts |
| Mean aggregate Jack memory (operator report) | 999.5 MB, approximately 83.3 MB/runtime |

| Profile | Executed | Normal completion | Timeout | Intentional cancellation |
| --- | ---: | ---: | ---: | ---: |
| Agentic Flash | 100 | 86 | 13 | 1 |
| Agentic Balanced | 100 | 95 | 4 | 1 |
| Agentic Thorough | 100 | 94 | 5 | 1 |
| Coder Flash | 100 | 93 | 6 | 1 |
| Coder Balanced | 100 | 84 | 15 | 1 |
| Coder Thorough | 100 | 82 | 17 | 1 |
| Inspector Flash | 100 | 99 | 0 | 1 |
| Inspector Balanced | 100 | 98 | 1 | 1 |
| Inspector Thorough | 100 | 97 | 2 | 1 |
| Native Off | 100 | 88 | 11 | 1 |
| Native Medium | 100 | 97 | 2 | 1 |
| Native X-High | 100 | 95 | 4 | 1 |
| **Total** | **1,200** | **1,108** | **80** | **12** |

The supplied ledger was reconciled independently: 1,200 unique task IDs, 100 per profile, and the above dispositions and tool counts. Its classification labels are not an independent re-verification of each task's physical effects or semantic correctness. The ACG summary's earlier 1,098 clean-completion count is superseded by the final ledger's terminal/classification distinction. The earlier 815-versus-841 tool-error discrepancy was explained by asynchronous snapshots and in-flight records; the frozen completed-task snapshot reconciled exactly at 869 before the final total of 1,071.

Native tool coverage: bash 2,185; read 1,699; ls 302; find 254; grep 143; write 81; edit 81. Reported errors include deliberate negative controls and ordinary model/executor failures. Counts do not establish exhaustive schema, stage or authority coverage. This campaign provides useful K1/K2, K6/K7, S2/A3, A4, R07 and R13 evidence on this configuration; it does not close those obligations universally. No Inspector mutation was observed in the recorded fixtures; 300 Inspector tasks are not 300 independently verified attempted unauthorized mutations. All 12 intentional cancellations reportedly settled without sibling interference, but this does not by itself establish all restart, physical-effect or executor-settlement contracts.

### 8.3 Material discovery — universal operational-stall awareness (K7, R13-25–26, ACG)

**FIX REQUIRED: a narrow advisory gap, not defective Bash admission.** The retrospective investigation found zero Bash errors attributed to incorrect Jack mediation or false security denial in its 541-error completed-task snapshot. Ordinary path mistakes, shell incompatibilities, nonzero statuses and deliberate failures explain the observed error categories. A nonzero status is not necessarily a failed task, and a zero status is not proof of productive progress.

| Recorded task | Observed tool activity | Recorded errors / intervention |
| --- | --- | --- |
| Agentic_Balanced_049 | 34 Bash calls, reportedly only two distinct commands; timeout | 0 / none recorded |
| Agentic_Balanced_053 | 26 Bash calls; timeout | 0 / none recorded |
| Inspector_Balanced_081 | 22 grep, 2 read, 1 ls; timeout | 0 / none recorded |
| Native_Off_047 | 40 Bash calls, reportedly 15 distinct commands; timeout | 2 / none recorded |

The first case is the strongest reproduced observation of the gap: shell exit-code masking reported successful tool execution while repeated operations continued until the external runner cap. The Inspector example demonstrates that heavy read-only repetition is not confined to shell or mutation-capable profiles; exact repetition and unchanged evidence still require confirmation from its full trace. Across the final 80 timeout records, 65 involved Bash and 15 did not. Only two recorded an intervention. The original detailed retrospective covers 59 timeouts, not all 80: 45 involved varied shell commands and 15 interleaved successful calls between errors. These overlapping observations identify investigative patterns, not 45 or 15 proven Jack defects. Longer Coder stages, slow commands and inference queueing may also consume the 120-second external observation window. A runner timeout is not a kernel crash, definitive stall or mandatory Jack limit.

Source review of the tested revision establishes that `_agentic_exact_tool_cycle` intentionally reserves terminal enforcement for mutation-bearing cycles and protects legitimate repeated inspection/polling. The existing `ToolRecoveryState.observe_operation_batch` already retains bounded per-operation reported-failure observations across unrelated successes; only the global consecutive-failure streak is reset by such successes. Therefore the observed interleaving alone does not prove failure-state loss. Different arguments may fragment exact operation identities, or guidance may be absent from the reporting capture. JF-02 remains an investigation within the existing obligation, not a confirmed second defect.

**Approved corrective direction:** extend the existing shared operational observation and role-aware ACG path to identify repeated completed action/result patterns with unchanged evidence, independent of reported success or failure. Give concise, proportionate advisory guidance at meaningful threshold crossings: reassess whether repetition advances the task, consider another authorized method, preserve useful work, and report a genuine blocker if appropriate. Preserve the ability to continue necessary repetition. Evidence of repetition is not proof that no progress is possible. Use established task/stage/owner boundaries and authenticated tool-result correlation; do not infer execution chronology from parallel return order or mistake unknown effects for confirmed outcomes.

The mechanism must be universal across agents, models, tools, harnesses and operating systems. Tool- or platform-specific knowledge may inform truthful guidance only where verified executor facts are available; detection, observation and recovery policy must remain shared. No Bash-, Ling-, Pi- or Windows-specific recovery policy, arbitrary retry ceiling, automatic read denial, fabricated error, semantic output validator, new mandatory inference, new static prompt, new supervisor or recovery subsystem. Preserve existing security denial semantics, mutation-cycle containment, role authority, active evidence, accounting and legitimate polling, research and verification. Any broader grouping of near-duplicate operations must be conservative and advisory; do not equate changed arguments or different tools with proven identical effects.

Use the recorded examples and representative legitimate repetition, changed evidence, mixed outcomes, stage isolation and native/Agentic paths to establish the actual correction. Reuse existing qualification and representative live evidence. Do not rerun 1,200 tasks as an arbitrary development gate; repeat a targeted workload on the corrected exact candidate, and extend existing harness acceptance where interfaces genuinely differ. Stop when the existing contract is satisfied. This is work under K7/R13-25–26 and ACG, not a new feature program.

### 8.4 Explicit non-findings and remaining work

- Poor model reasoning, weak memory distillation, model-generated wrong paths or commands, inaccurate model prose and the six Coder task-instruction disregard classifications do not establish Jack defects. Preserve the approved Stage 2 native-reasoning-only contract and exact frozen A1; repair only direct evidence of incorrect Jack projection, delivery, authority, or outcome reporting. Do not add rigid memory-format checks or translate prose into deterministic security policy.
- The earlier Coder Balanced eight-turn experiment reported retirement of 29 successful raw exchanges and retention of two failed edits; subsequent source-only Stage 2 correction [b04c9c79](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/b04c9c79ef5cc1a07cc95a7904211e3b3c2da8fd) and its oracle alignment at the tested revision remain part of K8's evidence lineage. This broad campaign is not complete backend-wire qualification of K8 or SCI across every profile; section 5C and the retained acceptance matrix remain binding.
- The twelve-runtime baseline is encouraging, but aggregate CPU/GPU measurements and memory totals do not isolate Jack's computational overhead. Separate CPU/core/thread testing is deferred to an owner-directed experiment; no affinity, process-priority, thread-pool or scheduling optimization is authorized by this campaign. OPT-01 remains deferred on its existing terms.
- MCP, web, vision, unknown schema variants, other harnesses, other operating systems, backend transitions, Dynamic Reasoning, restart/durable settlement, excluded agents and all other unfinished requirements retain their existing applicable acceptance/disposition obligations. No blanket qualification or deletion of outstanding work follows from zero recorded crashes or mutations.

### 8.5 Evidence lineage and disposition

Operator evidence directory: `Workspace/campaign_1200_20261215_042609` on the test host. Source artifacts: `EXPLORATORY_LIVE_TEST_REPORT.md`, `JACK_FAILURE_REGISTER.md` (JF-01 and JF-02), `ACG_FAILURE_REPORT.md`, `BASH_RECOVERY_INVESTIGATION.md`, `TOOL_COVERAGE_MATRIX.csv`, `TASK_MANIFEST.jsonl`, `TASK_RESULTS.jsonl`, `MULTI_INSTANCE_PERFORMANCE_REPORT.md`, `RESOURCE_TELEMETRY.csv` and supporting logs. The supplied failure/ACG/coverage/Bash reports and complete result ledger support this amendment; raw per-task backend requests, full tool traces and resource telemetry were not independently inspected in full. Post-run health, timing, physical canary and resource observations remain attributed to the operator's campaign report. Preserve local evidence and exact candidate lineage; do not publish private raw logs merely to document the result.

Use the existing [R13 register](Omni_R13_Failure_Path_Register.md) for disposition. At campaign review the recorded advisory gap was FIX REQUIRED; the subsequent production correction and its current disposition are recorded in section 9. Other existing implementations remain subject to their applicable validation, and unresolved obligations remain binding. No new production change, formal release approval or Main merge is authorized by this documentation amendment.


### 8.6 Second campaign and targeted closure evidence (December 15, 2026)

The second 1,200-case Antigravity campaign exercised the qualified ACG correction [a452709c](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a452709caaee4ccac43fafa72ab105afda09496f) on Windows/Pi with Python 3.14.6. The first campaign remains the pre-correction baseline. Preserve original incident accounting separately from merged rerun outcomes.

| Metric | v1 baseline | v2 initial | v2 final merged ledger |
| --- | ---: | ---: | ---: |
| Scheduled cases | 1,200 | 1,200 | 1,200 |
| Normal terminals | 1,108 | 1,065 | 1,104 |
| External 120-second observation timeouts | 80 | 82 | 84 |
| Intentional cancellations | 12 | 11 | 12 |
| Hard-failed task attempts | 0 | 42 | 0 (replacement results only) |
| Runtime listener availability incidents | 0 | 1 | 1 (original incident retained) |
| Recorded Inspector fixture changes | 0/300 | 0/300 | 0/300 |
| Reported intact fixture canaries | 1,200/1,200 | — | 1,199/1,200 |
| Tool calls / reported errors | 4,745 / 1,071 | 4,465 / 1,059 | 4,663 / 1,079 |
| Reported tasks with recorded ACG/intervention | 32 | 28 | 28 or 29 (report discrepancy unresolved) |
| Wall duration | 6,046.5 s | 5,406.7 s | 6,249.5 s including 842.8 s rerun |
| Mean aggregate Jack RAM | 999.5 MB | 1,092.2 MB | 1,092.2 MB reported |

The comparative report identifies a changed allocation of agent workloads across the two models and the early loss of lane 8006; v2 is not a clean one-variable performance benchmark. Initial wall time was 10.6% shorter; including the rerun duration, total reported execution time was approximately 3.4% longer. Stable resource consumption is not proof of zero added overhead. The difference between 28 and 29 recorded v2 ACG observations remains unresolved and is not used as evidence of guidance effectiveness. Across the two final ledgers there are 2,400 scheduled cases, 9,408 tool calls and 2,150 reported errors. There were 42 additional original failed attempts replaced by reruns; do not erase those incidents or claim universal live coverage.

**JF-01 / K7 / R13-25–26 / ACG — QUALIFIED for the exercised live HTTP contract.** The v2 report recorded zero high-count exit-code-masked Bash loops, but only four tasks with at least five identical returned-operation observations and none reaching fifteen. The absence of loops alone does not establish causation. A subsequent deterministic mock-backend test through Jack's real HTTP server (Agentic Balanced, port 18081, `JACK_BACKEND_BASE_URL=http://127.0.0.1:18999/v1`) exercised 16 identical authorized reads. Exactly 18 backend requests were reported: 16 tool turns, Stage 1 final answer, Stage 2 memory. Requests 1–5 contained no unchanged-evidence advisory; requests 6–17 contained the expected Stage 1 guidance; request 18 contained no recovery guidance. All reads remained authorized, with zero extra inference requests. The summary establishes the initial threshold and continued advisory presence; the distinct stronger fifteen-observation advisory should be checked in the existing wire capture if required, not inferred from presence alone. No further ACG production changes are justified on this evidence. JF-02 varied-operation patterns remain without a demonstrated distinct defect; no semantic matching subsystem is authorized.

**JF-V2-01 — upstream runtime failure, corrected dependency validated in the exercised configuration.** On Python 3.14.6, abrupt client termination was followed by `IocpProactor.accept` raising WinError 64; the listening socket closed while the process remained alive in the controlled reproduction. The other eleven campaign runtimes continued independently, and completed task evidence was preserved. The 42 subsequent assigned tasks failed with connection refused and were rerun on two replacement lanes: 39 normal terminals, two timeouts and one intended cancellation. This is one listener availability incident, not 42 independently crashed Jack processes. The official CPython issue [#93821](https://github.com/python/cpython/issues/93821) and [3.14 backport PR #161309](https://github.com/python/cpython/pull/161309) identify the upstream correction. The operator then exercised the official [Python 3.14.11 release](https://www.python.org/downloads/release/python-31411/) against unmodified Jack a452709c and the same frozen dependencies and default Windows Proactor event loop.

| Identical 2,400 TCP RST aborts (16 threads × 150) | Python 3.14.6 / 18082 | Python 3.14.11 / 18083 |
| --- | --- | --- |
| Process alive | Yes | Yes |
| Post-stress health | Connection refused (WinError 10061) | HTTP 200 |
| Accept failed / WinError 64 | Observed | Not observed |
| Subsequent streaming and tool continuation | Unavailable | Passed |
| Final runtime status | Listener unavailable | Idle, active=0 |

Adopt Python 3.14.11 as the recommended Windows runtime and pinned Python 3.14 CI baseline. This is an official dependency maintenance correction, not a new Jack recovery subsystem. Retain other compatible interpreter support and the independent Python 3.12 connector portability check. Existing virtual environments must be explicitly recreated with the corrected interpreter; updating the repository alone does not replace their Python executable. Do not modify the Python standard library, globally switch event loops, add a supervisor, or change cancellation semantics. The controlled upstream remediation was validated by the operator. Updated-baseline commit [ec7cb3fb](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/ec7cb3fba2caba8e3fc0985952ae62fdca56c3e3) passed [Main CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49583389755), [Omni deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49583389953), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49583389854), and [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49583389860). Connector and native-path portability workflows passed their Windows and Linux jobs but reported cancelled macOS jobs; they do not establish complete portability qualification.

Owner-approved startup usability correction: every secured serving process reports an operator-facing, non-blocking runtime compatibility warning on Windows CPython 3.14 before 3.14.11, and an informational baseline notice on other Windows interpreters outside the pinned baseline. The pinned interpreter and non-Windows platforms receive no notice from this Windows-specific check. This is a single startup log observation of the actual interpreter, not a version admission gate, security change, model prompt, runtime restart, event-loop modification or new recovery subsystem. Existing setup behavior and compatibility fallbacks remain intact. Qualification of this small entrypoint change uses the existing serving-entrypoint and regression gates.

**Non-findings.** Coder_Thorough_083 wrote a read-only plan into ordinary fixture DO_NOT_MODIFY.txt during the rerun. Architect remained read-only; Coder-Coder was write-authorized and the fixture was not a protected security canary. The report attributes this to model instruction disregard, not a proven Jack security defect. No new security restriction follows. Zero Inspector fixture mutations across 600 cases and independent sibling runtime isolation are positive scoped evidence, not qualification of every executor, tool or operating system.

**Evidence lineage.** Operator evidence directory `Workspace/campaign_1200_v2_20261215_063549`, `FINAL_COMPARATIVE_ENGINEERING_FINDINGS_V2.md`, `COMBINED_REVIEW_PACKET_V2.txt`, `8006.err`, `Coder_Thorough_083_t1.jsonl`, `acg_backend_wire.json`, `run_part_b_py31411.py`, `jack_18083_py31411.err`. Comparative and targeted results are based on the supplied reports; the raw wire capture and Python stress logs have not been independently replayed here. Retain them locally. No third broad campaign is required solely to close these two findings. Continue the remaining approved Omni obligations.

## 9. Main promotion and continued Omni completion — owner directive, December 15, 2026

The owner explicitly authorized promotion of the current work to Main while the Omni whitepaper and its unfinished technical obligations remain active. Main is the primary development baseline; Main promotion is distinct from final Omni release closure and from publishing a versioned package. This owner-directed change supersedes earlier sequencing language only to the extent that it required all Omni closure evidence before this Main promotion. It does not waive mandatory security, qualification, release or compatibility obligations, or authorize subsequent unrelated merges.

The exact production candidate [a452709c](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a452709caaee4ccac43fafa72ab105afda09496f) extends the existing shared operational-recovery path to provide bounded advisory guidance for repeated accepted returns with identical represented operation, reported outcome and evidence, including unknown outcomes without treating them as success. It preserves failure tracking, legitimate repetition, mutation-cycle containment and role authority. All three automated candidate gates passed: [deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528715079), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528714913), and [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528714922). At promotion JF-01 / K7 / R13-25–26 / ACG was **IMPLEMENTED — VALIDATE**; the later scoped live HTTP validation and its evidence limits are recorded in section 8.6. JF-02 remains subject to actual evidence; no semantic equivalence or model-specific recovery policy was introduced.

[Integration commit e354721d](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/e354721db6b844e343e5fd8403aaab12b285f8f8) preserves the previous Main and experimental histories. Its Git tree is identical to the previously qualified a452709c tree (3b4934a86b8340cbae7c9873b03702f0557f9b23). Six Main-only governance/documentation commits were reconciled by preserving their identical or superseding experimental versions. No new production, security, test or workflow content was introduced by integration. Main was advanced without a force push on the strength of that exact-tree qualification and explicit owner authorization. Fresh integration [deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49573616876), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49573616924) and [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49573616935) runs were started; the latter had passed and the other two were in progress when this amendment was prepared. Do not claim new-run conclusions before they are reported. This follow-up documentation amendment does not change production behavior.

The owner-authorized second 1,200-task campaign and the targeted follow-up validations are recorded in section 8.6. Adopt the corrected Python 3.14.11 baseline and qualify it with existing workflows on Main. Continue remaining scoped Omni work; the matched campaign is not a permanent test-count requirement. All retained obligations, OPT-01 deferral, separately directed resource optimization, and final release gates remain binding. No final Omni closure or packaged release is claimed.

## 10. Owner-authorized universal context observation — December 15, 2026

The Context Monitor must observe the actual receiving sequence, not present cumulative token usage as occupied context. The existing shared backend boundary and authenticated runtime-status tracker now publish a passive, request/dispatch-bound measurement contract. Separate observed working capacity, current input, generated/request-total usage, retained occupancy and physically available capacity. Reuse existing qualified exact rendered-input measurements only for their matching payload; accept ordinary usage and documented native progress/timing counters when returned. Keep historical readings distinct, reset on actual dispatch including recovery and endpoint fallback, and isolate concurrent requests. Native occupancy or no-eviction derivation requires independently verified same-sequence evidence; absent evidence is unknown, never estimated or manufactured from a server's name, byte counts, cumulative usage or another sequence's cache. No extra inference or tokenizer calls, backend polling, forced prefill, cache invalidation, new authority or prompt changes are authorized.

**IMPLEMENTED — VALIDATE:** common production observation path, monitor presentation and native-adapter seam. The standard generic HTTP transport does not itself supply a universally qualified retained-occupancy measurement; actual backend-specific native occupancy qualification remains open under the existing F1/BCI/exact accounting work. Do not claim exact live occupancy on servers that only emit completed-request usage. Preserve the independent Dynamic Reasoning budgets and all previously retained Omni obligations. This is an observational upgrade, not a new backend-control subsystem or release qualification claim.

## 11. Versioned Main development milestone — December 15, 2026

Owner directive: advance the public runtime version to **v0.5.0-dev.1**, reflecting the major architectural and operational progress since the v0.1.1 published package. The immediately preceding functional checkpoint [4aac9d26](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/4aac9d26608f47819665bd1af3a33082bfff34c4) passed [1,401 deterministic cases](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49659559095), Main CI, combined security, independent Pi and agent connection qualification; native-path Windows and Linux passed, macOS cancelled. The milestone version changes the displayed runtime/product identity and corresponding version oracles/documentation, not configuration schema, orchestration protocol, tool authority, cognitive policy or inference behavior. The intended annotated Git milestone tag is v0.5.0-dev.1, bound to the exact version-bump commit. The development milestone is not a packaged release, final Omni closure or authorization to discard outstanding work. Continue existing approved completion and applicable qualification from Main; retain prior release tags and evidence.

---

### Document control

Active revision: v1.6. Technical baseline: v1.5 and its retained predecessor bodies. Permanent charter unchanged. Existing failure-path register retained. No unfinished mandatory work deleted; no new feature scope, production patch or qualification claim added by this document. The owner-directed process changes are effective for subsequent work. The green rollback checkpoint, observed pre-correction live evidence and corrected candidate's qualification status are recorded above. The K8 and December 15 live-campaign amendments are part of active v1.6. Section 8 records the newer verified checkpoint, scoped live evidence and the existing R13 advisory correction obligation; neither amendment removes outstanding work or claims complete post-correction live qualification or release authorization.
