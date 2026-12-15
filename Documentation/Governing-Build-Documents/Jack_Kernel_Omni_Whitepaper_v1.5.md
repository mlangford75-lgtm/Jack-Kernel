# Jack Kernel Omni Whitepaper v1.5 — governing text edition

**December 14, 2026 | Owner-directed scope and sequencing update**

The permanent Jack Building Philosophy remains controlling. This revision retains the entire v1.4 governing text below without removing, closing, changing the priority of, or weakening any existing requirement, work ID, acceptance oracle, security invariant, or release gate. The only addition is the following explicitly deferred, non-mandatory optimization candidate. Historical revision and checkpoint statements in the retained text remain historical; this is a documentation-only update, not a new implementation or qualification claim.

## Deferred optimization candidate — Coder cross-turn prompt-prefix stability

**Candidate ID: OPT-01 | Status: DEFERRED — NOT AUTHORIZED FOR INVESTIGATION OR IMPLEMENTATION**

**Owner directive, December 14, 2026:** Record this as a candidate only. Investigate it only after every existing Omni implementation obligation has been completed or formally dispositioned under the existing governing rules, and all applicable deterministic, security, live, and combined validation of the original program has been completed. Until that point, do not investigate, prototype, implement, benchmark specifically for this candidate, alter prompts or message ordering, add regression cases, or divert resources from the existing build program. This is not a release blocker, a new mandatory F-04/A2/K6 acceptance criterion, or an authorization to merge. After the prerequisite validation, investigate first; implementation requires a separately justified decision and explicit owner approval.

### Evidence and hypothesis (recorded for later consideration, not adopted)

A third-party review supplied by the owner of a two-user-turn Pi/LM Studio trace (December 14, 2026, approximately 05:56–05:57 local time; Coder Flash, Qwen3.5-9B-MTP Q6_K_XL, slot 0) reports total prompt-evaluation time of 1,847.0 ms in turn 1 and 677.0 ms in turn 2; actual evaluated prompt tokens of 8,318 and 2,244 respectively; and estimated aggregate KV reuse of 76.8% in turn 2. The second-turn Coder inference evaluated 1,327 tokens in 350.5 ms, with estimated reuse of 4,355 of 5,682 prompt tokens. These are observations and reconstructed estimates from the supplied short trace, not a controlled comparison, universal backend qualification, or proof of a long-context scaling defect. The auditor's exact attribution of the cached boundary to the plan, its claims about future turns, and the proposed remedy remain hypotheses.

The candidate is to consider relocating the current-turn Architect plan from the changing early Coder system envelope to a later, explicitly advisory task-data position, potentially after the authenticated current user request, while retaining the exact original task, a stable legitimate historical prefix and valid inspection evidence. Existing source references for eventual investigation: `jack_kernel.py` (`_coder_project_executor_request`, `_coder_plan_wire_content`, `_coder_isolate_planner_request`, stage request construction and system-message folding); existing cache prefix diagnostics and K8 authenticated retirement. Related existing work: F-04/A2, K6 and K8. These references do not reopen those obligations or prescribe an implementation.

### Future investigation conditions (only after prerequisite validation)

Compare the validated existing projection against a candidate using actual backend-bound wire and rendered token prefixes, physical KV reuse or explicitly identified estimates, prompt evaluation tokens and latency, overall task time and completion quality, across representative growing multi-turn coding contexts and same-turn tool continuations. Consider cold/warm runs, stage transitions, backend/template differences and K8 retirement; do not assume a single-slot trace proves cache mechanism or universal savings.

Preserve SCI, exact authenticated user intent and applicable instructions, independent Coder judgment, Architect isolation, plan-as-advisory-data semantics, valid tool-call/result ordering and provenance, existing stage authority, privacy, accounting, continuation ownership, frozen answers and K8 evidence retention. Reject any layout that sacrifices correctness, security, cognitive quality, compatibility or useful work for cache reuse. Prefer a narrow shared projection change only if measured benefit is meaningful; no new cache infrastructure, extra inference, or prompt rewrite is authorized by this entry. Retain the validated implementation as rollback. No arbitrary numerical performance target. A negative or inconclusive investigation is a valid disposition.

**Sequencing:** Finish and validate all existing Omni work first. OPT-01 remains deferred and non-blocking; release governance and explicit owner authorization remain unchanged.

---

## Retained governing body — Omni v1.4 (verbatim)

# Jack Kernel Omni Whitepaper v1.4 — governing text edition

**Jonathan Michael Langford | December 14, 2026 | Engineering governance**

**Current binding revision.** This owner-directed revision adds Universal Operational Stall Awareness and Incomplete-Handoff Continuity to the existing Omni program. The complete v1.3 text, including all 33 original page sections and its corrective audit, follows the new binding addendum unchanged. Historical baseline and version statements inside that retained text describe their original revisions; use the current checkpoint and explicit clarifications above them for present decisions. No previous unfinished requirement, work ID, acceptance oracle or release gate is removed. No formatted PDF is asserted. The permanent Jack Building Philosophy remains controlling.

**Reading order:** v1.4 corrective addendum → retained v1.3 governing body → R13 register. Only explicit v1.4 clarifications supersede prior language; all other requirements remain binding.

## v1.4 binding corrective addendum — Universal Operational Stall Awareness and Incomplete-Handoff Continuity

**December 14, 2026 | Owner-directed addition | Mandatory / OPEN**

### Decision and scope

The project owner has accepted the independently reviewed operational-stall and incomplete-handoff proposal, subject to the Jack Building Philosophy. The third-party audit is investigative evidence, not governing authority. This addendum is the binding disposition. It extends existing K7, K8, ACG, R07–R10 and R13 obligations; it does not create a competing program, replace R01–R13, waive unfinished work or authorize implementation of unrelated future features.

Jack should become more aware of operational difficulty without taking control of how a model solves the problem. Distinguish actual security boundaries, reported operational failures, unverified outcomes, verified progress, and demonstrably redundant execution. Failure counts are observations, not authority. The model retains cognitive judgment; Jack retains deterministic mediation, the harness its native execution boundary.

### Source-confirmed findings and work IDs

| ID | Finding and source anchor | Required disposition |
| --- | --- | --- |
| R13-25 / K7 / ACG / R08–R09 | `jack_tool_recovery.py: ToolRecoveryState.progress, _reset_failure_streak, fail, operation_key, advice`; `jack_kernel.py: _tool_recovery_record_results, _tool_recovery_check, _pending_tool_resume_history`. An unrelated reported success clears consecutive and same-operation failure history. Interleaved failures can disappear; a successful sibling in a mixed batch may suppress guidance. | Add bounded stage/turn-owned operational observations across unrelated successes; route new observations into existing ACG. Preserve the existing consecutive-failure and security contracts. Qualify shared admission paths and mixed batches. |
| R13-26 / ACG / K7 / R08–R10 | `ToolRecoveryState.advice`, `_stage_recovery_advice`, existing tools-off recovery handoffs. Generic strong guidance emphasizes another method but does not consistently communicate that genuinely blocked work may end usefully and honestly. | Add concise role-appropriate permission to conclude incomplete work when no viable authorized method remains. Preserve already useful work, identify blockers and next actions, and respect stage boundaries and budgets. No mandatory extra generation. |
| R13-27 / K8 / R07 / R10 | `jack_kernel.py: _coder_planner_prior_knowledge, _compact_agentic_completed_capsules, _tool_recovery_handoff_nonstream, _tool_recovery_handoff_stream`; `jack_agentic_forensics.py: fail, match_visible, match_visible_turn`. Historical Architect memory selects authenticated M, while failed turns lack M; current handoff text lacks a distinct authenticated incomplete outcome contract. | Establish an authenticated, explicitly incomplete H artifact where the existing lifecycle supports it; project relevant historical evidence without conferring authority or fabricating M/A1. Preserve safe fallback and unique evidence. |

These findings are anchored to the source inspected at `bb332b465f1acd453e0d6f8c2f7d31ee81ecc13d`. They are not live reproductions, and no new source implementation is asserted by this revision.

### Contract 1 — operational stall awareness

1. Extend the existing `ToolRecoveryState` with bounded per-operation failure observations and repeat-error observations. A reported success clears the applicable operational observation only when it refers to the same represented operation; unrelated success must not erase that history. Preserve the existing global streak semantics, actual admitted-call/result identity, duplicate-result suppression, and UNKNOWN neutrality. Keep pre-execution rejection observations distinct from executed-tool failure observations. Preserve immutable security-denial logic and all current security boundaries.
2. The existing abbreviated/case-folded `operation_key` may group advisory observations. It does not establish exact callable, argument, executor, platform, case-sensitive path, CWD or resource equivalence. Use stronger qualified identity and relevant state evidence for any consequential redundancy decision. Do not infer cross-tool equivalence from names, matching paths or error strings. Mixed/parallel batches must not fabricate chronology or discard authorized sibling outcomes.
3. Repeated equal errors indicate possible difficulty, not proof of zero progress. Different errors indicate changed reports, not necessarily progress. A successful write/read is a reported outcome, not proof of substantive correctness. Legitimate iterative debugging, changed files, changed prerequisites, pagination, repeated verification, and independent task work remain admissible.
4. Additional per-operation counts and error streaks are advisory signals. Do not adopt the auditor's proposed 15-identical-error hard ceiling, a new arbitrary numeric termination rule, or automatic escalation. Retain established SOFT_ATTEMPTS=5, STRONG_ATTEMPTS=15, HARD_ATTEMPTS=25 and POLICY_REPEAT_LIMIT=3 and the existing qualified repeated-cycle/redundancy mechanisms, subject to their already binding R13 disposition. Any additional hard intervention requires independently established applicable authority/lifecycle or actual redundant-cycle evidence, existing bounded handling, and explicit justification under the permanent charter. No blanket ban on an operation.
5. Reuse authenticated pending-state material, including the full new observation state and any bounded eviction/compatibility semantics. Legacy checkpoint material must remain distinguishable; do not fabricate historical counts, trust caller-supplied counters, or erase accepted results to migrate the representation. Preserve stage/task isolation, receiving-model independence, accounting, privacy, release integrity and existing continuation semantics. Bound added memory and processing; do not introduce duplicate trackers or synchronous hot-path storage merely for advisory statistics.

### Contract 2 — role-aware Adaptive Corrective Guidance

Reuse the current ACG and recovery interfaces. Issue brief evidence-driven guidance on newly observed difficulty, with deduplication and meaningful escalation; avoid flooding the model with repeated stale notices. A known blocker can warrant accurate guidance without waiting for an arbitrary count. Do not require a model to quit while it has a viable authorized method, nor require it to exhaust the existing ceiling when a blocker is already understood.

Intended semantic content (not a mandatory rewrite of static prompts):

> Jack Kernel Message: Operational Recovery Guidance. The same operation has failed repeatedly. Reconsider the underlying cause rather than repeating unsuccessful approaches. If a viable authorized approach remains, continue. If the remaining work is genuinely blocked, preserve completed work and clearly report the unresolved blocker, verified or reported progress with correct provenance, and what is needed to continue. Do not fabricate completion or bypass security restrictions.

Adapt the guidance to the actual stage: Architect remains read-only, preserves findings and passes unresolved prerequisites to independent Coder, and does not answer the task; Coder preserves implementation and reports remaining work; Inspector reports supported findings and unverified gaps without losing research tools; Agentic and native execution provide the most useful available answer; Debugger distinguishes diagnostic tooling failure from target-code defects and retains pass evidence; retrospective stages retain their memory-only contract; One-Shot Max retains its single-turn erasure/lifecycle contract and never falsely announces successful task completion. No approved prompt rewrite, X-High change, new supervisory stage, mandatory additional inference, or Flash inference expansion is authorized. The existing optional tools-off handoff generation is not assumed free: audit its role, remaining allowance, output contract, terminal semantics and transport parity under R09/R10/R13; never renew consumed allowance for a handoff.

### Contract 3 — authenticated incomplete-handoff continuity

H denotes host-authenticated historical incomplete handoff, not successful completion, hidden memory, tool receipt, active user instruction, or executable checkpoint. U remains the exact authenticated user objective; successful existing U/M/E/A1 contracts are unchanged. H must carry distinct provenance and terminal disposition and must distinguish verified evidence from reported outcomes, model summary, unresolved effects and unknowns. Authenticating H establishes its bytes and provenance, not the correctness of every model assertion.

Reuse the existing forensic journal and protected recovery/evidence infrastructure; no competing transcript store. For eligible existing lifecycle paths, bind an exact screened handoff to the owning task, runtime/lane, stage/attempt, host-produced wire fingerprint and accepted evidence/receipt identities with existing privacy and authority checks. Retain recoverable evidence where safely eligible; a fingerprint alone does not reconstruct unretained bytes. Do not record private reasoning or raw sensitive content in the fingerprint journal. Ensure the evidence publication/terminal status ordering survives interruption without inventing client delivery or executor settlement. Preserve successful/degraded answer contracts, native/structured output compatibility, incomplete terminal semantics and independent retention/expiry rules. Do not add text to strict structured output merely to advertise H; require an actually compatible representation or truthful limitation.

On subsequent genuine user turns, authenticate the exact retained/replayed artifact under established ownership and integrity rules; tag only host-validated H. Keep H distinct from M, A1 and E in K8 and cognitive projections. Project relevant H as historical data alongside M where appropriate (particularly fresh Architect planning), not old dialogue, instructions, planner examples or verified current workspace state. Preserve the original active user request and applicable caller instructions; independently inspect relevant present facts. Forged/edited/ambiguous H must not receive authenticated status. An incomplete turn must not gain successful K8 evidence retirement merely because H exists; retain unique, unmatched, uncertain and privacy-eligible evidence according to existing policies, with safe fallback where authentication is unavailable. No new executable authority, implicit task resume, budget renewal, effect replay, hidden model transfer, cross-owner access or continuation after One-Shot erasure. Extend to other profiles through their actual lifecycle contracts, not by forcing Agentic memory framing on every native or staged path.

### Acceptance and implementation order

| Work | Acceptance oracle |
| --- | --- |
| R13-25 | Interleaved failure/read/edit/success sequences; same-operation success; changed failure reports; identical reports during genuine multi-file progress; mixed/parallel sibling results; duplicates and UNKNOWN; command/path/CWD/case collisions; bounded state; tampered/legacy checkpoints; exact accepted evidence retained across model changes. Verify useful guidance without false handoff or additional tool grants. |
| R13-26 | True environmental blocker versus viable alternative; weaker-model looping and stronger-model productive iteration; Architect-to-Coder independent handoff; Inspector research, Debugger and tools-off memory roles; native/Flash/One-Shot contracts; privacy, security denial, accounting and stream/nonstream/Responses parity. Verify no unnecessary model call, no false success and no forced premature termination. |
| R13-27 | Exact incomplete handoff replay into a new user turn; relevant previous progress visible to Architect while current U remains authoritative; altered/forged/duplicate/cross-owner H; model-reported vs verified facts; lost delivery and partial terminal paths; memory failure, budget exhaustion and loop handoff; K8 preservation; native and structured transport limitations; One-Shot isolation; restart where eligible. Verify no invented receipt, false completed status, duplicate execution, revived allowance, unsafe retention or leaked content. |

