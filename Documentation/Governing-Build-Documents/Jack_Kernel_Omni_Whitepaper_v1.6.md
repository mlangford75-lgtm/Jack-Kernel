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

**Disposition: IMPLEMENTED — VALIDATE.** Private operator conversations motivated replacing unnecessarily conservative exact-copy retirement for successful ordinary local work with the authenticated M/E path. Their transcripts and exact backend payloads are not included in this repository, so no numerical retirement or performance result is claimed here. The source-level policy correction is the governing requirement. An exact historical file state cannot necessarily be reconstructed by reading a current file; a hash establishes returned-byte identity, not physical effects.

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

**Next live acceptance:** verify fresh multi-turn Agentic and Inspector conversations on the corrected candidate (reuse existing captures where sufficient). Confirm all applicable completed ordinary local groups retire before the next genuine turn, M/E survive, active or uncertain evidence remains, original files and useful details remain accessible, and Inspector does not release forbidden mutation. Verify actual backend-facing requests and independently observed effects, not merely a UI counter. Positive read-only workloads are not themselves negative-control executor qualification. Address guidance only if a material issue is demonstrated.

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

### 8.1 Purpose and evidence boundary

The owner commissioned exploratory Antigravity campaigns on Windows with stock Pi and local models at [845a7008](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/845a7008a15e48767c894bb9261c33aacbe41ae9) and [a452709c](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a452709caaee4ccac43fafa72ab105afda09496f). They informed engineering investigations; they were not universal release qualification or a controlled model-quality/performance benchmark.

**Publication rule:** raw campaign ledgers, manifests, runner/judgment scripts, telemetry, full native tool traces and backend-wire captures are not committed here as a reproducible evidence set. Earlier numerical campaign tables, completion/error/intervention counts, fixture mutation totals, health, timing and resource figures are withdrawn from active public qualification claims. Private reports remain investigative inputs; they are not repository-reproducible results. Restore quantitative claims only with a reviewed, publishable evidence bundle containing exact candidate/configuration, runner and input manifest, original and rerun records, metric definitions and a reproducible reconciliation, with private data and credentials excluded. No new broad campaign is required merely to satisfy a publication count.

### 8.2 Repository-verifiable results and behavioral scope

Versioned checkpoint [a0408d5a](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a0408d5af32524ea3ef1d85089563b69e54f3ee9) (v0.5.0-dev.1): all six workflows passed: [Main CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789222), [Omni deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789245), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789314), [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789179), [agent connections](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789277), and [native path portability](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789237). The Omni deterministic job reported **1,401 passed, zero failures, two warnings, 92.43 s**. Native-path qualification passed including macOS. This is the pinned repository-verifiable automated evidence, not comprehensive live qualification.

| Behavioral claim | Existing executable evidence at the versioned checkpoint | Limits |
| --- | --- | --- |
| Reserved evidence marker filtering and trusted provenance | [test_evidence_provenance_guard.py](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_evidence_provenance_guard.py): installed output wrapper replaces forged markers in answer/reasoning; guarded SSE stream rejects markers split across chunks/whitespace; receipt origin attached after resume ingestion | Mocked wrapped kernel and stream fixtures; does not establish every live transport or physical effect. |
| Inspector read-only authority | [test_inspector_authority.py](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_inspector_authority.py): mixed-catalog/release partition, executor admission denial, actual shared stage runners with mock backends on both stream and nonstream paths, registered capability schema/operation restrictions, managed inspection fixtures | Tests establish represented release and scoped admission behavior, not a universal OS sandbox, installed-harness physical no-mutation count, or all executor-side settlement. |
| ACG unchanged-evidence advisory | [test_universal_tool_outcomes.py](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_universal_tool_outcomes.py): shared pending-result ingestion and history projection, successful and unknown repeated returns, soft/strong threshold crossings, duplicate suppression, changed-evidence reset, preservation of work and no automatic exhaustion | Tests establish the advisory mechanism; a campaign boolean/intervention count is not a count of backend-delivered messages or proof of effectiveness. |
| Stage-local caller authority and retrospective source | [test_agentic_stage_scoped_system_authority.py](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_agentic_stage_scoped_system_authority.py) exercises real shared backend request construction and mock HTTP transport; [test_agentic_coder_planner_executor.py](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_agentic_coder_planner_executor.py) exercises Coder contracts | Exact candidate regression evidence, not installed-model or all-harness live qualification. |

