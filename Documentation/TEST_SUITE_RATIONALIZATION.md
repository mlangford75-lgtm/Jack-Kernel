# Test-suite rationalization — December 7, 2026

Baseline: [Main c10325e](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/c10325ec3c49f0a78e2522c7c2968a660b79431d). This candidate is tests and CI only. No production runtime, prompts, security policy, launcher paths or dependencies are modified.

## Changes and justification

| Change | Why | Coverage retained |
| --- | --- | --- |
| Main Windows CI runs one full suite in Jack's own freshly bootstrapped environment | The old workflow ran eight targeted pytest groups, then the full suite in global Python, then targeted isolated tests and the full suite again in the local environment. | All collected tests remain in the full suite. Independent Phase 9/10/11, native portability, agent-connection, Pi and live qualification workflows are unchanged. Bootstrap failure stays red and triggers a separate fallback full run in the global environment. |
| Consolidate retired differential and final-paper flags | The two files used the same mock transport and checked the same source-only Stage-2 invariant with different retired flags. | Both toggles tested independently against one control for each transport. Exact source-only projection, frozen answer exclusion and tools-off checks remain. |
| Replace obsolete Architect shell-parser tests | The parser helper has no production call site in the current Kernel; Architect's active allowlist excludes shell entirely. | Three live-policy profile cases exercise structured read authorization, shell/mutation denial, and unchanged Coder/Stage-2 tool boundaries. Registered inspection contracts and real tool-release security tests are retained. The redundant helper-only block in the larger Coder suite is removed. |
| Remove obsolete Exhaustive review generations | Exhaustive is retired; current translation-only continuation is already tested in streamed and nonstreamed cases in `tests/test_agentic_four_profile_extensions.py`. | Balanced's no-review case and direct uncommitted-draft/duplicate-start/current-user identity tests remain and use a supported Translated profile. Retired-profile migration checks remain in the four-profile suite. |

The original versions remain available at the pinned baseline. No blanket skipping, xfail or runtime weakening. The 40 historical shell-parser parameter cases are replaced by three current profile tests; the old parser source itself is deliberately unchanged. Other legacy tests, even those named TAS, Deep Reasoning, Ultra or experiment, are not automatically obsolete: some still exercise shared runtime/security paths.

## Qualification gate

Compare exact baseline and candidate collected node IDs and failing node IDs. Verify all retained failures remain visible, investigate any new failures, and do not represent retired stale assertions as security improvements. Confirm the same pinned Python/dependency environment, clean Windows bootstrap, and all independent security/portability/Pi checks. Do not merge solely because fewer tests run. The earlier #169 reconciliation remains historical supporting work; this candidate starts from current Main and does not merge that old branch.

## Batch 2 — retired-mode qualification and Architect authority

- Relocate 25 legacy-only files byte-for-byte to `legacy_tests/`, outside default collection. Retain both direct shared streaming tests. Legacy code and environment aliases remain unchanged; the legacy suite must be run explicitly when qualifying those modes.
- Consolidate three contradictory Architect files into one current behavioral suite covering structured read-only authority, profile reasoning, actual transport, untrusted protocol exclusion, historical data and independent Coder authority. Preserve authenticated same-stage read results in history isolation. Update focused workflow references.
- The prior Main CI log [47758661405](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/47758661405) has 105 distinct failures across 11 files. None was in the relocated legacy-only files. This is a scope reduction, not a claim that failures were fixed. Candidate collection and execution remain pending.

- Retire `test_agentic_stage1_verify_then_align.py`: its combined Exhaustive verification extension is no longer selectable, and its balanced/no-review and draft-identity checks are retained in `test_agentic_final_review_hold_on.py`. The current Translated extension has dedicated streamed/nonstreamed and tools-off coverage in `test_agentic_four_profile_extensions.py`. Preserve the useful empty-continuation recovery test in `test_agentic_optional_draft_recovery.py`, using Translated, and its single-pass memory check using Balanced; remove its duplicate fallback scenario. No current translation or tool-resume behavior is intentionally removed.

## Batch 3 — current memory evidence and diagnostic contracts