Complete the remaining durable publication and terminal-output repairs and the operational-awareness/ACG work in a coherent dependency order. R13-25 and R13-26 share K7 and ACG; R13-27 consumes the established R07 durable evidence, terminal authority and K8 projection contracts. Parallelize independent work where safe. Prefer strengthening representative existing tests; add only tests that establish a genuinely missing invariant. Do not weaken existing assertions to legitimize an implementation preference. Qualify the exact combined candidate with the full deterministic and security gates and controlled live Ling (fast/weak) and Athena (difficult/strong) tests. Measure useful completion, redundant calls, false interventions, latency, context and verified effect/evidence continuity. No numerical test-count target. Existing backend, harness and OS acceptance coverage remains binding; no claim of universal implementation before actual qualification.

The observations may be reusable by Coder-Hybrid and future Staged Execution, but a counter does not authorize cloud transfer, a model switch or the next execution step. No new scheduler, cloud escalation trigger, mandatory model assignment, or expansion of the current program is authorized. Existing Omni hybrid obligations remain open on their established terms.

### Current checkpoint and explicit carry-forward

As of December 14, 2026, the last source candidate before this documentation revision is [bb332b46](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/bb332b465f1acd453e0d6f8c2f7d31ee81ecc13d), PR #188, Main/base `961021368325d99eec1ee356cc463e5401cae9c8`. [Deterministic run 49233306113](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49233306113) verified 1,370 passed, 0 failed, 2 warnings, 72.75 seconds on that exact revision. This supersedes older **current candidate** references in the retained historical text; it is not combined security or live qualification.

| Work area | Current disposition (not a waiver or closed requirement) |
| --- | --- |
| Batch A / R06–R07 / R13 | Proportional replay/authority, model-independent evidence and receiving-resource corrections implemented in part; independently qualified effect reconciliation, cross-tool equivalence and executor settlement remain open. |
| B1–B4 / R07 | Independent evidence retrieval, frozen A1 retention and predecessor evidence implemented for eligible scoped records. Journal-first abrupt-exit loss window narrowed by bb332b46. Native terminal artifacts, exact retrospective wire material where required, mismatch/storage failure disposition, successor delivery and executor settlement remain open. No distributed atomicity or universal crash recovery claim. |
| B5–B8 / R03 / R10 | Partial-answer preservation and bounded native schema validation advanced; legacy Deep Research Synthesis receives its scoped contract. Remaining wrapper compatibility, structured-output limitations, end-to-end streaming and both-API terminal parity require implementation or documented justified disposition and qualification. No removal of mandatory memory/Work ID framing. |
| R13-25–27 | New binding operational-awareness, ACG and incomplete-handoff requirements. OPEN; implementation and qualification outstanding. |
| R01–R12, existing R13-01–24 and all existing R13 inventory paths | Retain every existing obligation, finding, acceptance oracle and outstanding disposition. No blanket closure based on this update or green CI. |
| Original K1–K8, S1–S5, U1–U7, A1–A7, F-01–F-20, SCI, PCA, BCI, Dynamic Reasoning v1.4, One-Shot Max, ACG, existing harness/backend/OS matrix and release gates | Carry forward all original work and dependencies. P0 takes precedence; remaining original Omni work follows under existing scope and acceptance rules. No unfinished work removed or silently deferred. |
| Final systemic audit, combined security, controlled live qualification and release | OPEN. Pin the combined source revision, record independently verified outcomes, distinguish skips and unsupported behavior, and obtain explicit owner authorization before Main merge. |

The detailed [R13 Failure Path Register](Omni_R13_Failure_Path_Register.md) remains the authoritative finding/disposition ledger. The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) is unchanged. All text, work IDs and acceptance oracles from v1.3 are retained below, including its original page identifiers and source evidence; historical date-specific statuses are not new assertions. No earlier incomplete work is removed by this revision.

---

## Retained governing body — Omni v1.3 (verbatim)

# Jack Kernel Omni Whitepaper v1.3 — governing text edition

**Jonathan Michael Langford | December 13, 2026 | Engineering governance**

Revision directed by the project owner: Jack must be able to orchestrate different models on the same task. Task continuity is model-independent; inference-specific capability and accounting are not. This revision replaces the conflicting model-binding language in R06, clarifies the shared architectural contracts, and records the corrective audit without reopening unrelated work.

Derived from the owner-approved 33-page Omni v1.2 PDF (source SHA-256 `d59d6d6310ca6357bb0997cee0875b05c81a7209cf30217ce6dfd07111b453bc`, 1,199,723 bytes). Original page identifiers are retained for traceability, not as a claim that a new formatted PDF exists. Unchanged prior evidence and references remain historical at their stated revisions. The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) remains unchanged. All original obligations and acceptance oracles remain binding except where explicitly clarified here.

**Current green deterministic reference:** `f22a56962eb8184b53d9aec91bf26ba2cfae92cd`, PR #188, [CI run 49169641124](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49169641124): 1,344 passed, 0 failed, 2 warnings, 71.81 s. Main/base at readback: `961021368325d99eec1ee356cc463e5401cae9c8`. This is not live qualification or proof of the model-transition contract. The model-binding implementation at this revision requires correction. No merge is authorized.

**Revision map:** Original pages 1, 5, 10, 13, 21, 26, 29, 30, 32 and 33 clarify model independence, accounting, SCI, R06/R07/R13 and release order. The appended implementation and acceptance notes are part of this revision.

## Original page 1

JACK KERNEL / ENGINEERING WHITEPAPER                                                                             OMNI | v1.3




 OMNI / GOVERNING COMPLETION WHITEPAPER



 Jack Kernel
 Omni
 Unified completion, resilience and release program

 Programmable Cognition, Deterministic Control
 December 13, 2026 | Version 1.3 | Engineering governance


  One release. Five harness families. One authoritative work register.
  Complete the current experimental program without losing earlier obligations as new
  improvements are discovered. Preserve useful cognition, real security, operational resilience
  and independently verifiable work.



 Abstract
 Jack is a universal inference-enhancement kernel between independently installed harnesses and
 model servers. Omni integrates Inspector, Architect/Coder, Adaptive Corrective Guidance (ACG), the
 Universal Jack Kernel Message, Dynamic Reasoning v1.4, One-Shot Max, authenticated evidence
 retirement, SCI, PCA and BCI. Version 1.2 establishes mandatory Priority 0: architectural resilience and
 proportional enforcement, addressing the systemic work-loss and capability failures uncovered in the
 vision investigation. Version 1.3 establishes model-independent task continuity: Jack owns the task;
 models are replaceable cognitive resources at valid inference boundaries.


   Release scope                 Binding decision

   Harnesses                     Pi; Codex; OpenCode; JanAI (CLI/Desktop); Odysseus (PewDiePie harness). Odysseus and
                                 PewDiePie are one integration, not two.

   Current branch                PR #188, experimental/inspector. Main remains unchanged until the combined gate and
                                 explicit merge authorization.

   Build sequence                P0 mandatory corrective program first; existing sequence follows.
                                 Immediate credible security containment takes precedence.

   Evidence standard             Every mandatory requirement and F-01–F-20 finding needs a source-anchored disposition;
                                 implementation is not qualification.

 All original work IDs and v1.4 budgets remain binding. Priority 0 on pp. 26–33 supersedes normal scheduling; existing pp.
 20–25 remain binding. No unrelated feature, prompt rewrite, test-count target, merge or upstream harness modification is
 authorized.



 RELEASE BLOCKER / PRIORITY 0
 R01–R12 and systemic sweep R13 must be resolved and qualified. Correct the cause of needless
 task termination, not merely the reported symptoms.




Programmable Cognition, Deterministic Control                                                                 DEC 2026 • 01

---

## Original page 2

JACK KERNEL / ENGINEERING WHITEPAPER                                                                              OMNI | v1.3




 02 / BASELINE



 Pinned evidence and immediate blockers
 Verified candidate: c41e4d7e11246086057695e6db5916e365aa4974
 PR #188 base: eae2512cddc1a0d389f50a28dd603a5f0e0849de (main).
 GitHub readback Dec. 13, 2026. Experimental branch; no merge or local restart authorized.

   Current evidence                       Result

   General CI • 49060376038               1,254 passed, 0 failed, 2 warnings; 61.06 s (Windows baseline, job
                                          150910285956).

   Six successful workflows               Independent Pi bridge; agent connection contracts; native path portability;
                                          Coder Architect authority; Runtime Code Integrity; combined runtime
                                          integrity/policy authority/diagnostic privacy.

   Two skipped workflows                  Audit 4 Windows baseline and secured candidate. Skipped is not passed.

   Live evidence                          Prior Antigravity tests were on earlier revisions. Corrective candidate is not
                                          live-qualified; original raw local captures and installed runtime identities must
                                          be rebound.


 B0 — Prior deterministic blockers resolved; live closure open

   Earlier blocker                        Disposition and required proof

   First forbidden Architect reach        Previous expectation of zero tools after one denial superseded by proportional
                                          deny-and-continue: retain valid inspection, bounded repeated violation handoff,
                                          Coder independent. CI green; actual forbidden effects must never execute.

   Managed list_directory schema          Prior path-only fixture mismatched optional offset. Test real
                                          exported/harness-translated schema, exact registration and actual executor
                                          admission; negative mismatch/spoof controls remain binding.

   Corrective campaign                    Rebind exact SHA, local checkout, installed adapter and runtime/lane; qualify
                                          original defects, not merely fixtures. See p. 20. SCI/PCA/BCI are explicit new
                                          qualification obligations.


 Closure rule: preserve the green rollback baseline, independently verify live operations and re-run
 targeted and full deterministic suites at the final candidate. Do not infer that corrected fixtures prove the
 live connector. No existing mandatory failure is waived.

 [5,6,10] GitHub commit c41e4d7e and Actions run 49060376038; prior baseline 3ca28251 remains historical evidence.




 P0 NOW OPEN: the green baseline is rollback evidence, not proof of resilience. Pin its exact successor,
 reproduce the new findings and complete pp. 26–33 before unrelated work.




Programmable Cognition, Deterministic Control                                                                 DEC 2026 • 02

---

## Original page 3

JACK KERNEL / ENGINEERING WHITEPAPER                                                                               OMNI | v1.3




 03 / HISTORY


 Carry-forward lineage and evidence
 boundaries
   Checkpoint                        Accepted work or unresolved obligation

   PR #183 / Dec. 2–3                Qualified security/CPU/backend-discovery and Windows Pi reference. Earlier 105
                                     inherited failures were historical debt, not a current count. Retain real integrity and
                                     forensics. Earlier milestone-tag publication, fresh-clone smoke and raw report
                                     availability require readback.

   PR #184 / Dec. 3–7                Bounded Codex CLI connector accepted and merged. Preserve tool withholding and
                                     inference interruption behavior; native child process survival after interrupt was
                                     reproduced directly against LM Studio/stock Codex on Windows. Do not claim native
                                     execution cancellation control. Keep separate PowerShell harness launch.

   PR #187 / eae2512c                Regression rationalization; accepted Main reports 1,089 qualified tests in commit title.
                                     Current branch results supersede earlier counts, not the security contracts.

   PR #188 / 1b7607f3,               Independent v1.4 accounting, identity-bound consent, One-Shot Max
   30e2fd8f, a61e1c87                Coder/no-memory flow, old pooled-budget retirement. Live extension/actual backend
                                     enforcement remains unproved.

   310fc399 → 8943ab85               Audit remediation for failure framing, credential origins, multimodal ownership,
                                     receiving admission, caller roles, credential ledger/resources, native Pi edit,
                                     Architect/Coder order.

   3c827118 / Dec. 11                Recorded seven successful workflows, two skipped. This older green checkpoint does
                                     not qualify newer changes.

   7b60d9b4 → 228d93ae               Inspector directory recovery, native Pi inspection, Codex managed MCP, metadata,
                                     read-only announcement, reasoning presentation, canonical names for desktop clients.

   0b291921 → 8f2ec65c               Universal message, role-specific tool hints, ACG outcome and filesystem/environment
                                     recovery. 8f2ec65c had 1,231/1,232 passing; 233dc1fd aligned obsolete prompt-prefix
                                     checks.

  3ca28251 → c41e4d7e               Earlier two failures superseded by 1,254/1,254 and six specialized passes. Corrective
                                    batch: read-only authority, cancellation, ownership, memory and inspection. See p. 20.



 History is evidence, not permission to reopen settled design
 The formerly disabled native edit default was superseded by the approved two-failure recovery contract.
 Earlier proposals for a pooled reasoning budget, absolute 128K ceiling, standalone Native-style One-Shot
 Max, and Flash exclusion from K8 are superseded. Earlier deferred Odysseus work is now explicitly in
 scope under its PewDiePie identity. The separate Coder historical-memory presentation experiment was
 isolated in 7bc5bd44; do not revive it without authorization.
 [1–4, 5–9] Governing papers, PR/commit history and recovered earlier planning records. Earlier live results remain reported
 evidence unless the raw artifacts are available.




Programmable Cognition, Deterministic Control                                                                   DEC 2026 • 03

---

## Original page 4

JACK KERNEL / ENGINEERING WHITEPAPER                                                                              OMNI | v1.3




 04 / ARCHITECTURE


 One architecture, no competing
 programs
  Jack owns facts and boundaries. The agent/model owns intent, reasoning, strategy,
  implementation and verification within its role. The harness owns native execution and
  presentation. Jack may mediate and improve their interaction, but must not claim execution
  authority it cannot enforce.


   Layer                            Invariant and completion requirement

   Kernel                           Canonical task and transaction ownership; independent stage accounting; evidence and
                                    frozen-answer preservation; recovery without replaying accepted effects; one shared
                                    recovery and authority path.

   Deterministic security           Real authorization and consequence checks, not name-based certainty. Contain actual
                                    exposures; ordinary operational failure is not a security incident. Withhold unauthorized
                                    effects while preserving safe siblings.

   Universal mediation              Chat Completions and Responses protocol adaptation; native tool catalog and
                                    outcomes; stable SSE, reasoning and multimodal evidence; legitimate environment
                                    context without authority elevation.

   Programmable cognition           Preserve existing Native presets and staged agents, thinking modes, Architect/Coder
                                    separation, frozen answers and memory contracts. No prompt expansion or extra
                                    inference simply to perform deterministic recovery.

   Adaptive Corrective              Proactive factual mode/tool synopsis plus narrowly triggered, stage-aware correction
   Guidance                         using actual admitted outcomes and available capabilities. No fabricated tools, security
                                    bypass, model-quality scoring or subjective reasoning suppression.

   Context efficiency               Dynamic Reasoning controls computation, not simultaneous physical context. K8
                                    reclaims completed-turn history only where authenticated and recoverable; do not
                                    conflate the two.

   Performance                      Whole-task success and verified quality, total cost/time, cache and context, CPU,
                                    streaming jitter and security-equivalent operation. Beneficial scoped adaptation is valid.



 Release status vocabulary
 OPEN = unresolved mandatory or identified work; IMPLEMENTED = relevant commit exists, proof
 outstanding; VERIFY = prior evidence is incomplete or must be rebound; CONDITIONAL = act only on
 demonstrated value/defect; EXTERNAL = reproduced limitation outside Jack, explicitly scoped. No item
 is closed solely by a commit title. Final dispositions are fixed, retired, disproven, intentional with
 evidence, external limitation, or justified deferred improvement.
 [1] Architectural Resilience v1.3, pp. 2–3, 9–12; [2] Build Order v1.2, pp. 1–3; [8] ACG v1.1 review.

 Binding context-integrity guarantees: SCI delivers the original active task and applicable instructions to each
 executing stage. PCA retains admitted context during rolling generation. BCI verifies actual backend budget and
 transition behavior. Integrate into K4/U1/A2/F1, not separate systems. See pp. 21–23.