These tests execute the relevant code boundaries rather than merely finding identifiers. The aggregate CI result is linked to its exact source. No claim is made that these unit/integration fixtures independently replay the private campaigns. The earlier functional and experimental CI links remain dated evidence.

### 8.3 Material discovery — universal operational-stall awareness (K7, R13-25–26, ACG)

The private campaign reports identified repeated non-mutating operations returning unchanged evidence, including shell exit-code masking, as an investigative lead (JF-01). Source inspection of the pre-correction revision established the narrow gap: `_agentic_exact_tool_cycle` intentionally reserves terminal enforcement for mutation-bearing cycles, while the existing `ToolRecoveryState.observe_operation_batch` retained failed-operation observations. Repeated successful/unknown unchanged returns could therefore evade ordinary failed-outcome advisories. Preserve legitimate polling and inspection. Unrelated successes reset the global failure streak, not the per-operation observations; varied-operation patterns (JF-02) are not a separately established defect.

**Approved correction, implemented at [a452709c](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a452709caaee4ccac43fafa72ab105afda09496f):** extend existing shared operational observation and role-aware ACG to identify repeated accepted exact operations with unchanged evidence, independent of reported success or failure. Give concise advice at meaningful thresholds, preserve authorized repetition and useful work, and do not treat unknown effects as success. No tool-, model-, harness- or OS-specific recovery policy, arbitrary retry ceiling, read denial, semantic validator, new mandatory inference, supervisor, prompt rewrite or recovery subsystem. Preserve existing security, stage authority, accounting, mutation-cycle containment and independently valid siblings. Do not reopen this correction without new material evidence.

**Disposition:** implementation and deterministic shared-path behavior established by section 8.2; operator-reported targeted wire validation is retained locally (section 8.6). No independently reproducible campaign effectiveness or intervention total is claimed.

### 8.4 Explicit non-findings and remaining work

- Model-generated incorrect paths, prose, weak distillation or disregard of an ordinary natural-language read-only request in a write-authorized Coder stage do not alone establish a Jack defect. Verify an actual kernel contract violation before imposing restrictions. Preserve frozen A1 and Stage 2's current-turn native-reasoning-only contract.
- K8 and SCI retain their full acceptance obligations (section 5C/D), including actual backend-facing projection and role isolation. Reuse existing sufficient private captures rather than inventing numerical savings.
- Separate CPU/core/thread optimization and OPT-01 remain deferred on their original terms. No aggregate performance claim or causal attribution is made from the unavailable raw telemetry.
- MCP, web, vision, unknown schema variants, other harnesses/OS, model transitions, Dynamic Reasoning, durable restart/settlement, excluded agents and all original unfinished requirements remain binding. A passing CI job or private campaign report cannot establish universal executor authority.

### 8.5 Evidence lineage and disposition

