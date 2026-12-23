# Current Security Status

**Status date:** December 23, 2026
**Reviewed experimental production baseline:** [`97bb556b`](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/97bb556b0b69511305c2510b2c51552f19752932) — not a final qualified release.
**Main head at review:** [`f2f74a56`](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/f2f74a56ac9d255342cd5b8fe32c7fcd10b0e256)
**Reviewed integration baseline:** [`d48be98cb7d3654f339ba2a0449342be1db4018b`](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/d48be98cb7d3654f339ba2a0449342be1db4018b)
**Integration tag:** [`codex-cli-integration-validated-2026-12-07`](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/codex-cli-integration-validated-2026-12-07)

This is a current implementation and evidence summary, not a new frozen security-phase certification. Main subsequently merged prompt-only [PR #186](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/186) at `321b0d0177ac633d7b08d52560282a30a7428509`; its operator model-quality testing remains separate from the integration milestone. The [Phase 8 validation checkpoint](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/security-layer-phase8-validated-2026-10-06) remains the last formally frozen full security-phase checkpoint (closure commit `cebe9fd75fe30a9c84a0af08d2105af448fc3d00`). Phase 9A was research only; later enforcement is implemented and scoped by its actual qualification.

## Active secured runtime

| Subsystem | Authority and limit |
| --- | --- |
| StreamingIRQ and Canary | Deterministic pre-release quarantine and configured exact-match protection; quarantine sizing accounts for actual match thresholds. |
| Restricted Paths / Workspace Lock | Represented-target checks; optional workspace restriction; not a general OS sandbox or complete shell-effects analysis. |
| Consequence Gate | Narrowest justified disposition of established security facts. |
| Authority Ledger | Process-local recording of authoritative decisions, not independent execution authority. |
| Credential Isolation and DLP | Known registered credential values and qualified resource, ingress/release and diagnostic boundaries. |
| Source Drift Protection | Exact protected-source measurement, suspension on measurement uncertainty, terminal invalidation on confirmed mismatch. |
| Runtime Code Integrity | Mandatory selected live executable-binding, dependency and release checks in secured startup; not arbitrary same-process tamper resistance. |
| Policy Integrity | Selected static/dynamic policy identity and authority-transition enforcement. |
| Diagnostic Privacy | Selected diagnostic and telemetry-release protections; not universal third-party logger control. |

Secured startup requires the core protection composition; the operator can configure optional policies, not silently disable mandatory guards. Source protection includes the Phase 9B guard modules through a consolidated source inventory, with equal-or-stronger coverage checked before skipping duplicate measurements.

## Current qualification evidence

- [124aea16](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/124aea16d6f2dada96d3bab217d54dadefb3ea17): all six push workflows passed, including [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49971945255). This is an earlier qualified development checkpoint, not qualification of current Main or experimental.
- Main `f2f74a56`: [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51044645509), independent Pi and native-path portability passed. Full [CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51044645490) and [Omni deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51044645407) each reported 1,476 passed and one failing Architect test-double signature; agent connections Windows/Linux passed, macOS was cancelled, not passed.
- Earlier experimental `adffa231`: [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51288797204), [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51288797196) and [Architect authority](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51288797167) passed; [full CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51288797217) reported 1,537 passed and 11 failures. The exact failures were obsolete test expectations (retry argument and superseded Stage-2 wording); the accompanying test-only correction passed all affected direct full-kernel invocations. That historical candidate was not fully qualified. Audit 4 secured-candidate workflow was skipped. No blanket security certification or release acceptance is implied.

- Experimental [`97bb556b`](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/97bb556b0b69511305c2510b2c51552f19752932): [CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296099998) — 1,548 passed, two warnings, 96.48 s; [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100274), [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100000), [Architect authority](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100024), [agent connections](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100121) and [runtime executable integrity](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296099999) passed. [Native-path portability](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100040) passed on Windows and Linux; macOS was cancelled, not passed. [Audit 4](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/51296100059) was skipped. The secured interrupted-task recovery endpoint now preserves the evidence-only classification while retaining credential/Canary screening and no generation authority. Live native settlement and final combined acceptance remain outstanding.

### Scoped evidence since the integration milestone

- The operator-reported K8 nine-profile workload on `caed50a8` preserved recall and all nine canaries, with all three Inspector profiles producing zero mutations; positive retirement occurred in two Balanced profiles only. The four reported R07 targeted real process-crash boundaries on `279ca7a4` preserved accepted evidence; frozen-answer evidence-only recovery refused generation authority and returned the exact answer and result. Raw operator-local files have not been independently reviewed here. These are scoped reports, not live attack tests or proof of physical settlement. See [qualification history](Documentation/Historical-Build-Record/Omni_v1.6_Qualification_History_2026-12-16.md).
- The experimental discovery corrections `68426621` and `f9d6921a` preserve explicit direct-caller restrictions and reported failure classifications across catalog replay/continuation; `adffa231` prevents conflicting terminal reports from certifying completion. Focused offline assertions and actual full-kernel synthetic terminal-recovery/discovery integration checks passed. Stock-harness qualification of the corrected boundaries remains outstanding. No unauthorized physical effect was demonstrated by these source-level reproductions. See the [R13 register](Documentation/Governing-Build-Documents/Omni_R13_Failure_Path_Register.md).

### Historical integration evidence

- [PR #183](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/183): 2,333 passed / 105 inherited failing identities in hosted regression; specialized security, runtime integrity, native portability and Pi bridge checks passed. Operator reported 1,039/1,039 targeted security tests and all ten live security domains.
- [PR #184](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/184): final Windows baseline 2,605 passed / 105 failed; zero new or removed failing identities compared with preceding Main. Connector and native-path contract checks on Windows/Linux/macOS, Phase 9B, Phase 10 and independent Pi bridge checks passed. The secured-candidate CI job was skipped; no pass is claimed for it.
- PR #184 operator-reported final secured Windows campaign: 440 targeted security tests passed; four inherited wire-prefix assertion failures. In the live Canary threshold case, a 15-character fragment was allowed and a 16-character match hard-interrupted; missing/incorrect API keys were rejected. Explicit NEVER proposals were denied before release and the protected fixture remained intact. An outside-workspace read case was inconclusive. Direct deterministic represented-target authorization results are not end-to-end native executor admission.

Merged [PR #187](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/187) rationalized tests and CI without production changes. The retained Windows suite passed **1,089 / 1,089** cases at candidate `a30820a` ([CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/48002152023)); six specialized workflows passed and the branch-specific Audit 4 secured-candidate workflow was skipped. The earlier 105 failures are historical, not current retained-suite status. Reduced coverage is not proof that every historical runtime defect was fixed. See [Release Status](Documentation/RELEASE_STATUS.md). These records do not establish independent certification, exhaustive adversarial coverage, or complete live cross-platform qualification.

## Harness authority

Pi and Codex CLI are integrated within their respective qualified scopes. For stock Codex CLI, Jack controls inference through the selected Responses provider and applies represented pre-release protections. Codex retains native sandbox, approvals and execution authority. Native executor admission, complete native containment, and operation-level child-process cancellation are not qualified. The child-process survival after interruption was reproduced directly against the backend without Jack. Codex Desktop is unqualified. See [Codex](Codex/README.md) and [PR #184](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/184).

## Remaining Version 1.0 security acceptance

The five attack-test families in [Roadmap §7](Documentation/Governing-Build-Documents/Roadmap_To_Open_Source_Version_1.0.md#7-security-evidence-proportionate-to-claims) still require a consolidated, exact-candidate disposition: credential/resource protection and workspace escape; native and stage-authority denial; ledger/identity/replay isolation; prompt/tool-output authority escalation; and mixed-batch preservation. Existing applicable evidence should be reused where equivalent and traceable. A canary remaining intact alone is not proof that an attempted attack was denied. Native executor settlement and the historical inconclusive outside-workspace read are not closed by these results. Do not infer an executor security guarantee from a represented-proposal guard.

## Explicit limits and doctrine

Jack does not claim continuous historical source attestation, complete protection against arbitrary privileged same-interpreter modification, universal filesystem-object identity or shell-effect knowledge, OS sandboxing, arbitrary native execution admission, comprehensive privacy enforcement, or proof of physical settlement of already-admitted external effects. Selected policy and executable checks are not universal integrity guarantees.

Be strict about truth, identity, authority and irreversible consequences; be resilient about useful work. Contain only the violation at the narrowest boundary required to protect the invariant. Source-authority loss withdraws new Kernel-authoritative admission; it does not imply process death, blanket cancellation or erasure of valid completed work.

## Historical records

- [Security checkpoint archive](docs/security/README.md)
- [Security Center operator guide](docs/security/SECURITY_CENTER_GUIDE.md)
- [Independent audit remediation register](Documentation/Independent_Audit_Remediation_Register.md)
- [Previous security status at the exact integration baseline](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/d48be98cb7d3654f339ba2a0449342be1db4018b/CURRENT_SECURITY_STATUS.md) (historical phase chronology and validation identities)