Programmable Cognition, Deterministic Control                                                                  DEC 2026 • 04

---

## Original page 5

JACK KERNEL / ENGINEERING WHITEPAPER                                                                               OMNI | v1.3




 05 / PRIORITY 1


 Kernel: identity, failure and continuity
   ID / disposition                  Remaining work and acceptance oracle

   K1 • F-07                         Failure framing at both APIs: distinguish natural stop, operational failure, cancellation,
   IMPLEMENTED / VERIFY              pre-generation admission, output exhaustion and security interrupt. No false
                                     successful stop; valid pending state rearmed only when safe; frozen output preserved.
                                     Test real client and worker behavior, not merely valid SSE.

   K2 • F-06                         Canonical authenticated task ownership before projection. Correlate tool results to the
   IMPLEMENTED / VERIFY              original transaction with trusted transport evidence; ID or adjacent attachment text
                                     alone is insufficient. Preserve genuine new text/images, parallel batches and
                                     duplicates without replay. Task authority is independent of the producing or
                                     receiving model; bind stage, task, owner, evidence and admitted effects, not model ID.

   K3 • F-18                         Separate actual receiving overflow from generation exhaustion. Preserve valid
   IMPLEMENTED / VERIFY              checkpoints, distinguish known non-consumption from uncertain consumption, and
                                     never renew allowance on retry/replay. Cross-stage and tool continuation tests.

  K4 • F-01                         SCI: carry applicable caller system/developer context with provenance and order. A
  REOPEN / VERIFY                   credible stage-builder omission requires end-to-end repair/verification in both APIs;
                                    never elevate caller authority. See p. 21.

   K5 • F-19                         Inventory unreachable branches, stale selectors and overlapping diagnostics. Remove
   RECOMMENDED / OPEN                proven dead paths; gate nonessential full-history probes only after cache and authority
                                     dependency tracing.

   K6 • F-11                         Measure synchronous I/O, per-fragment allocations, HMAC/hash counts, source
   CONDITIONAL                       observation and event-loop stalls. Optimize demonstrated waste without weakening
                                     live integrity or forensic durability.

   K7 • F-20                         Language-independent loop signals only if demonstrated useful with false-interruption
   CONDITIONAL                       controls; do not judge stochastic reasoning or suppress productive work.

   K8 • Context                      Authenticated Completed-Turn Evidence Retirement across nine profiles. See next
   RECOMMENDED / OPEN                page; distinguish existing consumed internal-tool receipts from historical
                                     caller-replayed raw exchange retirement.



  Dependency: K1 → A4; K2 → U4; K4 → U1. Establish ownership and failure contracts once in the
  kernel, then consume them at adapter boundaries.

 [2] Build Order v1.2, p. 2; [6] current source and audit-remediation commits.


 Corrective batch: K1 non-streaming disconnect watcher and K2 journal runtime/lane ownership are
 implemented; upstream cancellation, checkpoint continuity and concurrent isolation remain live gates. K7 now
 recognizes repeated unchanged multi-call inspection cycles in Inspector and Architect; preserve productive
 repeated reads, pagination and changed observations. K8 remains open. The original K1–K8 acceptance oracles
 remain binding. [10]




Programmable Cognition, Deterministic Control                                                                   DEC 2026 • 05

---

## Original page 6

JACK KERNEL / ENGINEERING WHITEPAPER                                                                              OMNI | v1.3




 06 / PRIORITY 1 / K8


 Authenticated completed-turn evidence
 retirement
 The source at 3ca28251 still explicitly retains historical caller-replayed tool protocol in
 _compact_agentic_completed_capsules(). Existing stage-local receipt conversion and active frontier
 management do not establish K8. The original retirement experiment [4] excluded Flash and included
 Translated; the newer binding K8 decision [2] governs: nine Agentic/Inspector/Coder profiles, Flash
 included under deterministic constraints, Translated retired.

   Boundary                        Required behavior

   Active task / tool              Preserve existing evidence, reasoning, valid pending transactions and cache prefix. No
   continuation                    additional mid-turn pruning, no new compulsory summarization, no duplicated
                                   execution.

   Architect → Coder               Retain plan and consequential authenticated inspection evidence for independent
                                   execution; retire Architect raw reasoning under existing contract. Do not transfer
                                   stage-only corrective instructions as Coder authority.

   Execution → memory              Agentic/Inspector cognitive memory consumes existing chronological reasoning/tool
                                   evidence, not frozen A1 or original U; Coder memory includes exact Coder A1 and
                                   executor source, excluding Architect plan and raw reasoning/inspection. Preserve
                                   existing Flash deterministic path.

   Durable commit                  Authenticate closing U/M/E/A1 capsule and complete call/result groups. Establish
                                   authorized exact readback/recoverability, verify integrity and atomically bind eligibility
                                   to durable commit. Memory alone is not proof.

   Next genuine turn               Retire only matched, complete eligible historical groups from the model-facing
                                   projection. Keep exact U, M when applicable, host receipts E, and A1. No duplicate IDs or
                                   changed receipt order; caller replay cannot resurrect verified retired groups.

   Failure / uncertainty           Retain raw active, failed/degraded, unmatched, unauthenticated, changed, ambiguous,
                                   unique unrecoverable or consequential evidence/media. Fail to original projection on
                                   storage, readback, identity, integrity or protocol failure.



 Implementation and acceptance
 Reuse existing commit, compaction, receipt and authorized evidence-retrieval paths. Flash may retire
 only demonstrably redundant, losslessly represented or securely recoverable evidence; excerpts/hashes
 alone are insufficient. Recover exact original content with provenance without re-running the tool.
 Preserve canonical transcript, files, effects and forensic retention; no cross-session retrieval or new
 plaintext secrets. One-Shot Max remains unchanged.

 Qualify all nine profiles for exact U/M/E/A1, active prefix, changed files, large logs, parallel tool groups,
 media, prior-detail recall, archive loss/corruption, interruption, forged replay, security and cache effects.
 Compare warm/cold first follow-up and cumulative later turns; report actual tokens and quality, not
 theoretical savings. Keep optional/default behavior aligned with approved K8 qualification, and retain
 original projection when benefit or safety is unproved.
 [2] pp. 2, 7–8; [4] Tool History Retirement v1.0 pp. 2–7; [6] current compaction source.
 K8 + PCA: authenticated retirement increases usable rolling headroom; PCA never depends on discarding active evidence. See
 p. 22.

Programmable Cognition, Deterministic Control                                                                  DEC 2026 • 06

---

## Original page 7

JACK KERNEL / ENGINEERING WHITEPAPER                                                                               OMNI | v1.3




 07 / PRIORITY 2


 Security: proportionality and real
 authority
   ID / disposition                   Remaining work and acceptance oracle

   S1 • F-20                          Verify primary credentials and secret headers are destination-scoped; no implicit
   IMPLEMENTED / VERIFY               forwarding across origin or auxiliary fallback. Reproduce redirect/fallback and explicit
                                      legitimate routing under intended credentials.

  S2 • F-02                          Shared positive inspection contracts and mixed-operation predicates implemented;
  PARTIAL / OPEN                     MCP bypass removed. Prove actual executor identity, automatic trusted discovery and
                                     path/schema/admission across all five harnesses. Names, prefixes and schemas alone
                                     are not authority.

   S3 • F-13                          Blocked outbound credential proposals recorded with correct direction and owning
   IMPLEMENTED / VERIFY               task; consistently screen decoded structured arguments and preserve DLP, Canary,
                                      privacy and interruption settlement.

   S4 • F-15                          Protect runtime-configured credentials and relocated Pi control configuration through
   IMPLEMENTED / VERIFY               canonical host-owned identities; verify alias, relocation and resource boundaries.

   S5 • F-03                          Preserve host-owned result provenance during Architect projection and repair, without
   IMPLEMENTED / VERIFY               importing untrusted instructions. Validate stage wire and subsequent Coder evidence.

   S6 • F-15                          Verify read/search path parity, exact null sinks, trusted platform HOME and executor
   RECOMMENDED / OPEN                 CWD semantics, restricted roots, Workspace Lock and symlink/reparse/alias handling.

   S7 • F-11                          Instrument integrity seams; consolidate only truly redundant checks with equivalent
   CONDITIONAL                        timing, mutation detection and fail-closed behavior. No arbitrary check-count target.



 Binding Inspector decision rule
 Allow established read-only/research operations and authorized goal/user clarification, including
 independently established safe MCP retrieval. Deny local mutation/plugin install. An ambiguous
 potentially mutating effect is withheld with DENY_AND_CONTINUE; preserve authorized sibling work.
 Existing hard interruption governs genuine high-risk consequences. Do not blanket-ban web/MCP or
 require a bespoke operator contract for every benign retrieval.

 Antigravity reported release of unfamiliar mutation proposals (not execution or file changes). Inspector now
 withholds unknown effects and validates registered contracts; mixed-operation predicates enter Static Policy
 Integrity. Familiar native identities still require trusted executor evidence. Do not label unverified capabilities as
 confirmed mutations.

 [1] pp. 4, 9, 12; [2] pp. 3, 8; [6] _inspector_tool_blocked, registered contracts and admission path.




Programmable Cognition, Deterministic Control                                                                   DEC 2026 • 07

---

## Original page 8

JACK KERNEL / ENGINEERING WHITEPAPER                                                                             OMNI | v1.3




 08 / PRIORITY 3


 Universal mediation and transport
 correctness
   ID / disposition                  Remaining work and acceptance oracle

  U1 • F-01                          Consume K4 context in both APIs and prove final wire preservation of applicable
  REOPEN / VERIFY                    task/environment constraints, not caller cognitive authority. See p. 21.

   U2 • F-02                         Consume S2 trusted contracts; normalize legitimate path/file_path and other actual
   OPEN                              schema variants without accepting arbitrary caller claims. Validate exact native
                                     schema and arguments against actual tool definitions.

   U3 • F-05                         Responses function-call outputs retain exact call IDs, structured image URL/detail/text,
   IMPLEMENTED / VERIFY              output status and evidence screening. Compare canonical versus actual wire payloads;
                                     include mixed media and text.

   U4 • F-06                         Extend K2 canonical ownership across qualified harness formats; preserve genuine
   IMPLEMENTED / VERIFY              adjacent user images, unsupported forms and recoverable evidence. No magic text or
                                     pending ID alone authenticates a new request.

   U5 • F-14                         Private edit origin and reported outcome flags stay in canonical recovery history but
   IMPLEMENTED / VERIFY              are stripped at backend egress. Preserve executor status precedence and reasoning
                                     presentation once only.

   U6 • F-10                         Discover vision and actual loaded context from positive model/server evidence or
   RECOMMENDED / OPEN                validated configuration; separate provider identity from optional metadata; never
                                     invent context capacity.

   U7 • F-16                         Explicit optional-field rejection may permit a safe fallback; do not remove required
   RECOMMENDED /                     controls, misreport thinking OFF or erase successful scoped model-family
   CONDITIONAL                       enhancements.



 Native streaming and lifecycle are separate gates
 Verify streaming/nonstreaming, native reasoning deltas, content and tool argument reconstruction,
 terminal reasons, cancellation, errors, duplicate events, partial/empty generation and recovery under
 actual client semantics. Preserve frozen A1 as an intentional artifact; do not treat it as a frozen-stream
 defect. Reproduce the reported Pi missing reasoning traces against the exact stock version and selected
 model/server: compare direct vs Jack, raw backend event shape vs outgoing SSE, reasoning display flags,
 thinking controls and tool continuation history. Earlier source comparisons did not establish the root
 cause.

 Preserve native tool definitions and behavior; normalize only when technically justified. No global harness
 changes, no implicit direct backend bypass, no second Jack instance as a workaround.
 [2] p. 4; [1] F-01–F-06, F-10, F-14, F-16; [5,6] Pi/Responses commits; [9] recovered Pi streaming history.

 Updated live evidence: Antigravity reported native reasoning/tool-call SSE on both Pi lanes; remaining model
 protocol echoes, actual backend cancellation and stock-harness behavior require qualification. Non-streaming
 disconnect ownership handling now covers Chat Completions and Responses. Runtime fallback diagnostics
 distinguish requested from bound port. [10]




Programmable Cognition, Deterministic Control                                                                 DEC 2026 • 08

---

## Original page 9

JACK KERNEL / ENGINEERING WHITEPAPER                                                                             OMNI | v1.3




 09 / PRIORITY 3 / ADAPTERS


 Five harness families: independent
 closure
 Each independently installed harness is a first-class integration. L0 = inference via authenticated Jack; L1
 = interpreted proposals; L2 = verified execution/admission for covered tools; L3 = verified
 orchestration/lifecycle when supported. Never promote a capability level from a successful answer alone.

   Harness / state             Outstanding qualification and integration

   Pi                          Reproduce reasoning streaming; manual pi vs launcher same installed binary/config/model,
   Established                 session-local provider and context sync; native read/ls/find/grep/edit/write and images,
   reference; verify           error metadata, cache prefixes, malformed arguments and safe siblings. Managed worker
                               rejection settlement under either hook order, readiness/refresh, cancellation,
                               stale/disconnected worker isolation. Actual Linux/macOS live evidence remains incomplete;
                               document Windows console behavior.

   Codex                       Native Responses stream, reasoning display, exact tool-call IDs, structured outputs and
   Bounded CLI                 environment messages; managed read-only MCP for Inspector and Architect; keep stock
   integration; verify         sandbox/approval modes and independent native executor authority. Validate CLI vs
                               Desktop separately where custom provider/tool path is supported; do not claim native
                               Windows child-process termination, or presume apply_patch/update_plan in headless
                               catalogs.

   OpenCode                    Inspect actual installed version, stock provider, tool schemas and execution lifecycle; L0
   Partial schema              then L1/L2/L3 only as established. Qualify read/list/search, mutation and shell distinctions,
   evidence; open              image/web/MCP, Inspector refusal and continuation, Architect/Coder, ACG, native
                               streaming, cancellation and launcher/config.

   JanAI                       Test each interface independently, including web-only catalog, mixed-purpose memory
   CLI and Desktop;            view/search vs mutation, flat canonical MCP names, managed inspection registration,
   open                        native tool/media outcomes and stream reasoning; prove identity, loaded context and
                               actual supported backend controls separately.

   Odysseus / PewDiePie        Establish actual installed version, model interface, native tool/permission contract,
   One harness; open           transport and result shapes; qualify independently of OpenCode/Pi. Bring through same
                               L0–L3 capability rubric, Inspector/Architect/Coder and ACG, streaming, context, security
                               and lifecycle. Do not revive an unrelated sixth target.

 Current launcher source at 3ca28251 supports managed Pi and Codex CLI; OpenCode is discovered but not implemented in
 run_managed_harness. JanAI and Odysseus require actual connection evidence. [6,7,9]




Programmable Cognition, Deterministic Control                                                                 DEC 2026 • 09

---

## Original page 10