- Replace superseded U/R1/A1 wire layout matrices with actual chronological source-only wire checks. Preserve full issued-call and returned-result order, failure status, successful reported result, retired receipts, no invented outcomes, no tools, no replay of the frozen answer or user request, and unchanged canonical history. Retain ownership, rejection, >1000-record evidence and excerpt tests. The remaining profile scheduling and transport tests independently cover thinking settings and Flash's single inference.
- Consolidate redundant reasoning-primary experiment coverage into retired-flag invariance for supported memory profiles and private work identity across resume; retain direct identity-conflict, frozen answer and history-pruning assertions.
- Remove only the retired hypothetical cache layout delimiter comparison; retain actual three-turn request, prefix diagnostic, plan and user isolation measurements. Correct Agentic launcher test selection from old 6 to current 5. Neither production cache nor prompt code changes.
- Batch 2 focused Architect qualification: 35 passed (run [47786932917](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/47786932917)); four pre-existing cache evidence failures remained in that run. This batch is not yet executed.

## Consolidated final contract cleanup

- Reconcile the large Coder suite against current read-only Architect authorization. Remove redundant profile/prompt snapshot cases already covered by the current authority and cross-profile suites; retain exact X-High prefix, real tool admission, actual reasoning wire controls, provenance, logging privacy, valid partial plan recovery, unchanged inspection cycles, and independent Coder execution. Replace old negative read-release scenarios with positive streamed/nonstreamed inspection and same-stage resumption. No weakening of forbidden mutation tests.
- Combine repeated legacy cache option cases into one explicit matrix per transport. Preserve actual tools-off response rejection and cache-control tests.
- Empty Translated follow-up is currently an explicit 502 at the stage boundary after one retry, unlike retired Exhaustive optional review. Test that the original draft remains in the stage history and no tool replay occurs. This does not qualify public delivery of the original answer on translation failure. Improving that behavior would be separate runtime work and is not authorized by this cleanup.
- Batch 3 Architect/diagnostic workflow passed all steps ([47787672411](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/47787672411)). Final suite execution remains required. No security-phase, credential, authority-ledger, integrity, portability or actual adversarial regression test removed.

## Phase II — invariant-based reduction toward approximately 1,000 active tests

Qualified checkpoint: [19f10d2](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/19f10d24049c1002fee08903fd577d4036197c18); all five workflows passed. Windows [CI run 47789195507](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/47789195507) recorded 2,458 passing tests, zero failures, 121.86 seconds and two dependency deprecation warnings. The checkpoint remains available in Git history.

The target is approximately 1,000 independently useful default regression cases, not an artificial ceiling. Reduce redundant executions and obsolete assertions, not independent security boundaries. Do not move current tests to a hidden suite simply to make the number look smaller. Preserve independent adversarial, native portability, integrity, credential, ledger, privacy and execution-authority qualification. No production edits.

First consolidated Phase II change:
- Remove repeated Cartesian multiplication by the retired Stage-2 cache environment flag from scheduling, Balanced reasoning, failed lookup evidence and previous-R2 tests. The separate canonical flag/retention equivalence checks remain. Preserve matrices where the parameter changes actual tool exposure or execution.
- Use a representative legacy retention value in Stage-1 projection, missing frozen-answer and rejected Stage-2 tool recovery; retain both transports and explicit full-variant source equivalence.
- Combine the strict single-system Qwen mock, stale-flag invariance, exhaustive retention policy and capsule identity assertions into the existing full-profile, both-transport source-evidence request test. Preserve the actual rejection response for an invalid system layout and the no-retry assertion.
- Keep actual explicit seed separation over both transports and the independent random work-ID/resume seed check. Remove duplicate explicit seed helper and repeated no-tool wire evidence cases; private source, exact reasoning sequence, translation chronology, forbidden caller instructions and real failed-tool evidence remain covered separately.
- Consolidate duplicate current/retired profile assertions into the existing four-profile matrix, retaining exact translation-control phrases and migration tests.
- Remove a duplicate invalid-profile import test and a fixture-only assertion that tested no production behavior.

Next review: rank all remaining collected cases by invariant, runtime cost and duplicated implementation path, starting with overlapping historical Agentic/audit/cache suites; then common protocol, configuration, lifecycle and executor coverage; finally review dedicated security cases by distinct trust boundary and attack class, retaining unique positives, negatives and recovery. Require a replacement mapping before removing a distinct security scenario. Report actual collected counts and full CI results after each substantial consolidated candidate. The current phase is not a claim that 1,000 is already achievable without losing meaningful coverage.

## Phase II — historical-memory, delegation and shared execution consolidation

The preceding candidate [c91b855](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/c91b855abd6e14bbd2f627dd056689c64b4bc8d1) passed four independent workflows. Windows CI stopped before regression execution because two edited files had a blank line at EOF. Both are corrected here; no full-suite result is claimed for that candidate.