Operator-local evidence directories (relative to the test host's workspace):

| Campaign | Location | Evidence to retain locally |
| --- | --- | --- |
| Original | `Workspace/campaign_1200_20261215_042609` | `TASK_MANIFEST.jsonl`, `TASK_RESULTS.jsonl`, `EXPLORATORY_LIVE_TEST_REPORT.md`, `JACK_FAILURE_REGISTER.md`, `ACG_FAILURE_REPORT.md`, `BASH_RECOVERY_INVESTIGATION.md`, `TOOL_COVERAGE_MATRIX.csv`, `MULTI_INSTANCE_PERFORMANCE_REPORT.md`, `RESOURCE_TELEMETRY.csv`, runner and raw logs |
| Follow-up | `Workspace/campaign_1200_v2_20261215_063549` | `TASK_RESULTS_MERGED_1200.jsonl`, original and replacement records, `judge_v2_full.py`, `FINAL_COMPARATIVE_ENGINEERING_FINDINGS_V2.md`, `COMBINED_REVIEW_PACKET_V2.txt`, runner and raw logs |

These are reported operator locations, not repository paths or verified current file availability. The original result ledger and comparative report were supplied in conversation; the complete runner and raw captures were not supplied or inspected as a reproducible package. Do not upload private raw logs or reconstruct missing evidence. Preserve original incidents and reruns rather than substituting replacement outcomes. The existing [R13 register](Omni_R13_Failure_Path_Register.md) governs dispositions.

### 8.6 Second campaign and targeted closure evidence (December 15, 2026)

The follow-up private campaign and investigations were reported at the corrected candidate. Changed model allocation and a listener availability incident confound any comparative throughput claim. Original and replacement attempts must remain distinct in the private records. Aggregate ACG reporting was inconsistent and the backend-wire evidence needed to resolve it was not supplied; no campaign intervention count or causal improvement is published.

**JF-01 / K7 / R13-25–26 / ACG — IMPLEMENTED; DETERMINISTIC BEHAVIOR VERIFIED.** The operator reported a targeted Agentic Balanced HTTP mock-backend capture confirming advisory delivery during repeated authorized reads without an extra inference and without injecting it into retrospective memory. The raw `acg_backend_wire.json` and runner have not been included here. Treat this as operator-reported scoped validation, not an independently reproducible live qualification; retrieve and review existing capture if formal live disposition requires it. The existing shared-path regression verifies both threshold crossings. No additional ACG production work is justified without evidence of a distinct defect.

**JF-V2-01 — EXTERNAL DEFECT / UPSTREAM CORRECTION AVAILABLE.** The operator reported the Windows CPython 3.14.6 Proactor accept failure, listener unavailability while a process remained alive in a controlled reproduction, and a successful follow-up on unchanged Jack with Python 3.14.11. The upstream defect and correction are traceable to [CPython #93821](https://github.com/python/cpython/issues/93821), [3.14 backport PR #161309](https://github.com/python/cpython/pull/161309), and the [official Python 3.14.11 release](https://www.python.org/downloads/release/python-31411/). The private stress runner `run_part_b_py31411.py`, logs `8006.err` and `jack_18083_py31411.err` and full capture are not a repository-reproducible stress result. Adopt 3.14.11 as the recommended Windows runtime and pinned CI baseline; preserve compatible fallbacks and recreate existing virtual environments explicitly. Do not modify asyncio, switch event loops globally, introduce a supervisor or change cancellation semantics. Updated-baseline [ec7cb3fb](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/ec7cb3fba2caba8e3fc0985952ae62fdca56c3e3) passed Main CI and the deterministic/security/Pi gates; section 8.2 records the newer exact versioned checkpoint. No local stress figures or post-run health claims are published.

Owner-approved startup compatibility guidance remains operator-facing and non-blocking: warn on Windows CPython 3.14 before 3.14.11, and label other Windows interpreters outside the pinned baseline informationally. Do not alter security, admission, model prompts or event loops. Preserve all outstanding acceptance obligations.

## 9. Main promotion and continued Omni completion — owner directive, December 15, 2026

The owner explicitly authorized promotion of the current work to Main while the Omni whitepaper and its unfinished technical obligations remain active. Main is the primary development baseline; Main promotion is distinct from final Omni release closure and from publishing a versioned package. This owner-directed change supersedes earlier sequencing language only to the extent that it required all Omni closure evidence before this Main promotion. It does not waive mandatory security, qualification, release or compatibility obligations, or authorize subsequent unrelated merges.

The exact production candidate [a452709c](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a452709caaee4ccac43fafa72ab105afda09496f) extends the existing shared operational-recovery path to provide bounded advisory guidance for repeated accepted returns with identical represented operation, reported outcome and evidence, including unknown outcomes without treating them as success. It preserves failure tracking, legitimate repetition, mutation-cycle containment and role authority. All three automated candidate gates passed: [deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528715079), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528714913), and [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528714922). JF-01 / K7 / R13-25–26 / ACG is implemented with repository-verifiable deterministic behavior; operator-reported live HTTP evidence and its publication limits are recorded in section 8.6. JF-02 remains subject to actual evidence; no semantic equivalence or model-specific recovery policy was introduced.

[Integration commit e354721d](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/e354721db6b844e343e5fd8403aaab12b285f8f8) preserves the previous Main and experimental histories. Its Git tree is identical to the previously qualified a452709c tree (3b4934a86b8340cbae7c9873b03702f0557f9b23). Six Main-only governance/documentation commits were reconciled by preserving their identical or superseding experimental versions. No new production, security, test or workflow content was introduced by integration. Main was advanced without a force push on the strength of that exact-tree qualification and explicit owner authorization. Fresh integration [deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49573616876), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49573616924) and [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49573616935) runs were started; the latter had passed and the other two were in progress when this amendment was prepared. Do not claim new-run conclusions before they are reported. This follow-up documentation amendment does not change production behavior.