JACK KERNEL / ENGINEERING WHITEPAPER                                                                                OMNI | v1.3




 10 / PRIORITY 4


 Agent completion and stage boundaries
   ID / disposition                   Remaining work and acceptance oracle

  A1 • F-03                           Architect non-executing, read-only design. Both prior regression blockers resolved in CI;
  IMPLEMENTED / VERIFY                prove actual managed schema and stage-owned admission. Correct invalid actions
                                      while preserving valid inspection; verify bounded role/duplicate-cycle handoff and
                                      recovery provenance. Architect never answers final task.


  A2 • F-04                           Coder receives exact active task, plan and relevant inspection evidence; verify
  IMPLEMENTED / VERIFY                applicable caller instructions (SCI/K4), independent implementation and verification,
                                      stable prefix across resumes. Exclude Architect-only recovery and native cognition;
                                      preserve independent tool authority.

  A3 • F-02                           Inspector inherits Agentic Flash/Balanced/Thorough. Shared read-only authority
  PARTIAL / OPEN                      implemented; preserve legitimate reads, image/web/MCP, goals and clarification; deny
                                      local mutation/plugin install. Qualify trusted capability discovery, alternatives, textual
                                      deliverables and all five harnesses.

   A4 • F-09                          Exact managed Pi task rejection settles correct dispatched ownership under either
   OPEN                               hook order. No permanent busy state or release of unrelated active runs. Test next
                                      task, disconnect and cancellation using K1 failure semantics.

   A5 • F-14                          Native Pi edit enabled by default. After two consecutive authenticated exact-text
   IMPLEMENTED / VERIFY               failures on same target, guide another authorized method; success resets streak,
                                      distinct targets do not count. Preserve unrelated content and verify. No permanent ban
                                      or security bypass.

   A6 • F-17                          Debugger and Debugger (Deep): report-only diagnosis, durable user-owned report
   RECOMMENDED / OPEN                 storage, scoped follow-up identity, clarification/new-run behavior, privacy and
                                      cancellation. No broad phrase-based triggers; do not revive TAS.

   A7 • F-16                          Deterministic empty-evidence memory only if existing cognitive memory contract and
   CONDITIONAL                        useful task quality remain intact. Never use as pretext to skip required cognition.



 Thinking and memory are not recovery knobs
 Flash Agentic/Inspector Stage 1 thinking OFF and deterministic memory; Balanced ON/OFF; Thorough
 ON/ON. Coder Architect Flash OFF; Balanced/Thorough ON; Coder execution ON, memory OFF for
 Flash/Balanced and ON for Thorough. No X-High changes. Tool-free stages receive evidence, not
 instructions to invoke tools. Preserve compatibility with Coder-Hybrid and per-inference backend identity.
 A different compatible model may perform any authorized stage or continue it at a valid inference boundary;
 the stage contract and authenticated task state remain Jack-owned. Full hybrid routing is not established.
 [1] p. 4; [2] p. 5; [3] v1.4 matrix; [6] current A1/A2 changes.


 SCI stage rule: each executing stage receives its own unchanged stage contract, exact active task and
 applicable external task/environment constraints, with relevant evidence. Retrospective memory remains
 source-only: no original user task as an active instruction, no Architect repair or raw reasoning, no tool
 authority. Coder memory retains exact Coder A1 and executor evidence. One-Shot Max remains memory-free.
 [11; p. 21]




Programmable Cognition, Deterministic Control                                                                    DEC 2026 • 10

---

## Original page 11

JACK KERNEL / ENGINEERING WHITEPAPER                                                                            OMNI | v1.3




 11 / PRIORITY 4 / SHARED SERVICE


 ACG: complete the nine intervention
 domains
 The Universal Jack Kernel Message states actual mode, stage, authority, bound filesystem state and
 projected tool catalog. ACG adds bounded correction at a real failure, not a second agent. Existing
 recovery modules own accounting and enforcement. Observed Codex Inspector goal-update failures fell
 from 33 to 2 (93.9%); task wording differed and the later full backend trace was unavailable. Treat this as
 motivating evidence, not causal or performance proof.

   Domain / status                 Remaining acceptance and action

   1 • Schema/encoding             Malformed JSON/required field/type: withhold only invalid calls; preserve valid siblings
   VERIFY                          and screened inert original data where unambiguous. Report actual schema and safe
                                   correction; legitimate variants consume U2.

   2•                              EISDIR/ENOTDIR/ENOENT, metadata and pagination: use narrow admitted-call reported
   Filesystem/preconditions        errors and real catalog. Do not infer global nonexistence or authority; advance a real
   VERIFY / EXTEND                 cursor only if supported.

   3 • Mutation/native edit        A5 exact two-failure same-target rule; actual native error envelope and independent
   VERIFY                          verification. Codex patch and other tool errors require their own established contract,
                                   not Pi assumption.

  4 • Stage authority              Inspector deny-and-continue, Architect read-only plan/handoff, Coder execution,
  VERIFY                           Debugger report-only, memory tools-off. Prior A1 CI blockers resolved; verify actual
                                   authority and notices distinguish unverified from prohibited effects.

   5 • Security/workspace          Correct authorized workspace-relative paths and known missing executor fields. Never
   VERIFY                          guess shell/CWD, reroute a restricted target, or treat failure recognition as security
                                   permission.

   6 • Workflow                    Exact Codex update_goal no-goal error; do not create a goal merely to mark
   precondition                    completion. Unknown tools/capabilities reported honestly; no invented execution.
   VERIFY

   7 • Environment                 Explicit launcher, command, import and dialect failures. Diagnose actual executor; no
   VERIFY / EXTEND                 unauthorized install/elevation or speculative host-derived rewrites.

   8 • Repetition/empty            Bounded exact action/evidence repetition and empty/reasoning-only generation
   streams                         recovery; preserve accepted effects, avoid re-executing mutations. Distinguish
   VERIFY                          productive repeat/polling from proven stalled cycles.

   9 • Capacity/handoff            Use exact v1.4 messages and existing bounded recovery ceilings; preserve partial
   VERIFY                          work, verified checkpoints and honest incomplete-task handoff. Never manufacture
                                   successful completion.

 [8] ACG v1.1 and owner review; [6] e571e971, 8f2ec65c, 3ca28251; [3] capacity policy.


 Repetition and capacity: multi-call unchanged inspection recovery is implemented; qualify real stalled cycles and
 productive repeats. PCA/BCI use the existing capacity domain, with accurate fallback and no new compulsory
 inference. Exact duplicate host receipt suffixes may be removed; retain useful or ambiguous memory. [10–12]




Programmable Cognition, Deterministic Control                                                                DEC 2026 • 11

---

## Original page 12

JACK KERNEL / ENGINEERING WHITEPAPER                                                                            OMNI | v1.3




 12 / PRIORITY 4 / SHARED SERVICE


 ACG evidence semantics and operational
 gates
  Effective operational intelligence is not raw model intelligence. Jack has deterministic
  information about its own stages, permissions, tool catalog and transactions. It may provide
  precise, timely guidance from those facts, but cannot independently prove the substantive truth
  of arbitrary executor output or the correctness of a model’s engineering choice.


   Observed condition                 Required treatment

   SUCCESS                            Record reported success and retain result. Reset streak only under existing success
                                      rules; not proof of functional correctness.

   FAILED                             Use explicit structured status or narrowly verified versioned error envelope tied to
                                      the admitted pending call. Failure takes precedence over contradictory flags; explain
                                      reported category, not an invented diagnosis.

   UNKNOWN                            Neutral. Preserve uncertainty and evidence; do not replay old guidance, reset failure
                                      streak as success, or classify arbitrary text as failure.

   Pre-execution rejection            No execution evidence. Schema/capability/authority correction uses existing
                                      same-stage checkpoint; retain legitimate siblings and useful non-executed material
                                      if screened.

   Immutable denial /                 Existing withholding or hard interrupt; no alternate spelling/tool to same restricted
   exposure                           target. Shared three-identical-denial threshold and current recovery ceiling remain
                                      unchanged unless governing security requires immediate interruption.

   Exhausted / unsupported            Existing tools-off incomplete handoff when appropriate, preserving host-observed
                                      outcomes and useful work. A missing capability is not a failed model judgment.



 Agent and harness qualification
 Use the actual projected catalog and role, including named selections and tools-off stages. Corrective
 guidance arrives at an existing failure/continuation boundary; it must not change prompts, create an
 extra cognitive pass, enlarge authority, alter canonical tool results or leak restricted targets. In Coder
 mode, Architect-only repair messages must stay out of Coder’s model-facing authority while its plan and
 evidence remain. Verify streaming and nonstreaming paths, parallel result ownership, privacy,
 repeated/unknown outcomes, and stable prefixes.

 Retain ACG cases for each applicable agent and all five harnesses; live obstacle-bearing tasks should
 include empty-directory discovery, directory/file mismatch, exact-text edits, missing workflow
 preconditions, denied writes with safe follow-up, command/interpreter errors and empty streams.
 Measure unnecessary failures, progress, independently verified completion, token/time cost and false
 interventions. No mandatory four-cell ablation or additional supervisory model. Proposed Staged
 Execution remains a reference concept only, not an approved release feature.
 [8] Expanded ACG v1.1 and subsequent corrections: restore Odysseus/PewDiePie, separate reported outcomes from
 independently verified facts, remove unapproved four-cell ablation. [6] shared recovery source.




Programmable Cognition, Deterministic Control                                                                DEC 2026 • 12

---

## Original page 13

JACK KERNEL / ENGINEERING WHITEPAPER                                                                OMNI | v1.3




 13 / PRIORITY 5


 Dynamic Reasoning v1.4: exact
 implementation contract
 X is actual loaded physical context, not catalog capacity. Conventional inference obeys P + R + O ≤ X.
 Qualified extension uses independent R and O ledgers; cumulative computation is not a simultaneous
 attention window. The non-regression criterion X ≤ XY applies to the whole task. No pooled cap, arbitrary
 absolute ceiling, speculative future reserve or automatic compaction.

   Operation                                               Reasoning                  Independent output

   Native X-High / Medium / supported Low                  99% when ON                110%

   Native Off; Agentic/Inspector Flash                     0                          110%

   Agentic/Inspector Balanced/Thorough Stage 1             Adaptive ≤ 99%             110%

   Architect Flash                                         0                          75%

   Architect Balanced/Thorough/One-Shot Max                99%                        75%

   Coder execution, memory-bearing                         Adaptive ≤ 99%             110%

   Coder One-Shot Max execution                            99%                        110%

   Cognitive memory                                        99% when ON; 0 OFF         50%

   Deterministic memory / Debugger intake                  Unchanged                  Unchanged

   Debugger passes 1–5 (provisional)                       115%                       50%

   Debugger final reporter                                 99% when ON                110%

 For adaptive memory-bearing reasoning, B_effective = min(B_R, max(B_X, B_T)), in remaining tokens;
 use fully rendered receiving capacity B_T and protect the conventional path if a nominal cap would
 reduce it. Reasoning never consumes independent output. Genuine new inference after tool return gets
 fresh allowance; duplicate/retry/replay does not. Hybrid uses each stage’s own loaded server X.
 A model change alone never creates a fresh allowance. Preserve consumption and operation identity;
 measure receiving context and qualify controls afresh without treating unlike tokenizer counts as interchangeable.
 If remaining allowance or safe receiving admission cannot be established, retain the task and use a safely
 bounded conventional path where justified, otherwise disclose the actual limitation. Under
 Jack Defaults, Agentic/Inspector/Coder (excluding One-Shot Max)/Debugger enable qualified extension at
 32,000 loaded tokens or above; custom override may test smaller contexts. Native and One-Shot Max
 have no extra minimum. Low is currently disabled in runtime; do not re-enable by implication.

 F1 — Implementation present; seven-gate qualification open
 Verify exact ledgers, independent stops/transition, rendering/tokenization, bounded residence, reasoning OFF,
 continuation identity, actual receiving overflow, within-X non-regression and beyond-X generation. PCA is the
 seventh mandatory gate; BCI verifies effective controls. Preserve existing prompts, projections and security.
 Missing qualification or inadequate rolling headroom uses conventional inference; no invented fields. [3,6,12;
 pp. 22–25]



 New qualification is additive: all v1.4 stage budgets above remain unchanged. The v1.1 contract requires
 identity-bound protected anchoring; legacy six-gate evidence cannot authorize extension.




Programmable Cognition, Deterministic Control                                                     DEC 2026 • 13

---

## Original page 14

JACK KERNEL / ENGINEERING WHITEPAPER                                                                                 OMNI | v1.3




 14 / PRIORITY 5



 One-Shot Max, admission and backend
 inventory
 F2: One-Shot Max is Coder, reasoning Architect ON and Coder ON, 99%/75% and 99%/110%; no
 retrospective memory. Legitimate tool resumes preserve the task; genuine new request begins fresh
 context. Preserve artifacts and forensics. Failure/cancellation must not emit the success notice.
 Implementation exists at 30e2fd8f; qualify actual lifecycle and PCA where extended generation is enabled.

   Exact Jack Kernel message                                              Only emit when

   Jack Kernel Message: Max Output Tokens                                 Actual generation limit prevents natural
                                                                          completion; retain partial work.

   Jack Kernel Message: Compaction Required                               Actual receiving request exceeds capacity;
                                                                          removing eligible retained output would make it fit.

   Jack Kernel Message: Max Context Tokens                                Required non-output context independently
                                                                          exceeds receiving capacity.

   Jack Kernel Message: Task is complete. Memory is                       Successful One-Shot Max completion and cognitive
   erased. Please provide a new task.                                     retirement only.


 Backend qualification inventory (15 investigated families)

   Engineering disposition                      Servers / remaining gate

   Reference + direct derivatives               llama.cpp first; LocalAI, Jan.ai, TextGen (llama-server loader) independently
                                                verify controls, forwarding, accounting and independent output.

   Partial / high-priority                      LM Studio: public full-prompt anchoring unestablished. Ollama: numerical
   investigation                                reasoning cap unestablished. KoboldCpp: full-prompt retention
                                                unestablished.

   Engine integration / conventional            TensorRT-LLM, MLX-LM, vLLM, SGLang: conditional cache/sequence
   fallback                                     mechanisms; no full-stack qualification.

   Conventional fallback                        TGI, TabbyAPI/ExLlama, Strata, Basalt: logical ceilings or clipping. Verify
                                                Strata automatic answer reservation and Basalt effective slot capacity.


 64K remains the recommended live qualification capacity, not an activation minimum. Match
 hardware/model/transport; require all seven gates, actual slot capacity, effective retention and bounded
 residence, independent stops and receiving admission. Detailed inventory pp. 24–25. No server is presumed
 fully qualified.

 [3,12] JanAI harness and Jan.ai inference server are distinct surfaces. Backend features do not transfer across interfaces or
 builds.




Programmable Cognition, Deterministic Control                                                                     DEC 2026 • 14

---

## Original page 15

