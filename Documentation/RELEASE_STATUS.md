# Release and Development Status

**Reviewed December 17, 2026.** Published packages, Main development baselines and final Omni release closure are distinct.

| Track | Status |
| --- | --- |
| Published package | [v0.1.1 Audit Remediation](https://github.com/mlangford75-lgtm/Jack-Kernel/releases/tag/v0.1.1-audit-remediation), September 15, 2026. |
| Qualified Main production baseline | [124aea16](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/124aea16d6f2dada96d3bab217d54dadefb3ea17), agent corrections promoted December 16; all six automated workflows passed. Subsequent completion-plan updates are documentation-only. |
| Integration milestone | [December 7 Codex tag](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/codex-cli-integration-validated-2026-12-07); scoped qualification, not a packaged release. |
| Current runtime version | **v0.5.0-dev.1** — Main development checkpoint, not a packaged release. |
| Development | [PR #188](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/188), merged; Omni v1.7 remains active, v0.5 not packaged or finally qualified. |

Historical PR #187 evidence: the retained Windows suite passed **1,089 / 1,089** cases (61.16 seconds, two warnings; [CI evidence](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/48002152023)). Six specialized workflows passed: Pi bridge, native portability, Architect authority, combined security/privacy, executable integrity and connection contracts. Historical Audit 4 secured candidate workflow was skipped. PR #187 changed tests and CI, not production. The older 2,605/2,710 baseline is historical; reduced test count does not establish identical coverage or prove all historical defects were fixed.

## Development program

The owner-approved [remaining completion sequence](Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md#approved-remaining-completion-sequence--december-17-2026) governs the work: P0 closure; cross-harness qualification in parallel where safe, including the newly approved UATE requirements (implementation and live qualification pending); Dynamic Reasoning/PCA/BCI and passive context observation; remaining Coder-Hybrid and Debugger lifecycle; dependency-proven retirement; final combined acceptance. Existing cognition is not to be redesigned absent a demonstrated material defect or mandatory missing behavior. Endless Context is separate from Omni; OPT-01 and CPU optimization remain deferred. This is a completion plan, not a qualification or release claim.

| Workstream | Objective |
| --- | --- |
| [Inspector](INSPECTOR.md) | Agentic-derived read-only authority, research and recovery. |
| Architect / Coder | Shared guarded inspection, proportional recovery, independent verification. |
| [Dynamic Reasoning v1.4](DYNAMIC_REASONING.md) | Independent context-relative reasoning/output allowances; qualified native rolling and conventional fallback. |
| [Adaptive Corrective Guidance](ADAPTIVE_CORRECTIVE_GUIDANCE.md) | Actual stage/catalog message and evidence-driven correction, not new authority or another reasoning stage. |
| Coder One-Shot Max (retired) | No new runtime startups; historical records and shared Architect/Coder infrastructure preserved. |
| [Completed-turn evidence retirement](EVIDENCE_RETIREMENT.md) | Authenticated commit, exact recoverability and preservation of consequential evidence. |
| Resilience and security | Audit closure, secure identity, multimodal evidence, recovery and native streaming. |
| Compatibility | Pi, Codex, OpenCode, JanAI and Odysseus/PewDiePie; distinct CLI/Desktop evidence where applicable. |

The earlier experimental checkpoint [3ca28251](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/3ca282519e26abb20ec7e2472339a3d8b1680592) had [CI failures](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/48951964731); this is historical evidence. The ACG correction a452709c passed [deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528715079), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528714913) and [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528714922). Private exploratory campaigns and targeted operator reports informed these investigations; raw evidence and runners are not in this repository. See the [separate historical qualification record](Historical-Build-Record/Omni_v1.6_Qualification_History_2026-12-16.md) for evidence boundaries and locations. Python 3.14.11 is the recommended runtime and CI pin. All outstanding Omni obligations remain; no five-harness or beyond-context live qualification claim.

## v0.5.0-dev.1 — development milestone, December 15, 2026

Versioned source checkpoint recognizes the major post-v0.1.1 upgrade: Inspector and role isolation, Architect/Coder continuity, source-only retrospective memory, authenticated tool evidence retirement, proportional recovery and ACG, stronger runtime ownership and security, Python 3.14.11 runtime maintenance, and the common Context Monitor measurement path. These capabilities retain their individual qualification limits; universal live retained-context measurement and Dynamic Reasoning native backend qualification remain open.

Versioned checkpoint [a0408d5a](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a0408d5af32524ea3ef1d85089563b69e54f3ee9) (v0.5.0-dev.1): all six workflows passed: [Main CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789222), [Omni deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789245), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789314), [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789179), [agent connections](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789277), and [native path portability](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789237). The Omni deterministic job reported **1,401 passed, zero failures, two warnings, 92.43 s**. Native-path qualification passed including macOS. This is the pinned repository-verifiable automated evidence, not comprehensive live qualification. No numerical private campaign results are included. No packaged release, universal acceptance or Omni closure is implied.

Release requires a pinned qualified candidate, disposition of mandatory defects, compatibility and limitations, migration notes, checksums and owner approval.

[Security status](../CURRENT_SECURITY_STATUS.md) · [Test-suite rationale](TEST_SUITE_RATIONALIZATION.md) · [Releases](https://github.com/mlangford75-lgtm/Jack-Kernel/releases)
