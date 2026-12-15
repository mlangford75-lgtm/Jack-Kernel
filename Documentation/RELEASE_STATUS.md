# Release and Development Status

**Reviewed December 15, 2026.** Published packages, Main development baselines and final Omni release closure are distinct.

| Track | Status |
| --- | --- |
| Published package | [v0.1.1 Audit Remediation](https://github.com/mlangford75-lgtm/Jack-Kernel/releases/tag/v0.1.1-audit-remediation), September 15, 2026. |
| Main development baseline | [e354721d](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/e354721db6b844e343e5fd8403aaab12b285f8f8), promoted December 15; identical tree to [a452709c](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a452709caaee4ccac43fafa72ab105afda09496f), all three candidate qualification gates passed. |
| Integration milestone | [December 7 Codex tag](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/codex-cli-integration-validated-2026-12-07); scoped qualification, not a packaged release. |
| Development | [PR #188](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/188), merged; Omni v1.6 remains active, proposed v0.5 milestone not packaged or finally qualified. |

Historical PR #187 evidence: the retained Windows suite passed **1,089 / 1,089** cases (61.16 seconds, two warnings; [CI evidence](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/48002152023)). Six specialized workflows passed: Pi bridge, native portability, Architect authority, combined security/privacy, executable integrity and connection contracts. Historical Audit 4 secured candidate workflow was skipped. PR #187 changed tests and CI, not production. The older 2,605/2,710 baseline is historical; reduced test count does not establish identical coverage or prove all historical defects were fixed.

## Development program

| Workstream | Objective |
| --- | --- |
| [Inspector](INSPECTOR.md) | Agentic-derived read-only authority, research and recovery. |
| Architect / Coder | Shared guarded inspection, proportional recovery, independent verification. |
| [Dynamic Reasoning v1.4](DYNAMIC_REASONING.md) | Independent context-relative reasoning/output allowances; qualified native rolling and conventional fallback. |
| [Adaptive Corrective Guidance](ADAPTIVE_CORRECTIVE_GUIDANCE.md) | Actual stage/catalog message and evidence-driven correction, not new authority or another reasoning stage. |
| [One-Shot Max](DYNAMIC_REASONING.md#one-shot-max) | Thinking Architect and Coder, no retrospective memory; same-task continuation and fresh-context retirement. |
| [Completed-turn evidence retirement](EVIDENCE_RETIREMENT.md) | Authenticated commit, exact recoverability and preservation of consequential evidence. |
| Resilience and security | Audit closure, secure identity, multimodal evidence, recovery and native streaming. |
| Compatibility | Pi, Codex, OpenCode, JanAI and Odysseus/PewDiePie; distinct CLI/Desktop evidence where applicable. |

At the earlier reviewed experimental commit [3ca28251](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/3ca282519e26abb20ec7e2472339a3d8b1680592), [CI](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/48951964731) reported 1,235 passed and two failed. Architect authority also failed; five specialized workflows passed and two Audit 4 workflows were skipped. Subsequently a 1,200-task/12-runtime scoped Pi campaign completed with zero recorded hard failures or Inspector fixture mutations on 845a7008; the ACG upgrade a452709c passed [deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528715079), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528714913), and [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49528714922). Main integration retained the exact qualified tree; fresh integration checks were initiated. The second 1,200-case campaign and targeted live HTTP verification are recorded in [Omni v1.6 section 8.6](Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.6.md#86-second-campaign-and-targeted-closure-evidence-december-15-2026). JF-01 is scoped-qualified; the upstream Python 3.14.6 listener failure was reproduced and its Python 3.14.11 correction passed targeted stress validation. Python 3.14.11 is now the recommended runtime and CI pin; full updated-baseline CI remains to be established. Other Omni obligations remain open. No live five-harness or beyond-context qualification is claimed.

Release requires a pinned qualified candidate, disposition of mandatory defects, compatibility and limitations, migration notes, checksums and owner approval.

[Security status](../CURRENT_SECURITY_STATUS.md) · [Test-suite rationale](TEST_SUITE_RATIONALIZATION.md) · [Releases](https://github.com/mlangford75-lgtm/Jack-Kernel/releases)