JACK KERNEL / ENGINEERING WHITEPAPER                                                                              OMNI | v1.3




 15 / PRIORITY 5 / MAINTENANCE


 Retirement, deployment and measured
 efficiency
   Work item                         Disposition and completion rule

   F3 • F-08/F-12                    Trace active reachability, selectors, security and shared dependencies of Ultra,
   RECOMMENDED / OPEN                TAS/Deep Reasoning and Deep Research as scheduled retirement paths. Remove
                                     only proven obsolete code; if any mode remains supported, explicitly resolve its
                                     active contract. Do not repair retired heuristic or forced-tool behavior merely for
                                     tests.

   F4 • F-19                         Retire Translated, obsolete Stage-2 branches and diagnostics; preserve shared
   RECOMMENDED / OPEN                working-memory, recovery and security infrastructure. Align launchers/docs. When
                                     removing a mode, migrate saved selectors safely: translated, deep-research,
                                     deep-reasoning, ultra, _load_cli_config(). No unrelated config or credential changes;
                                     request valid selection if equivalence is not established.

   Maintenance lineage               Check milestone tag publication/target, fresh-clone Main smoke, deployed revision
   VERIFY                            and access to raw prior qualification artifacts. Rationalized tests replace the historical
                                     105-failure debt count; audit residual regressions rather than resuscitating obsolete
                                     fixtures. Keep Main stable.

   Launcher and deployment           Harness Launcher, separately installed binaries, Agents folder/plural documentation,
   OPEN                              session-local settings, no global mutations, separate PowerShell console on Windows.
                                     Verify manual vs managed version/config parity, runtime/lane identity, selected
                                     backend/port, context synchronization, graceful exit and independent launch. No
                                     duplicate runtime for the same requested session.

   Shared backend admission          Earlier roadmap deferred global multi-runtime shared backend admission, fairness,
   DEFERRED / VERIFY                 cancellation, crash recovery and isolation. Not a prerequisite for single-runtime
                                     connector completion; do not claim process-local concurrency limit is global or use a
                                     second instance as a workaround.

   Performance                       Reproduce the prior single-instance throughput discrepancy under matched fragment
   CONDITIONAL                       size, model/server, security, polling, archive, concurrency and affinity. Distinguish
                                     tokens from fragments; profile kernel vs backend delays, lock/IO/hash costs. Only
                                     optimize measured waste. No stale integrity verdict or weakened checkpoints.



 Documentation and qualification debt
 Update current README, Agents and Harness Launcher documentation, actual capability matrix,
 supported/disabled mode selectors, setup examples and known limitations. Preserve Debugger evidence;
 avoid reintroducing stale test tables. No target test count: reuse representative deterministic coverage
 and add focused cases only for actual gaps. Prior Linux/macOS and skipped Audit 4 gates need explicit
 disposition.
 [1,2] retirement and measurement rules; [7] Dec. 3 roadmap M1–M6; [9] earlier accepted launcher and cleanup decisions.




Programmable Cognition, Deterministic Control                                                                  DEC 2026 • 15

---

## Original page 16

JACK KERNEL / ENGINEERING WHITEPAPER                                                                                   OMNI | v1.3




 16 / AUDIT REGISTER


 F-01 through F-10: mandatory
 disposition ledger
 This is an evidence-based provisional register, not an independent re-audit. Each row must acquire a final
 disposition, exact source/test anchors, positive/negative controls, owner and rollback point. Findings
 F-01–F-10 were reported High; the auditor’s source SHA was not supplied.

   Finding / linked work                      Current position and remaining evidence

   F-01 Caller system/developer               REOPEN / VERIFY: 271437b4; secondary system is collected but may be omitted
   loss                                       by stage builder after compaction. End-to-end wire SCI in both APIs, preserve
   K4/U1                                      provenance and stage isolation.

   F-02 Pi tool schema bias                   PARTIAL / OPEN: shared positive contracts and mixed predicates; unknown MCP
   S2/U2/A3                                   bypass removed. Prove actual executor identity, all five catalogs, safe siblings,
                                              schema/admission and discovery.

   F-03 Architect projection                  IMPLEMENTED / VERIFY: prior CI blockers resolved at c41e4d7e. Prove recovery
   S5/A1                                      provenance, managed schema and actual stage wire isolation.

   F-04 Coder order/cache                     IMPLEMENTED / VERIFY: ordered exact task/plan/evidence; exclude
   A2                                         Architect-only repair. Verify SCI (K4), cache and continuation non-regression.

   F-05 Responses images                      IMPLEMENTED: c7b13b8d; verify nested URLs/detail, exact call IDs and mixed
   U3                                         text/media at actual backend, not flattened empty outputs.

   F-06 Split image ownership                 IMPLEMENTED: 798fdfc9, 9149cbd1; verify true new requests vs tool
   K2/U4                                      attachment continuation across clients; remove retired Deep
                                              Reasoning-specific reachability safely.

   F-07 False success                         IMPLEMENTED / VERIFY: failure framing and non-stream disconnect watcher.
   K1/A4                                      Prove actual upstream cancellation, frozen work and worker settlement.

   F-08 Ultra recovery                        RETIRE / VERIFY: trace whether active or disabled; dependency-safe
   F3                                         retirement and config migration, otherwise resolve active supported recovery.

   F-09 Managed input deadlock                OPEN: reproduce both hook orders, exact task settlement, unrelated active
   A4                                         ownership, next worker operation.

   F-10 Vision/context discovery              VERIFY: positive capability evidence, loaded X vs advertised model limit,
   U6                                         optional metadata separation; no speculative capability enablement.

 [1] audit register pp. 7–8; [2] build order; [5,6] branch history and current CI. No row is closed solely on source commit
 evidence.




Programmable Cognition, Deterministic Control                                                                      DEC 2026 • 16

---

## Original page 17

JACK KERNEL / ENGINEERING WHITEPAPER                                                                              OMNI | v1.3




 17 / AUDIT REGISTER


 F-11 through F-20: complete remaining
 dispositions
   Finding / linked work                      Current position and remaining evidence

   F-11 Security hot-path overhead            CONDITIONAL: measure real boundary counts, I/O, HMAC/hash, concurrency
   (High)                                     and streaming. Earlier CPU work accepted; no arbitrary reduction target, no
   K6/S7                                      stale-verdict optimization.

   F-12 TAS forced verification               RETIRE / VERIFY: trace shared dependencies, remove obsolete TAS/Deep
   (High)                                     Reasoning selectors and forced verification behavior safely; no repair of
   F3                                         retired heuristics.

   F-13 Ledger/escaped evidence               IMPLEMENTED: c3d95847; verify outbound interception direction, caller
   (Medium)                                   attribution, decoded payload screening, privacy and exact settlement.
   S3

   F-14 Pi edit/metadata (Medium)             IMPLEMENTED: 9a53ee3c and shared recovery; verify exact two admitted
   U5/A5                                      failures on same target, success reset, egress metadata stripping and native
                                              edit default.

   F-15 Path proportionality                  PARTIAL: 1c78aa4f seals runtime Pi credential config; verify exact null sinks,
   (Medium)                                   read/search parity, HOME/executor provenance, canonical resources and
   S4/S6                                      deny/allow equivalence.

   F-16 Backend assumptions                   VERIFY / CONDITIONAL: explicit optional rejection, truthful thinking OFF, scoped
   (Medium)                                   controls and memory. BCI: detect conflicting automatic transitions, including
   U7/A7                                      Strata answer_room. Preserve useful adaptation.

   F-17 Debugger lifecycle                    RECOMMENDED / OPEN: durable report storage, follow-up identity, clarification
   (Medium)                                   and new-run semantics, privacy and both Debugger variants.
   A6

   F-18 Budget retries/admission              IMPLEMENTED / VERIFY: v1.4 accounting; exact admission, retry identity, seven
   (Medium)                                   gates including PCA, independent stops and conventional non-regression. See
   K3/F1                                      pp. 22–25.

   F-19 Obsolete branches (Low)               OPEN: inventory reachability, active enhancements vs obsolete paths,
   K5/F4                                      diagnostics measurement, persisted selector migration, current launch/docs
                                              alignment.

   F-20 Auxiliary                             S1 IMPLEMENTED: 310fc399; verify origin-isolated routing. K7 CONDITIONAL:
   credentials/language loops                 language-independent signals only with demonstrated false-interruption
   (Observation)                              safety. Original observation not proven exposure.
   S1/K7

 Original audit severity distribution: 12 High, 6 Medium, 1 Low, 1 Observation, zero Critical. No
 unsupported escalation of a static finding to a verified exposure; credible security exposure receives
 immediate containment.
 [1] pp. 7–9; [2] pp. 2–8; [5,6] current branch evidence.




Programmable Cognition, Deterministic Control                                                                  DEC 2026 • 17

---

## Original page 18

JACK KERNEL / ENGINEERING WHITEPAPER                                                                            OMNI | v1.3




 18 / EXECUTION ORDER


 Consolidated batches and release gate
   Batch                             Exit criteria

   0 • Mandatory P0                  Pin exact successor to c41e4d7e; retain green rollback. Execute R01–R13 (pp. 26–33)
   Baseline / blockers               before unrelated work; security containment first. Rebind deterministic and live
                                     evidence.


   1 • Kernel + security             K1–K8/S1–S7: ownership, SCI/K4 and real security first. K8 eligibility preserved;
                                     independent of PCA implementation. Conditional optimization only on evidence;
                                     contain credible exposures.

   2 • Universal / five              U1–U7. Establish real connection capabilities independently, all target catalogs,
   harnesses                         native Pi reasoning and streaming, Responses media/outcome continuity and actual
                                     path authority. Resolve session-local launcher and execution lifecycle limits.

   3 • Agents + ACG                  A1–A7 and nine ACG domains; shared guarded inspection and stage-local guidance;
                                     preserve cognitive topology and role authority. Complete Inspector, Architect/Coder,
                                     Debugger and Pi worker/edit recovery.

   4 • Features / cleanup            F1–F4: seven gates, PCA/BCI, llama.cpp reference then actual transport qualification,
                                     One-Shot Max, conventional fallback; dependency-proven retirement and safe
                                     migration/docs.

   5 • Combined qualification        Freeze one exact SHA, run deterministic tests and independently verified live
                                     workloads across target harnesses and actual backend capabilities; compare
                                     performance/durability and close every audit finding. Obtain explicit merge
                                     authorization.



 Combined acceptance — mandatory
 All deterministic authority, identity, credential isolation, tamper and provenance gates; natural success
 vs error/cancel, tool ownership and valid sibling work; actual native streaming and multimodal
 preservation; read-only Inspector and Architect plus independent Coder; worker settlement and edit
 recovery; Dynamic Reasoning and One-Shot Max contracts; K8 if adopted; accurate capability and
 limitation matrix; no unresolved verified mandatory defect. Preserve StreamingIRQ, Canary,
 Consequence Gate, Authority Ledger, Credential Isolation/DLP, Source Drift Guard, Runtime Code
 Integrity, Static/Dynamic Policy Integrity and Diagnostic Privacy.

 Use Ling for fast/weak checks and Athena for difficult work, six-way concurrency where supported and
 appropriate; measure deterministic Jack behavior, not stochastic equality. Matched direct-vs-Jack and
 baseline-vs-candidate tasks measure artifact correctness, useful evidence, unnecessary failures, total
 time/cost, TTFT, CPU, cache, jitter, memory and concurrency. No arbitrary benchmark thresholds before
 measurement. Document skipped/unavailable environments; a demonstrated external limitation is not a
 passed capability.
 [1,2,3,4,7,8] Combined qualification replaces redundant programs. Dependency edges: S2→U2/A3; S5→A1; U5→A5; K1→A4;
 K2→U4; K4→U1.


 Additional dependencies: K4/SCI → U1/A2 → receiving-wire proof; F1/PCA and BCI → extended-generation admission;
 K8 → larger rolling band where evidence retirement qualifies (not a PCA prerequisite). Combined closure includes pp.
 20–25 and all original work IDs.

 P0 is the mandatory first corrective program; batches 1–5 retain all original obligations.


Programmable Cognition, Deterministic Control                                                                DEC 2026 • 18

---

## Original page 19

JACK KERNEL / ENGINEERING WHITEPAPER                                                                                 OMNI | v1.3




 19 / CLOSURE RECORD


 Evidence, scope and source register
 Required closure record for each work item
 Record ID, mandatory/recommended/conditional disposition, governing requirement, exact candidate
 SHA, affected source anchors, reproduced behavior, patch, positive and negative controls, deterministic
 and live outcomes separately, retained evidence/quality and rollback point. Preserve raw artifacts and
 declare unsupported surfaces. An external limitation may be accepted only after the corresponding Jack
 implementation is complete, conventional and other release gates pass, and explicit authorization is
 obtained. Never silently convert an open mandatory requirement into a deferral.

 Sources and precedence
   Ref       Source / use

   [1]       Jack Kernel Architectural Resilience and Completion Program v1.3, Dec. 11, 2026, 12 pp. Governing
             architecture, F-01–F-20 and closure.

   [2]       Jack Kernel Build Order and Release Closure v1.2, Dec. 11, 2026, 8 pp. Binding sequence, work IDs, K8, S2
             and migration/backend gates.

   [3]       Dynamic Reasoning and Synthetic Tokens v1.4, Dec. 2026, 14 pp. Authoritative budgets, stage contracts,
             four messages and backend inventory.

   [4]       Jack Tool History Retirement Whitepaper v1.0, Dec. 9, 2026, 8 pp. Earlier research proposal; K8 decision in
             [2] supersedes profile-scope conflict.

   [5]       GitHu GitHub PR #188; CI run 49060376038 and six specialized workflows at c41e4d7e (Dec. 13, 2026).

   [6]       Curre Source: historical 3ca28251; pinned c41e4d7e, kernel/launcher/recovery and Dynamic Reasoning
             histor probes. Corrective commits on p. 20.

   [7]       Jack Kernel: Completed Work and Remaining Work (Dec. 2); The New Main Baseline and Remaining Work
             (Dec. 3). Earlier roadmap, adapter L0–L3, maintenance and performance debt.

   [8]       Adaptive Corrective Guidance v1.1 (expanded), Dec. 12, 2026, plus review in Work3 and pasted transcript
             dated 08:10:49. Operational domains, observed comparison and owner-review corrections.

   [9]       Recovered Align Pi Streaming Work / Work2 / Work3 and Align Inspector Context records, Dec. 8–12; current
             user scope correction: Odysseus = PewDiePie.

 Limitations: exact independent-auditor source SHA and complete raw local transcripts were not available; prior documents
 and recovered history provide leads, not fresh local proof. Remote status is time-specific. No repository or local Windows state
 was changed by preparation of this paper. Live Ling/Athena, actual stock harness versions, backend capabilities and any
 uncommitted local changes require direct qualification.

 [10] Antigravity qualification and authority investigation, Dec. 12–13; supplied transcripts Pasted
 text(20261213-020620).txt and Pasted markdown(20261213-022425).md. Reported local findings, not fresh execution.
 [11] Source review at c41e4d7e: _coder_project_executor_request, build_stage_system_prompt,
 compact_incoming_history, and direct backend regression; SCI finding requires full route reproduction.
 [12] Third-party backend audit, Dec. 13, Pasted text(20261213-175553).txt, plus reviewed upstream retention controls.
 Detailed source anchors and uncertainties on pp. 24–25. These additions govern qualification, not a claim of live support.




Programmable Cognition, Deterministic Control                                                                     DEC 2026 • 19

---

## Original page 20

