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
