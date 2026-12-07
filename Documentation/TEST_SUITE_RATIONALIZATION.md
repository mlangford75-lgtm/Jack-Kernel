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