JACK KERNEL / ENGINEERING WHITEPAPER                                                                                OMNI | v1.3




 20 / CORRECTIVE EVIDENCE / B0



 Corrective batch: implemented, not yet
 live-qualified
 Antigravity reported a 12-session Pi campaign (six Inspector and six Coder) on earlier candidates. All 72
 Inspector fixture hashes were unchanged; one inspection session repeated two reads for roughly 295
 turns and was manually terminated. Two unfamiliar mutation proposals were actually released in later
 probes, but no executor mutation was established. A timed-out non-stream request remained active.
 Separate runtime archives lacked reliable attribution. These findings are reported evidence, not a current
 exploit or new live result.

   Work / source anchor                         Binding remaining acceptance

   K1 • cancellation                            Watch HTTP disconnect on both APIs; verify queued and active inference
   110bf9ff / b5067bed / 81d46536               actually stops, slots settle, checkpoints survive and siblings unaffected. No
                                                native child-process claim.

   S2/U2/A1/A3 • authority                      Shared positive contracts; research and mixed read predicates, no
   5cebd0a3 / 6fbe806a / 4ddad073 /             unconditional MCP exemption, integrity measurement. Challenge
   480a10fe / 68cccb68                          read-name/schema spoof, unfamiliar mutation, MCP and safe siblings.
                                                Automatic trusted discovery remains open.

   K7 • stalled inspection                      Completed repeated multi-call cycle recovery; prove bounded same-stage
   3f17cb5f                                     guidance and completion; preserve changed results, independent
                                                verification, pagination and productive polling.

   K2/S5 • ownership                            Runtime/lane SQLite and archive attribution; no cross-owner active
   e308188b / b3178861                          progression; authenticated completed-turn continuity after restart. Verify
                                                storage migration and retained evidence.

   A2/A7 • memory presentation                  Exact duplicate receipt suffix handling and redundant Stage-2 header
   28438287 / 76b1f525                          removal; preserve useful/ambiguous memory and frozen A1. Inspect raw
                                                JSONL for remaining protocol echoes, not arbitrary text filters.

   U6/launcher • managed MCP                    Reuse explicit locked workspace or launcher selection; no inferred CWD
   c22217d8 / 345ab7ba                          authority. Verify managed MCP with lock on/off, actual endpoint and adapter
                                                catalogs.


 Qualification closure
 At the same exact candidate, repeat original failures, six-way concurrency per existing lane where supported,
 and independently verified effects. Use Ling for fast tests, Athena for hard tasks; do not grade stochastic
 wording. Source-level fixes and 1,254 green regression tests do not establish actual backend termination, real
 executor identity or universal harness coverage.

 [10] Supplied Antigravity reports; [5,6] pinned candidate and corrective commits. Local trace and actual adapter evidence
 remain required.




Programmable Cognition, Deterministic Control                                                                    DEC 2026 • 20

---

## Original page 21

JACK KERNEL / ENGINEERING WHITEPAPER                                                                             OMNI | v1.3




 21 / K4 / U1 / A2



 Stage Context Integrity (SCI)
 Binding contract. Every task-executing stage receives the exact authenticated active request,
 applicable stage instructions, relevant caller task/environment constraints with provenance, and
 necessary authenticated evidence. Stage-only roles and corrective notices do not acquire authority in
 another stage. Preserve native role topology and model judgment; never use SCI to broaden tool
 authority.

   Stage                                 Required receiving projection

   Native / Agentic / Inspector          Original active task; applicable native or stage system contract; caller
                                         task/environment constraints consistent with stage and security. Actual
                                         advertised capability catalog.

   Architect                             Exact active request as design source data, own read-only instructions, relevant
                                         task/environment context and authenticated inspection evidence; no
                                         final-answer or mutation authority.

   Coder / One-Shot Max                  Exact original active U, Coder system instructions, Architect plan as fallible data
   execution                             and relevant inspection evidence. Independently verify; do not import
                                         Architect-only repair messages or retired R1.

   Retrospective memory                  Keep existing source-only isolation. Agentic/Inspector consume chronological
                                         R1/evidence, not active U or frozen A1; Coder memory includes exact Coder A1
                                         and executor evidence, not Architect raw cognition/plan. Flash deterministic
                                         path unchanged.

   Debugger / hybrid /                   Preserve applicable stage contract and owned task/evidence. Record the actual
   continuation                          backend identity per inference for provenance and capability/accounting, not
                                         continuation authority. No reintroduction of completed stages’ instructions,
                                         fabricated task or caller authority.


 Reopened F-01: credible source-level integration defect
 At c41e4d7e, merged_secondary_system_prompt collects caller system/developer records; normal
 compact_incoming_history removes them from history. build_stage_system_prompt returns only
 profile.prompt for Agentic native pass 1. The direct-backend test includes raw system messages and
 therefore does not prove actual route delivery. _coder_project_executor_request independently preserves
 and positions the original active U. Task loss is not established at handoff; applicable caller context omission
 is a credible path requiring full-route reproduction and correction.

 Acceptance oracle
 Capture actual backend-bound messages for both APIs, streaming/nonstreaming, initial and tool-resume
 requests, One-Shot and hybrid routes, mixed text/images and long prior history. Verify exact active U, stage
 prompt, caller attribution/order and legitimate environment constraints; negative controls for role override,
 missing/ambiguous task, spoofed evidence, memory-stage leakage and stable prefix. Do not change X-High or
 expand agent prompts merely to satisfy fixtures.

 [11] Source at c41e4d7e: jack_kernel.py around 7155, 7586, 8294, 11094, 11809, 16082 and 17048;
 tests/test_agentic_coder_planner_executor.py around 802–859.




Programmable Cognition, Deterministic Control                                                                 DEC 2026 • 21

---

## Original page 22

JACK KERNEL / ENGINEERING WHITEPAPER                                                                               OMNI | v1.3




 22 / F1 / K8



 Protected Context Anchoring (PCA)
 Binding seventh gate. Extended generation requires verified retention of applicable stage instructions,
 active task and admitted working evidence throughout the inference. Prefer retention of the complete
 admitted prompt; equivalent demonstrably safe mechanisms are permitted. No reordering of
 authenticated history, silent prompt eviction, arbitrary truncation or new mandatory summarization to
 manufacture capacity.


      P • protected admitted prompt                                     W • rolling cognition                              H


 W = X − P − H; P + R + O ≤ L where X is effective loaded physical capacity (including per-slot allocation),
 P exact fully rendered input, H backend-required reservation, W usable rolling band, L verified logical
 sequence limit where finite. Conventional inference remains P + R + O ≤ X subject to real backend
 reservations. Independent R/O ledgers and the v1.4 matrix are unchanged.

   Receiving condition                      Required behavior

   P fits; sufficient rolling               Enable extension only when all seven requirements are qualified for this actual
   headroom                                 identity and effective retention is established for this request. Prefer n_keep =
                                            −1 or exact equivalent where supported; check BOS/rendering and effective
                                            clamp.

   P fits; W inadequate or unknown          Use conventional inference and existing admission/limits. Do not evict U or
                                            invent a minimum global percentage. Establish minimum band from actual
                                            backend semantics, model/config and measured residence.

   P exceeds receiving capacity             Use existing precise Compaction Required / Max Context Tokens conditions,
                                            not a rolling workaround. Preserve exact task and valid checkpoint. No
                                            arbitrary truncation.

   Tool resume or stage transition          Re-render and re-admit actual receiving prompt, including applicable
                                            instructions, plan and active evidence; verify new P/retention. Retry/replay
                                            cannot renew allowance.

   K8 authenticated retirement              Only eligible completed-turn evidence may retire between genuine turns;
                                            exact U/M/E/A1 and secure recoverability remain mandatory. Reduces P,
                                            enlarges W; not prerequisite for PCA.


 Qualification identity and fail-safe
 Add protected_context_anchoring: bool = False to BackendQualification and missing(). Bind evidence to exact
 server build, interface, model architecture/template/tokenizer, loaded slot context, cache/shift configuration
 and retention semantics. Existing six-gate records never authorize extension. No qualification inheritance
 between engines or transports. If any required behavior is unestablished, use conventional inference with
 truthful status. Do not assume cache reuse merely from unchanged messages.

 [3,12] Reference implementation: llama.cpp n_keep / --keep and context shift. Source clamps retained prefix to available slot
 capacity (e.g., n_ctx − 4 in examined implementation); qualify actual build, not hardcode that reservation universally.




Programmable Cognition, Deterministic Control                                                                   DEC 2026 • 22

---

## Original page 23

JACK KERNEL / ENGINEERING WHITEPAPER                                                                                OMNI | v1.3




 23 / F1 / QUALIFICATION



 Backend Cognitive Integrity (BCI) and
 seven gates
 BCI is an acceptance requirement within existing F1 budget, accounting and transition controls, not an
 eighth gate or separate agent. A server must not silently apply incompatible reasoning caps, inject
 unreported transitions or clip output while Jack claims the selected policy was honored. Conventional
 fallback must also report actual behavior accurately.

   BackendQualification gate                    Acceptance evidence

   native_rolling                               Actual physical shift and bounded residence; generation beyond X without
                                                hidden prompt loss.

   per_request_reasoning                        Verified numerical per-request R control (not effort hint); thinking OFF
                                                truthful.

   reasoning_transition                         Correct transition from native reasoning to answer, including exhausted
                                                budget and natural completion.

   independent_output                           Independent O stop, not combined max_tokens = R + O. Verify exact
                                                boundary, no visible or upstream overshoot, cancellation and backend
                                                settlement.

   exact_token_accounting                       Exact rendered input, tokenizer and actual channel token records; account
                                                for BOS/template, tools/media, reservations and speculative decode.

   receiving_admission                          Exact receiving capacity and overflow semantics; no silent truncation,
                                                clipping or retry renewal.

   protected_context_anchoring                  Effective retained region covers admitted required context throughout
                                                physical shifts; multi-turn current U and stage instructions demonstrably
                                                retained.


 Required live controls
 Use fresh independent system and final-user nonces after multi-turn filler, plus active plan/evidence markers
 where applicable. Request bounded generation that crosses physical capacity; record actual shift telemetry,
 retained token range, prompt/render counts, slot size and logical limit. Check exact post-shift recall and repeat
 with perturbed nonces. Include pre-shift recall and unprotected negative controls; detect nonce leakage into
 recent generated tail. Recall alone is not deterministic proof of retention or eviction; absence of sufficient
 evidence leaves the gate unqualified.

 Test independent output on early/natural R completion and forced transition, fragmented/multi-token SSE,
 speculative decoding, tools and cancellation; host-side enforcement is acceptable only with exact
 channel/token accounting and actual upstream settlement. Verify Strata answer_room and any
 backend-inserted transitions against the selected policy. Record raw events, effective controls and
 positive/negative outcomes. Keep within-X non-regression and beyond-X quality separate from stochastic
 recall.

 [3,12] Existing probes: jack_dynamic_reasoning.py; jack_kernel.py _qualify_rolling_cli; scripts/qualify_dynamic_reasoning.py
 and qualify_lmstudio_sdk.mjs. Current six-field probe is insufficient. No backend fully qualified.




Programmable Cognition, Deterministic Control                                                                    DEC 2026 • 23

---

## Original page 24

JACK KERNEL / ENGINEERING WHITEPAPER                                                                              OMNI | v1.3




 24 / F1 / BACKENDS 1 OF 2



 Backend inventory: reference and partial
 candidates
 Source-level mechanisms and auditor reports establish investigation priorities, not actual runtime
 qualification. All seven gates apply to exact build/model/cache/transport; conventional operation is the
 fallback. Start with native llama.cpp while investigating LM Studio locally. Independent O remains a shared
 blocker for the reference and derivatives.

   Family / status                    Mechanism, limits and next proof

   llama.cpp                          n_keep = −1 or exact prefix, --context-shift; /apply-template + /tokenize; numerical
   REFERENCE CANDIDATE                reasoning budget and transition in sufficiently recent builds (auditor cites b9982+).
                                      max_tokens/n_predict is combined R+O; qualify native independent O or exact
                                      streaming enforcement, including speculation and effective slot retention clamp.

   LocalAI                            llama.cpp backend forwards n_keep; context_shift/options. Per-request n_keep can
   DIRECT DERIVATIVE                  override launch --keep. Verify exact API forwarding, renderer/tokenizer, numerical
                                      R/transition and independent O; other engines separate.

   Jan.ai                             GUI Keep First N Tokens / --keep, −1 entire prompt on llama.cpp; auditor cites
   DIRECT DERIVATIVE                  v0.8.5+ / b11146. Verify local HTTP passthrough, exact R, accounting and O. MLX
                                      separate; JanAI harness separate.

   TextGen                            llama-server loader and extra flags for context-shift/keep; actual bundled build and
   DIRECT DERIVATIVE                  HTTP passthrough matter. Do not assume experimental streaming-llm or other
                                      loaders meet PCA. Verify all seven gates.

   LM Studio                          SDK contextOverflowPolicy rollingWindow, truncateMiddle, stopAtLimit. Internal
   PARTIAL / PRIORITY                 n_keep observed; full-prompt public knob unestablished. Middle truncation protects
                                      first user, not necessarily active U. Inspect native logs for n_ctx, n_keep, admitted
                                      tokens, shifts. Qualify llama.cpp, MLX and any additional runtime separately.

   Ollama                             Native /api/chat options.num_keep, shift/truncate controls reported. Test actual
   PARTIAL                            native runner retention and silent truncation avoidance. think/effort hints do not
                                      establish numerical R cap; Windows shift reports require exact-build reproduction.
                                      OpenAI endpoint separate.

   KoboldCpp                          ContextShift and reported thinking_budget_tokens support. Full-prompt retention
   PARTIAL                            through OpenAI transport unestablished; native memory field is not proof. Hybrid/VL
                                      architecture may disable shift. Qualify actual model/build and native vs compatible
                                      API.


 Evidence anchors and limitations
 Upstream source/documentation: github.com/ggml-org/llama.cpp (server README and context-shift source);
 github.com/mudler/LocalAI (llama-cpp backend); jan.ai/docs (engine settings);
 github.com/oobabooga/text-generation-webui (llama-server loader); lmstudio.ai/docs (SDK overflow policy);
 github.com/ollama/ollama (prompt and runner code); github.com/LostRuins/koboldcpp (ContextShift). Auditor-specific
 build/issue assertions require exact installed readback. [12]




Programmable Cognition, Deterministic Control                                                                  DEC 2026 • 24

---

## Original page 25

JACK KERNEL / ENGINEERING WHITEPAPER                                                                                OMNI | v1.3




 25 / F1 / BACKENDS 2 OF 2



 Backend inventory: conditional and
 conventional
   Family / status                    Mechanism, limits and next proof

   TensorRT-LLM                       Cyclic cache max_attention_window_size, sink_token_length and max_seq_len;
   CONDITIONAL                        retention may be fixed at session/model initialization rather than varying P per HTTP
                                      request. Verify logical extension, exact numerical R and O; no inheritance.

   MLX-LM                             RotatingKVCache(max_size, keep) primitive; standard keep=4; server/full-prompt
   CONDITIONAL                        configuration and batched prefix retention unestablished. Auditor flags quantized
                                      cache restrictions and long-decode issues. Qualify actual single/batched/cache
                                      configuration.

   vLLM                               PagedAttention, prefix caching and sliding/hybrid KV are not proof of retained active
   CONVENTIONAL                       U. max_model_len logical request ceiling; no qualified extended rolling contract.

   SGLang                             Radix/prefix/session cache reuse and sliding-window/hybrid mechanisms do not
   CONVENTIONAL                       establish dynamic per-request full-prompt pinning beyond context_length.

   Hugging Face TGI                   max_total_tokens combined prompt and generation ceiling. Retain normal receiving
   CONVENTIONAL                       and independent-control disclosure.

   TabbyAPI / ExLlama                 max_seq_len / cache_size govern native long contexts, not demonstrated rolling
   CONVENTIONAL                       extension. Distinguish V2/V3 and exact loader.

   Strata                             fit_max_tokens clips or rejects excess. Auditor reports reasoning_budget_tokens and
   CONVENTIONAL / BCI                 answer_room default enabled; automatic answer reservation/transition behavior is
                                      conditional, not universal 75%. Verify/disable conflicting controls where supported;
                                      do not misreport selected reasoning policy.

   Basalt                             Elastic KV/host memory up to configured max-context does not prove rolling beyond
   CONVENTIONAL                       it. Auditor reports parallel slot partitioning unless slot-full-context; establish actual
                                      effective X and model/hardware constraints.


 Build and qualification sequence
 SCI/K4 wire repair first; implement PCA seventh gate and safe admission. Establish native llama.cpp reference
 while investigating LM Studio retention. Complete independent output enforcement, then independently qualify
 LocalAI, Jan.ai and TextGen. Investigate remaining partial/conditional engines without weakening the seven
 gates. K8 retains its kernel work-register placement and can qualify independently. Conventional compatibility
 remains available for all supported backends.

 Source anchors: github.com/NVIDIA/TensorRT-LLM; github.com/ml-explore/mlx-lm (cache/server); docs.vllm.ai;
 docs.sglang.ai; huggingface.co/docs/text-generation-inference; github.com/theroyallab/tabbyAPI;
 github.com/Niko1221/Strata; github.com/jesdga95/basalt. [12] Auditor’s exact version and issue assertions are leads, not
 live proof. No backend, model architecture or transport is permanently excluded by this inventory.



 Priority precedence: the new P0 corrective program (pp. 26–33) governs immediate work. The seven
 backend gates and original SCI/PCA/BCI dependencies are unchanged.