This batch removes an estimated 49 additional default pytest cases by replacing redundant Cartesian combinations and deleting duplicate assertions, not by marking current tests skipped or transferring them to another collection. The count is a static estimate pending actual CI collection.

| Area | Cases reduced (estimated) | Retained coverage |
| --- | ---: | --- |
| `test_agentic_historical_memory_presentation_recovery_ab.py` | 14 | Historical label switch is shared by all Stage-1 profiles; preserve on/off, thinking classes, all profile identities, opaque content and legacy receipt coverage. |
| `test_agentic_memory_data_channel_ab.py` | 5 | Reduce repeated opt-in data-channel/label combinations; preserve all real flag values, all profile identities and independent adversarial, mismatched-provenance and both-transport tests. |
| `test_agentic_turn_artifacts_phase3a.py` | 2 | Exactly identical assertion set retained in Phase-2 prompt contract. |
| `test_agentic_turn_identity_phase1.py` | 2 | Exactly identical assertion set retained in Phase-2 prompt contract. |
| `test_agentic_phase3g_recovery_contract.py` | 2 | Preserve default and explicit disabled task-anchor states and both content representations; enabled anchor still tested independently. |
| `test_coder_planner_delegation.py` | 4 | Same literal request projection for both Architect profiles; keep all four input shapes, both thinking settings and separate multimodal/continuation/wire tests. |
| `test_model_native_reasoning_controls.py` | 6 | Pairwise alias/stage/transport coverage, preserving each pair and both authority paths; no loss of distinct provider mechanism. |
| `test_universal_tool_recovery.py` | 11 | Verified shared detector/compactor and common checkpoint guard in production; preserve every stage family, raw/compacted evidence, both thresholds, stage separation, changed-action and recovery cases. |
| `test_agentic_stage_scoped_system_authority.py` | 2 | Retain caller authority across both transports and cache states; dedicated flag/forced-choice coverage already runs both transports. |
| `test_agentic_turn_ledger_upgrade.py` | 1 | Same initial/translation chronology and trigger exclusion covered by exact backend-wire frozen-conversation test. |

The stronger Flash-inclusive projection fixture replaces the weaker Flash-only case without reducing profile coverage. Production inspection confirmed that historical label/data-channel selection, exact tool-cycle detection and frontier compaction use common mechanisms. Stage-specific checkpoint admission, explicit provider control, both transports, positive and negative provenance, genuine recovery, and all dedicated security-phase files remain covered. No runtime files or workflow policies are edited. All removed cases remain in the pinned Git history. Full Windows qualification is required before any merge.

## Positive selection — current regression candidate

Parent: `59ecd5666c5850ee043bfa7fe2e544c6c2bbf3ee` (2,351 passed). Select current behavior rather than preserve every historical experiment. This candidate physically deletes the following superseded files and the retired legacy directory; historical copies remain in Git. The current path authority suites retain explicit positive, recoverable denial and hard-denial outcomes, distinct path grammars, executor identity, safe sibling release and uncertainty handling. No production changes. The reduction is not yet qualified and is not a claim of equivalent coverage or an achieved 1,000-case count.

- `tests/test_agentic_balanced_stage2_no_thinking.py`
- `tests/test_agentic_differential_memory_experiment.py`
- `tests/test_agentic_final_review_hold_on.py`
- `tests/test_agentic_historical_memory_presentation_recovery_ab.py`
- `tests/test_agentic_stage2_current_turn_anchor.py`
- `tests/test_agentic_stage2_final_review_balanced.py`
- `tests/test_agentic_stage2_review_evidence_continuity.py`
- `tests/test_agentic_stage2_tool_evidence_prompt.py`
- `tests/test_agentic_stage_history_priorities.py`
- `tests/test_agentic_turn_artifacts_phase3a.py`
- `tests/test_agentic_universal_cache_prefix.py`
- `tests/test_audit2_checkpoint_classification.py`
- `tests/test_audit_shared_stage_request.py`
- `tests/test_jack_stage1_cache_stability.py`
- `tests/test_jack_universal_cache_stability.py`
- `tests/test_phase5_runtime_integration.py`
- `tests/test_phase7_live_integration.py`
- `tests/test_phase9_source_measurement_cost.py`
- `tests/test_retro_phase0_2_validation.py`

Full regression and specialist qualification required before merge.