The owner-authorized follow-up campaign and targeted investigations are identified as private evidence in section 8.6. Adopt the corrected Python 3.14.11 baseline and qualify it with existing workflows on Main. Continue remaining scoped Omni work; the matched campaign is not a permanent test-count requirement. All retained obligations, OPT-01 deferral, separately directed resource optimization, and final release gates remain binding. No final Omni closure or packaged release is claimed.

## 10. Owner-authorized universal context observation — December 15, 2026

The Context Monitor must observe the actual receiving sequence, not present cumulative token usage as occupied context. The existing shared backend boundary and authenticated runtime-status tracker now publish a passive, request/dispatch-bound measurement contract. Separate observed working capacity, current input, generated/request-total usage, retained occupancy and physically available capacity. Reuse existing qualified exact rendered-input measurements only for their matching payload; accept ordinary usage and documented native progress/timing counters when returned. Keep historical readings distinct, reset on actual dispatch including recovery and endpoint fallback, and isolate concurrent requests. Native occupancy or no-eviction derivation requires independently verified same-sequence evidence; absent evidence is unknown, never estimated or manufactured from a server's name, byte counts, cumulative usage or another sequence's cache. No extra inference or tokenizer calls, backend polling, forced prefill, cache invalidation, new authority or prompt changes are authorized.

**IMPLEMENTED — VALIDATE:** common production observation path, monitor presentation and native-adapter seam. The standard generic HTTP transport does not itself supply a universally qualified retained-occupancy measurement; actual backend-specific native occupancy qualification remains open under the existing F1/BCI/exact accounting work. Do not claim exact live occupancy on servers that only emit completed-request usage. Preserve the independent Dynamic Reasoning budgets and all previously retained Omni obligations. This is an observational upgrade, not a new backend-control subsystem or release qualification claim.

## 11. Versioned Main development milestone — December 15, 2026

Owner directive: advance the public runtime version to **v0.5.0-dev.1**, reflecting major architectural and operational progress since the v0.1.1 published package. Versioned checkpoint [a0408d5a](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a0408d5af32524ea3ef1d85089563b69e54f3ee9) (v0.5.0-dev.1): all six workflows passed: [Main CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789222), [Omni deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789245), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789314), [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789179), [agent connections](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789277), and [native path portability](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789237). The Omni deterministic job reported **1,401 passed, zero failures, two warnings, 92.43 s**. Native-path qualification passed including macOS. This is the pinned repository-verifiable automated evidence, not comprehensive live qualification. The milestone version changes the displayed runtime/product identity and corresponding version oracles/documentation, not configuration schema, orchestration protocol, tool authority, cognitive policy or inference behavior. The intended annotated Git milestone tag is v0.5.0-dev.1, bound to the exact version-bump commit. The development milestone is not a packaged release, final Omni closure or authorization to discard outstanding work. Continue existing approved completion and applicable qualification from Main; retain prior release tags and evidence.

## 12. Native inspection catalog availability — December 15, 2026

Owner-authorized correction under existing U2/A1–A4: source review of Pi's Jack provider identified that automatic activation of genuine registered native inspection tools was limited to Architect and Inspector. Use the authenticated actual runtime flow and existing `allow_tools` controls instead, independent of model or thinking level. Expand ordinary Pi default selections with genuine built-in inspection tools only; preserve explicit tool-selection flags, resolved `defaultTools` when the installed API exposes it, different active selections and user removal of Jack-added tools. Retire only Jack-added tools when switching away or the runtime loses tool capability. Preserve existing stage-specific catalog projection, native execution admission, security and separate managed capability contracts. No upstream harness change, new schema, prompt, inference or authority. Scope: Pi adapter implementation; exact installed-harness catalog and matched recovery/cost experiments remain to be validated. No unsupported aggregate live results or change to outstanding Omni obligations.

---

### Document control

Active revision: v1.6. Technical baseline: v1.5 and its retained predecessor bodies. Permanent charter unchanged. Existing failure-path register retained. No unfinished mandatory work deleted; no new feature scope, production patch or qualification claim added by this document. The owner-directed process changes are effective for subsequent work. The green rollback checkpoint, observed pre-correction live evidence and corrected candidate's qualification status are recorded above. The K8 and December 15 live-campaign amendments are part of active v1.6. Section 8 records exact CI evidence, private evidence locations, publication limits and the existing R13 advisory correction disposition; neither amendment removes outstanding work or claims complete post-correction live qualification or release authorization.