Programmable Cognition, Deterministic Control                                                                   DEC 2026 • 25

---

## Original page 26

JACK KERNEL / ENGINEERING WHITEPAPER                                                                   OMNI | v1.3




 26 / PRIORITY 0 / BINDING DIRECTIVE



 Architectural resilience and proportional
 enforcement
 Owner directive, December 13, 2026: all discoveries beginning with unavailable vision are the utmost
 corrective priority. Treat the repeated pattern as a major kernel resilience failure, not optional
 compatibility polish. This program is part of Omni, not a separate architecture.

 P0 — Mandatory release-blocking work
 Immediately pin the current experimental SHA and retain the green rollback baseline. Investigate and correct
 R01–R12 plus the system-wide sweep R13. Reopen mapped work IDs even where earlier status was
 IMPLEMENTED, RECOMMENDED or CONDITIONAL. Do not start unrelated feature expansion while this program
 remains open. Genuine security containment is immediate; otherwise sequence prerequisites inside P0 in
 Kernel → Security → Universal mediation → Agents → Features order. All original obligations remain binding;
 SCI, PCA, BCI and the v1.4 budget matrix are unchanged.

 Foundational rules — the Jack Building Philosophy governs
 1. Fail closed on authority, not automatically on cognition. Security decisions remain deterministic.
 Deny unauthorized effects and preserve safe siblings, unless containment requires a broader stop. Never
 equate an operational error, missing capability or unverified observation with an established security incident.

 2. Preserve useful work without granting authority. Retain safe admitted evidence, frozen answers,
 plans, artifacts and partial results where their provenance and privacy allow. Inert information is not
 authenticated execution, a successful stage, a trusted instruction or a new entitlement.

 3. Normalize legitimate variation; do not invent support. Jack adapts to actual models, backends,
 harnesses and platforms. Preserve native capabilities, exact tool authority and user intent. Unsupported
 functionality is disclosed; do not fabricate evidence, completion or tool availability.

 4. Correct proportionately. Use existing shared recovery and ACG boundaries; bounded attempts under
 the original budget, no duplicate effects or stream emission, no unapproved prompt rewrites, extra
 supervisory model or cognitive pass. Exhaustion and cancellation are real terminal conditions.

 5. Independent judgment. The third-party audit is an investigative input, not governing authority. Verify
 defects and evaluate remedies against the permanent Building Philosophy, Omni contracts and security
 invariants. A proposed fix is not authorized to weaken existing protections.

 6. Model-independent task continuity. Jack owns authenticated task state, stage authority, useful work
 and admitted effects. Model identity belongs to inference provenance and capability/accounting. Preserve
 the actual loaded configuration within an in-flight generation; do not hot-swap its stream or KV cache.
 At a settled inference boundary, allow an authorized compatible receiving model without invalidating
 the task, requiring the old model to return, replaying effects or resetting consumed allowance.
 A change of provider is not permission to disclose data: existing routing, consent, credential isolation,
 data-screening and destination authorization remain mandatory.

 Completion condition
 P0 closes only with source-anchored dispositions, deterministic positive and negative controls, and actual live
 qualification on applicable surfaces. No known mandatory defect may be deferred merely to merge. The final
 combined gate and explicit owner merge authorization remain required.




Programmable Cognition, Deterministic Control                                                       DEC 2026 • 26

---

## Original page 27

JACK KERNEL / ENGINEERING WHITEPAPER                                                                     OMNI | v1.3




 27 / PRIORITY 0 / PACKAGE A



 Universal protocol resilience I
 R01–R04 map to K1/K3, U1/U3/U4/U6/U7 and relevant ACG/agent contracts. Correct receiving and
 backend adapter behavior once; consume shared outcomes at stage boundaries. All items are
 MANDATORY / OPEN.


   R01 • Unavailable vision

 Source / failure: jack_kernel.py: _project_tool_images_for_chat_completions(); backend streaming and
 non-streaming request paths. At 02de21cf, the earlier review found image projection disconnected from
 discovered capability, allowing HTTP 502 on rejection.
 Required correction: Use positive capability evidence: supported, unsupported or unknown. Preserve the
 admitted original media and associated text subject to privacy and evidence policy; project supported media
 natively. If unsupported is confirmed, omit only incompatible projection and give truthful stage-local guidance.
 An explicit pre-generation unsupported-media rejection may allow one bounded, safe adaptation; do not erase
 evidence, blindly strip unknown media, switch models, or repeat a possibly consumed request. When vision is
 essential, report the limitation and preserve the task state.
 Acceptance: Supported, unsupported and unknown capability; user images and tool images, mixed text, both
 APIs and streaming modes, handoffs and tool resumes. Verify no claim of visual inspection, no cross-owner
 media exposure, duplicate generation, or loss of valid text. Actual multimodal backend rejection must not kill a
 recoverable task.

   R02 • Completion-reason normalization

 Source / failure: jack_kernel.py: _agentic_require_completed_stage(), _run_stage(), _run_stage_streamed().
 Auditor reports narrow stop alias normalization and HTTP 502 on alternative completion reasons.
 Required correction: Normalize established semantics at adapter ingress. Recognize verified clean-stop
 aliases (e.g., eos/end_of_turn/stop_sequence) only where backend semantics justify them. Tool-use aliases
 require a valid structured proposal and admission. Unknown, truncation, cancellation, security and error
 reasons are never rewritten to clean success.
 Acceptance: Replay actual wire variants; compare stage completion, tools and SSE termination. Negative
 controls for unknown reasons, malformed calls, length, error and cancellation. Preserve safe partial work
 without promoting it to completed A1.

 Shared design constraint
 Do not rely on a provider name alone to infer capabilities or semantics. A backend-specific translation can be
 appropriate at the adapter boundary; shared cognition and authority must remain provider-independent.




Programmable Cognition, Deterministic Control                                                         DEC 2026 • 27

---

## Original page 28

JACK KERNEL / ENGINEERING WHITEPAPER                                                                     OMNI | v1.3




 28 / PRIORITY 0 / PACKAGE A



 Universal protocol resilience II
 Caller restrictions and output contracts can be legitimate interoperability requirements. They do not
 automatically become caller authority over Jack’s internal stages, reasoning budgets or security policy.


   R03 • Structured output and sequential tool restrictions

 Source / failure: jack_kernel.py: AGENT_REQUEST_ALLOWLIST, AGENT_COGNITION_CONTROL_FIELDS,
 sanitize_agent_request(). Auditor reports response_format and parallel_tool_calls discarded with cognition knobs.
 Required correction: Separate external presentation and restrictive tool scheduling from cognitive controls.
 Preserve supported response_format on the authoritative user-facing answer stage where compatible with the
 actual tool/transport contract. Do not impose it on Architect or Stage-2 memory; never let it override
 frozen-answer or privacy contracts. Honor parallel_tool_calls: false as a restriction, including at release if
 backend ignores it; do not broaden permission for true. For unsupported strict output requirements, disclose
 incompatibility rather than silently returning nonconforming success.
 Acceptance: Native and staged final answers with json_object/json_schema and actual tool cycles; parse
 output against schema. Test sequential restriction on actual emitted calls and rejected/parallel proposals,
 preserving valid evidence. Challenge stage-memory injection, schema abuse, unsupported backend and
 independent budgets.

   R04 • Responses allowed_tools subset

 Source / failure: jack_responses_compat.py: _chat_body(), _choice(). Auditor reports HTTP 400 for allowed_tools
 selection.
 Required correction: Resolve the actual declared tool identities, intersect requested scope with the
 registered and stage-authorized catalog, and preserve auto/required semantics. Never add a tool or infer
 authority from name alone; reject malformed or contradictory requirements truthfully. A required empty
 authorized intersection cannot execute; preserve safe history and provide actionable limitation. Keep schema,
 identity and execution admission checks.
 Acceptance: Positive native function/custom selections where supported; auto/required, empty and unknown
 subsets, duplicate names, alias collisions and unauthorized requests. Verify actual projected catalog AND
 executor admission; both APIs must preserve equivalent authority semantics.

 Package A closure
 Compare actual client-to-Jack, Jack-to-backend and emitted client wire traffic. Preserve native reasoning
 display, media provenance, exact tool results and independent thinking controls. Keep R01–R04 open until
 applicable real compatibility is established; no alias or field is advertised merely because a fixture accepts it.




Programmable Cognition, Deterministic Control                                                         DEC 2026 • 28

---

## Original page 29

JACK KERNEL / ENGINEERING WHITEPAPER                                                                    OMNI | v1.3




 29 / PRIORITY 0 / PACKAGES B AND C



 Accurate command authority and model
 continuity
 Package B consumes S2/S6/U2/A1/A3. Package C consumes K1–K4/U4/U6. Correct real interpretation and
 ownership; never relax authority to compensate for imprecise parsing.


   R05 • Grammar-aware command operand interpretation

 Source / failure: jack_path_policy.py: _bash_segment_targets(), _powershell_segment_targets(). Auditor
 identifies option values misclassified as relative paths (head -n 20; mkdir -m 0755; Get-Content -Encoding UTF8).
 Workspace Lock may reject valid absolute-target operations when executor CWD is absent.
 Required correction: Use command-specific option arity and grammar, including attached values,
 end-of-options and actual shell semantics. Distinguish counts, encodings, modes and filters from paths,
 redirections, scripts, expressions and path-bearing options. Preserve trusted executor/CWD requirements,
 canonical roots, NEVER, symlinks/reparse points and consequence checks. Ambiguous effects remain withheld
 with guidance; do not blindly ignore the next token after any option.
 Acceptance: Valid absolute-path examples above and tail/Get-Content variants; known path-bearing
 switches, missing operands, quoting, substitutions, redirection, mixed segments and restricted paths. Exercise
 actual Bash/PowerShell, absent and established CWD, lock ON/OFF and both benign and adversarial
 operations. No false authorization or mutation in read-only stages.

   R06 • Model-independent task continuity and model rediscovery

 Source / failure: jack_kernel.py: _resolve_discovery_model(), OpenAICompatibleBackend.resolve_model(),
 _request_resume_scope(), _register_stage_tool_resume(), _consume_pending_tool_resume(),
 _current_backend_binding(), _bound_suspensions_permit_idle_discovery(), _require_checkpoint_backend().
 Original auditor reports idle pending-tool resumes blocking LM Studio discovery for six hours and indefinite
 caching on other servers. Subsequent correction b78ec87d introduced a sealed original-model/context match
 that incorrectly rejects legitimate model transitions and checks availability before accepting tool evidence.
 At f22a5696 this is a source-confirmed architectural restriction; passing fixtures do not justify it.

 Required correction: Separate authenticated task ownership from the selected inference resource. Pin actual
 endpoint, model, effective context, controls and accounting for each in-flight inference, not for the entire
 task or suspended transaction. Record actual producer/receiver identities for provenance. Do not require
 equality of original and receiving model, endpoint or context as a condition of task authority.
 Validate and retain admissible returned tool evidence independently of model availability, then select an
 authorized receiving resource at a valid settled inference boundary. Preserve exact active task, applicable
 instructions, stage, admitted call/result identities, safe partial artifacts, frozen outputs and consumed
 allowance. Re-render and measure receiving context, use the receiving model's qualified capabilities and
 controls, and safely represent transferable reasoning/evidence; never assume native KV or tokenizer identity.
 If a receiver cannot safely accept the task, preserve state and give actionable limitation or authorized
 alternative. No implicit cloud migration, unauthorized data release, duplicate effect, stage bypass or
 allowance renewal. Explicit model-not-found retry is allowed only where non-consumption is established.
 Discovery must be bounded and concurrency-safe; a suspended, stale, unbound or compromised checkpoint
 must not globally block independent legitimate work. Contain genuine authority/integrity failures according
 to their actual scope; preserve active inference bindings and sibling isolation.

 Acceptance: Same-model continuation and controlled A-to-B continuation at stage and tool-return boundaries;
 previously accepted and newly returned authenticated evidence while A is unavailable; smaller/larger and
 incompatible receivers; context reload; abandoned, active, unbound and corrupted checkpoints; confirmed
 missing model; six-way concurrent siblings; restart and exact receiving identity. Test both APIs and
 transports, LM Studio and other applicable discovery modes, without assuming common provider APIs.
 Verify no task/evidence loss, unauthorized transfer, native-state misuse, stale route, cross-task corruption,
 duplicated effect or improper budget renewal. Existing live and security gates remain binding.




Programmable Cognition, Deterministic Control                                                        DEC 2026 • 29

---

## Original page 30

JACK KERNEL / ENGINEERING WHITEPAPER                                                                    OMNI | v1.3




 30 / PRIORITY 0 / PACKAGES C AND D



 Task continuity and proportional
 planning recovery
 Preserving useful information is not the same as preserving authenticated state. R07 depends on K1–K4,
 S5 and U4. R08 consumes K7/A1 and existing ACG failure evidence. Both mandatory.


   R07 • Orphaned tool results and restart continuity

 Source / failure: jack_kernel.py: _run_impl(), _stream_impl(), _consume_pending_tool_resume(). Auditor reports
 HTTP 409 when pending ownership is absent or result matching fails after restart or history replay.
 Required correction: Prefer recovery of valid durable authenticated checkpoints bound to original
 task/runtime/lane, stage, call and consumed allowance. Producer model identity is provenance, not
 a prerequisite for valid recovery or subsequent compatible inference. Authenticate and retain admissible
 evidence before testing receiver availability. If authority is absent, reject privileged resume but
 consider structurally valid, screened results as inert unverified historical data under a fresh, independently
 admitted task. Recover the exact active user request only where established; otherwise request clarification or
 return a truthful limitation. Never trust caller role=tool, call ID or text as proof, bypass SCI/Architect, replay
 effects, import instructions, or confuse replay with a genuine new request (including One-Shot Max).
 Acceptance: Long-running tool completes during restart; exact authenticated resume, stale/mismatched and
 forged histories, duplicate/parallel batches, cross-lane and cross-user cases. Verify valid evidence survives
 where safely admissible, no execution credit or budget reset without ownership, and no unauthorized stage
 progression. Preserve K8 evidence-retirement and retention rules.

   R08 • Premature Architect handoff on failed inspection

 Source / failure: jack_kernel.py: _coder_planner_repeated_failed_inspection(),
 _coder_planner_host_handoff_result(), _run_stage(), _run_stage_streamed(). Auditor reports a single repeated
 failed read discards the planning stage.
 Required correction: Use actual admitted outcome and same-call/unchanged-state evidence. A repeated
 failed inspection is not automatically an infinite loop. Withhold a demonstrably redundant proposal where safe
 and provide stage-local ACG toward an available alternative or completion from evidence. Respect existing
 bounded loop and denial ceilings; preserve useful plan/evidence on handoff. Architect remains read-only and
 cannot answer the final task. Do not block legitimate repeated reads with changed state, pagination or
 independent verification.
 Acceptance: Missing path followed by duplicate and alternate read/list; changing results, pagination,
 multi-call cycles, immutable security denials and exhausted budget. Verify bounded recovery and retained
 plan, Coder’s original U, independent authority and no Architect repair-message leakage.




Programmable Cognition, Deterministic Control                                                         DEC 2026 • 30

---

## Original page 31

JACK KERNEL / ENGINEERING WHITEPAPER                                                                    OMNI | v1.3




 31 / PRIORITY 0 / PACKAGE D



 Recovery parity and preservation of
 completed work
 R09–R11 consume K1/K3/K7, A1/A6/A7, U7 and ACG. Shared stage recovery must preserve role
 boundaries and actual completion state; no retry is justified merely because the model made a mistake.


   R09 • Tool proposals in tools-off stages

 Source / failure: jack_kernel.py: _run_stage(), _run_stage_streamed(), _run_code_debugging_nonstream(),
 _stream_impl(). Auditor reports fatal HTTP 502 outside existing Architect recovery, including final Debugger
 synthesis.
 Required correction: Withhold before release; distinguish attempted proposal from executed effect. Provide
 bounded text-only correction within the existing stage and remaining budget where safe. Keep frozen A1 and
 retrospective memory isolation, Debugger pass evidence, and Native tool_choice=none. Do not expose tools or
 promote a hallucinated tool result. If recovery fails, preserve valid safe work and report incomplete status.
 Acceptance: Structured and malformed tool proposals in all applicable tools-off stages;
 streaming/nonstreaming, previously completed Debugger passes, memory isolation, sibling output, budget
 and security interrupts. Zero unauthorized calls; no duplicate stream, no new cognitive pass.

   R10 • Empty output and generation ceiling parity

 Source / failure: jack_kernel.py: _run_stage(), _run_stage_streamed(), _agentic_require_completed_stage();
 GenerationBudgetExceeded.public_content(). Auditor reports asymmetric empty-output recovery and discarded
 length-limited A1.
 Required correction: Unify safe bounded empty-output handling across streaming modes using existing
 recovery boundaries and remaining allowance. Preserve authorized public partial content and valid evidence
 on genuine exhaustion; distinguish incomplete output from natural completion. Use the existing exact Max
 Output Tokens/Compaction Required/Max Context Tokens semantics as applicable. Do not publish private
 reasoning, incomplete tool arguments, unsafe content or false frozen/completed answers; no re-emission or
 budget renewal.
 Acceptance: Reasoning-only/empty response, partial visible output, interrupted structured calls, exhausted
 and uncertain budgets, cancellation and security cases. Verify actual usage, one terminal outcome, no double
 emission, stage ownership and backend settlement.

   R11 • Tool-free Debugger

 Source / failure: jack_kernel.py: _debugging_report_only_tool_surface(). Auditor reports HTTP 400 without
 inspection tools even when source is pasted.
 Required correction: Permit report-only analysis of supplied evidence with an empty tool surface. Preserve
 Debugger pass contracts, budgets and privacy; mark uninspected runtime/files as unverified. No tool invention
 or mutation.
 Acceptance: Pasted code/logs with and without tools; no evidence, unsafe tool requests, follow-up, report
 ownership and cancellation. Verify meaningful report or truthful limitation, not false inspection.




Programmable Cognition, Deterministic Control                                                        DEC 2026 • 31

---

## Original page 32

JACK KERNEL / ENGINEERING WHITEPAPER                                                                    OMNI | v1.3




 32 / PRIORITY 0 / PACKAGE E + SWEEP



 Security configuration and systemic
 defect discovery
 R12 is a real security-configuration issue, not permission to weaken Canary or DLP. R13 extends
 investigation beyond the auditor’s examples. Both are mandatory release blockers.


   R12 • Short credentials and Canary collisions

 Source / failure: jack_credential_guard.py: merge_runtime_canary_policy(); jack_evidence_guard.py:
 StreamingCanaryDetector. Auditor reports ordinary words used as secrets may be automatically enrolled and
 repeatedly interrupt legitimate output.
 Required correction: Validate runtime credential suitability at startup and Security Center, including
 destination, entropy/collision risk and enrollment. Explain conflicts without exposing values; require
 replacement or an independently proven security-preserving resolution. Do not silently exclude weak secrets,
 reduce substring protection, add arbitrary bypasses or allow acknowledgement alone to weaken DLP. Keep
 genuine hard interruptions and all mandatory controls intact; a fixed length alone is not sufficient proof of
 suitability.
 Acceptance: Weak/common-word and valid high-entropy configurations, rotation, explicit legitimate routing,
 actual leak attempts (including fragmented/encoded paths), ordinary non-secret output and diagnostic privacy.
 Verify no protected value leaks, no weakened detection, and actionable configuration behavior before
 avoidable task interruption.

 R13 — Mandatory cross-kernel termination and work-loss sweep
 Inventory fatal HTTP 400/403/409/502 and other failure exits, SSE terminal paths, exceptions, stage
 abandonment, tool filtering, discarded buffers/results, capability gates and retry/cancellation paths. Include
 helpers, adapters, all profiles, streaming and non-streaming, both APIs and shared ownership/security paths.
 Trace each from event to policy decision to emitted outcome and retained evidence. Existing
 source-confirmed defects are starting points, not the full boundary of investigation.
 Include unjustified coupling of task ownership to model identity, receiving capability assumptions, and
 backend-wide admission barriers. See the v1.3 corrective audit notes and R13 register.

 For each path, record the actual security, authority, integrity, protocol, resource or feasibility justification;
 intervention scope; permitted evidence; budget/ownership state; safest viable continuation; and proof.
 Distinguish genuine protection from brittle assumptions and unsupported claims. Existing justified fail-closed
 behavior remains intact; do not convert every exception into retry. Repair every verified mandatory gap
 through the existing shared layers; register additional findings under R13 with unique sub-IDs and mapped
 Omni work IDs.

 Mandatory security invariants
 Preserve StreamingIRQ, Canary, Consequence Gate, Authority Ledger, Credential Isolation/DLP, Source Drift
 Guard, Runtime Code Integrity, Static/Dynamic Policy Integrity and Diagnostic Privacy; Workspace Lock and
 NEVER roots. Evidence preservation is subject to those protections, not an exception to them. No release of
 unauthorized effects, cross-owner data or unsafe partial output.




Programmable Cognition, Deterministic Control                                                         DEC 2026 • 32

---

## Original page 33

JACK KERNEL / ENGINEERING WHITEPAPER                                                                           OMNI | v1.3




 33 / PRIORITY 0 / EXECUTION AND CLOSURE



 Build order, acceptance and evidence
 register
 The owner’s priority directive is binding across the existing Omni program. P0 begins immediately and is
 not postponed behind earlier feature or qualification batches. Dependencies and the final release gate
 remain binding.

 One execution sequence, five corrective packages
 0. Pin and contain: exact current experimental SHA, local checkout, green rollback, active defects and
 credible security exposures. R13 inventory starts now. Establish K1/K2/K3/K4 and security prerequisites;
 R07/R12 are authority-sensitive. 1. Kernel/security: continuity, truthful failure semantics, credential
 configuration and accurate command admission (C/E/B). 2. Universal mediation: R01–R04 and discovery
 R06 (A/C); consume ownership and authority contracts. 3. Agents: R08–R11 (D) via existing ACG and stage
 contracts. 4. P0 closure: finish R13 dispositions, rebind all tests and independently qualify combined
 behavior. Independent safe work may run in parallel without violating dependencies. Continue original
 batches 1–5 only as they support P0 until closure; then finish remaining Omni obligations.
 Within P0, consolidate the model-independence corrections and the proportionality/evidence/SCI findings
 in the v1.3 corrective audit. Do not introduce a new scheduler, require hybrid to be completed before
 controlled P0 testing, or widen existing provider authority merely to demonstrate orchestration.
 Pin a green corrected candidate for P0 live tests; formal Inspector qualification and release remain
 contingent on the full applicable gates. Unresolved durable restart or structured-output requirements
 remain explicit blockers, not silent deferrals.

 Acceptance matrix — one combined candidate
 For every R item: exact source anchors and SHA, reproduced defect or evidence-based disproof, patch,
 positive legitimate behavior and negative security/integrity controls, stream/non-stream and Chat
 Completions/Responses where applicable, explicit supported/unsupported/unknown behavior, safe
 output/evidence retention, no duplicate effect or budget renewal. Include actual model/harness/server
 identity, Windows/Linux/macOS where applicable, stock Pi/Codex/OpenCode/JanAI/Odysseus (PewDiePie),
 actual supported backend matrix, six-way isolation where supported, cancellation, restart and concurrency.
 Use Ling for fast/weak tests and Athena for hard tasks; compare baseline/direct/candidate with independently
 verified artifacts. Measure useful completion, false interruption, cost/time, CPU/cache/jitter and settlement;
 no arbitrary test-count or performance threshold.

 Evidence and dispositions
 R01–R12: MANDATORY / OPEN; earlier Work5 review reports source support at 02de21cf, not fresh runtime
 proof. R13: MANDATORY / OPEN. Reproduce exact source and live behavior; a confirmed mandatory defect
 requires repair and qualification. Any disproven claim needs documented evidence; external limits require
 safe Jack handling, explicit scope and owner acceptance under p. 19. No unsupported closure, silent deferral
 or merge.

 [13] Work5 terminal transcript: Pasted text(20261213-191030).txt, lines 1–260 (vision, earlier source assessment and
 refined packages), line 261 (owner priority directive). [14] Third-party audit: Pasted text(20261213-191111).txt, lines
 2–72. [15] Work6 owner clarification: auditor does not know full Jack philosophy; current instruction to update Omni.
 These are supplied evidence/decisions; no new source verification, live test or repository change was performed in this
 document revision.




Programmable Cognition, Deterministic Control                                                               DEC 2026 • 33

---

## v1.3 corrective audit — model-independent task continuity

### Architectural contract

| Jack-owned portable state | Receiving inference resource |
|---|---|
| Authenticated U and applicable caller instructions | Model, endpoint, chat template and tokenizer |
| Task/runtime/lane ownership, stage and tool authority | Actual context capacity and supported modalities/tools |
| Exact admitted calls, accepted results, reported outcomes and completed effects | Native KV cache, native reasoning representation and sampling controls |
| Architect plan, safe partial work, frozen A1 and applicable memory artifacts | Qualified rolling-context and independent budget controls |
| Logical operation identity, consumed allowance and recovery state | Per-dispatch accounting, measurements and provenance |

The task-state column survives permitted model transitions. The inference column is selected and verified at the receiving boundary; it is not execution authority. A new authorized inference following a genuine tool return may receive the existing v1.4 allowance. A retry, duplicate or replay does not. Incomparable token accounting must not be silently converted or reset. A receiving model's lack of vision or native reasoning support is a capability issue; preserve evidence and use an honest safe adaptation or limitation. Never discard authenticated task state solely because a model changes.

### Immediate P0 corrective work

The audit below is source-based at `f22a5696`; it is not a live reproduction or an implementation claim.

| Finding / source anchor | Required disposition |
|---|---|
| R13-18 (superseded remedy): original-model check in `_require_checkpoint_backend`, pre-evidence call in `_consume_pending_tool_resume` | Remove original-model equality as task/resume authority. Preserve original inference provenance and sealed task facts; accept validated evidence independent of receiver availability. No original model restoration requirement. |
| R13-20: `_bound_suspensions_permit_idle_discovery`, `_request_resume_scope`, `_resolve_discovery_model` | Remove unnecessary global discovery blockers from suspended tasks, including Debugger/legacy paths where safe. Verify real active inference isolation; scope compromised checkpoints to their owning boundary. Retain explicit configured model/operator choices. |
| R13-21: `GenerationBudgetMonitor.configure`, `_dynamic_reasoning_meter`, shared stage runners | Separate logical operation accounting from backend-specific control eligibility; re-evaluate receiver-specific measurement and controls without renewing allowance. Do not apply unqualified extension or silently bypass a consumed limit. |
| R13-22: `_historical_unpaired_tool_text`, model-facing historical projection | Preserve reported failure/unknown status and useful exact evidence with accurate provenance; no invented success or authority. Handle unsupported content without discarding safe siblings. |
| R13-23: `jack_responses_compat._stream` and corresponding Chat Completions failure paths | Preserve safe host-authored actionable recovery notices across transports. No leakage of arbitrary exceptions, backend private diagnostics or credentials; retain truthful terminal status and safe partial work. |
| R13-24: `_build_stage_request`, `_install_caller_system_contract_compat`, `_coder_isolate_planner_request` | Reconsider changed caller/stage ordering against the existing compatible contract. Fix demonstrated Architect omission narrowly; preserve legitimate caller context and order, exact stage contract, memory isolation and host authority. Do not revise tests merely to legitimize a preference. |

### Related architecture constraints and future routing

Shared stage runners currently use a single `self.backend`; the launcher lists Coder-Hybrid as Coming Soon. That is a limitation, not evidence of a qualified hybrid implementation. The immediate P0 repair must remove artificial coupling and support legitimate transitions at existing inference boundaries without expanding the program into a new scheduler. Full per-stage model orchestration remains an existing Omni obligation where applicable, with explicit scope and qualification. No additional mandatory model assignments are introduced.

Review `CacheOrchestrator.plan` and alternate endpoint dispatch: an alternate receiver must not blindly inherit the primary model ID, template, controls or credential headers. Cache preference is optional; losing a cache is not losing a task. Validate receiving route and applicable destination authority; invalidate incompatible cache observations, not canonical work. Review native reasoning replay and `_apply_qwen_controls` for cross-model template compatibility. Review generic catalog preference and model-name-based control selection against actual supported capabilities, preserving explicit operator selection and useful qualified adapters. Do not remove legitimately identity-bound rolling-window qualification, source integrity, credential isolation or active generation controls. Treat these broader observations as investigation targets, not proven live failures or authorization to rewrite unrelated subsystems.

### Combined verification and live handoff

Run the existing full regression and focused behavioral oracles on the corrected candidate, including exact task and evidence continuity across A-to-B transitions, receiving capacity and budget checks, failure outcomes, both APIs/stream modes, real security negative controls, active sibling isolation, and recovery without replay. Test a single secured runtime first with Ling; use Athena for difficult tasks and explicitly authorized receiving-model changes at valid boundaries. Record actual backend identities, observed effect and evidence, rather than model claims or fixture count alone. A different model must not grant more authority or revive exhausted budgets. No upstream harness changes, prompt rewrites, X-High changes, or additional supervisory inference are authorized. Preserve the previous green rollback and the pinned source evidence. P0 controlled live tests may collect evidence for the remaining obligations; formal P0 closure requires all binding acceptance criteria, including R07 durable authenticated recovery and R03 supported structured-output behavior or justified explicit incompatibility under the existing release rules.

**Status:** corrective audit OPEN; no source patch or new live result is asserted by v1.3. The original v1.2 text and evidence remain retained, with its conflicting R06 wording superseded by this revision.
