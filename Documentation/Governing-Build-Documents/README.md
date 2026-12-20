# Governing Build Documents

This is the active engineering governance section for Jack Kernel, not the historical paper archive and not a claim about released features.

Start with the permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md). It applies to every branch, agent, contributor and build program. It must never be removed during build closure or documentation cleanup.

## Current program — Omni v1.7, focused completion and UATE

**Binding owner directive (December 19, 2026):** [Omni v1.7 — Focused Completion, Evidence-Driven Engineering and Universal Adaptive Tool Exposure](Jack_Kernel_Omni_Whitepaper_v1.7.md) is the active execution and closure whitepaper. The owner-approved [UATE requirements (§19)](Jack_Kernel_Omni_Whitepaper_v1.7.md#19-universal-adaptive-tool-exposure-uate--binding-owner-approved-requirement) are mandatory within the existing cross-harness compatibility and final acceptance packages. Preserve the four core capabilities where authorized; use per-harness native tool-name mappings and runtime-generated tool lists, reliable discovery, shared ACG and actual native authority. No broader feature program is authorized. Read it first, together with the permanent philosophy above. Freeze scope; distinguish proven production defects, missing approved behavior, implemented-but-unqualified work, actual external limitations and conditional/deferred work. Do not pursue speculative edge cases, create unnecessary machinery or repeatedly redesign functioning code. Controlled safe live testing may begin on the qualified baseline before formal P0 closure. All mandatory technical and release obligations remain binding; v1.5 is incorporated by reference as the retained technical baseline, including earlier bodies and audit evidence. No separate program or independent subsystem is authorized; the bounded UATE addition reuses existing mediation, ACG and authority infrastructure. OPT-01 remains explicitly deferred on its original terms.

**Current completion directive (December 17, 2026, retained and amended December 19):** Follow the [approved remaining completion sequence in Omni v1.7 §5](Jack_Kernel_Omni_Whitepaper_v1.7.md#approved-remaining-completion-sequence--december-17-2026), including UATE in package 2 and package 6. Close P0 first (R07/R06/R03 and related terminal/accounting/resilience obligations); qualify stock harness interfaces in parallel where safe; finish Dynamic Reasoning/PCA/BCI and Context Monitor; complete Coder-Hybrid and Debugger lifecycle; perform dependency-proven retirement; then finish combined acceptance and release closure. Preserve established Agentic, Inspector and Coder cognition absent demonstrated defects. Endless Context is separate; CPU optimization and OPT-01 remain deferred. The detailed original obligations remain binding. Current development baseline and evidence are tracked in [Release Status](../RELEASE_STATUS.md), with qualification history in the [separate non-governing record](../Historical-Build-Record/Omni_v1.6_Qualification_History_2026-12-16.md).

### Earlier checkpoints — historical evidence, not current build instructions

**December 15 evidence update:** The [separate historical record](../Historical-Build-Record/Omni_v1.6_Qualification_History_2026-12-16.md) preserves the earlier evidence section that separates repository-verifiable test behavior from private campaign leads, identifies local evidence locations, and records the R13/K7/ACG correction. Unsupported aggregate live claims are not published. All unfinished obligations remain binding.

**Main promotion (December 15):** The owner authorized promotion of [e354721d](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/e354721db6b844e343e5fd8403aaab12b285f8f8), with identical qualified production contents to [a452709c](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/a452709caaee4ccac43fafa72ab105afda09496f). Omni v1.6 [section 9](Jack_Kernel_Omni_Whitepaper_v1.6.md#9-main-baseline-and-release-authority) records the distinct Main-promotion and final-release milestones. JF-01 is implemented with deterministic evidence; JF-V2-01 has a documented upstream correction. Targeted operator reports remain private and are not repository-reproducible qualification. See the separate historical record. The versioned Main baseline passed all six workflows. [Exact deterministic evidence](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789245): 1,401 passed, zero failures. Development version at that checkpoint: v0.5.0-dev.1; see [section 11](Jack_Kernel_Omni_Whitepaper_v1.6.md#11-versioning). All unfinished technical and release obligations remain binding; no package release or Omni closure is claimed.

Historical verified production checkpoint: [08deb5c6](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/08deb5c6964979917daf5ff90114a0ca1e6a304f), all three existing qualification workflows passed ([deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49422559665), [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49422559794), [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49422559714)). This is not live qualification or release approval.

**K8 live-evidence amendment:** The retained v1.6 section C (now active in v1.7) governs memory-assisted retirement of successful ordinary local work using existing committed M/E, with Flash lossless and unique/uncertain evidence protected. Candidate [3449580c](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/3449580cbb5228f494abfc87313696eea58fc0ab): [deterministic](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49429462673) IN PROGRESS; [combined security](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49429462666) FAILURE; [independent Pi](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49429462878) PASS. Status IMPLEMENTED — VALIDATE; repeat the existing Agentic and Inspector workloads before claiming closure. No new recovery infrastructure or broader scope.

| Package | Priority 0 requirements |
| --- | --- |
| A — Universal protocol resilience | R01 unavailable vision; R02 completion-reason semantics; R03 structured outputs and sequential tool restrictions; R04 restricted Responses tool catalogs |
| B — Accurate command authority | R05 command-specific operand interpretation |
| C — Durable task continuity | R06 model-independent task continuity, receiving inference qualification and model rediscovery; R07 orphaned tool evidence and restart continuity; R13-27 authenticated incomplete-handoff continuity |
| D — Proportional cognitive recovery | R08 Architect handoff; R09 tools-off stage recovery; R10 empty and incomplete generation; R11 tool-free Debugger; R13-25 operational stall awareness; R13-26 role-aware ACG |
| E — Security configuration resilience | R12 short-credential/Canary collision resolution without weakening DLP |
| System-wide closure | [R13 failure-path audit register](Omni_R13_Failure_Path_Register.md): complete remaining consequential failure-family dispositions under v1.7; no indefinite resweeps or speculative repairs |

**Required:** apply the permanent Jack Building Philosophy. Audit findings are investigative input, not implementation authority. Fail closed on unauthorized effects, preserve safe work and evidence without granting unproven authority, normalize legitimate variation, retain stage and budget contracts, and bound recovery without replaying effects. Genuine security exposure containment remains immediate. Within Priority 0, respect kernel/security/universal/agent dependencies. Retain all original requirements until evidenced disposition; implemented work awaiting validation is not missing implementation. No merge or release without independent qualification and explicit owner approval.

### Retained governing baseline

| Governing document | Scope | State |
| --- | --- | --- |
| [Jack Kernel Omni v1.6 — focused completion](Jack_Kernel_Omni_Whitepaper_v1.6.md) | Prior complete execution and closure policy | Superseded by v1.7; all unfinished obligations retained, amended only by explicit owner policy |
| [Jack Kernel Omni v1.5 — full text edition](Jack_Kernel_Omni_Whitepaper_v1.5.md) | Complete retained technical baseline including deferred OPT-01 | Incorporated into v1.7 through v1.6; execution strategy superseded, technical requirements retained |
| [Jack Kernel Omni v1.4 — full text edition](Jack_Kernel_Omni_Whitepaper_v1.4.md) | Mandatory operational stall awareness, role-aware ACG and incomplete-handoff continuity | Superseded by v1.5; entire text and all unfinished obligations retained |
| [Jack Kernel Omni v1.3 — full text edition](Jack_Kernel_Omni_Whitepaper_v1.3.md) | Model-independent task continuity, original Priority 0 and corrective audit | Superseded by v1.4; entire text and all unfinished obligations retained |
| [Jack Kernel Omni v1.2 — full text edition](Jack_Kernel_Omni_Whitepaper_v1.2.md) | Original 33-page P0 program; retained source and evidence | Superseded by v1.3 and v1.4; obligations remain binding as clarified |
| [Jack Kernel Omni v1.1 — full text edition](Jack_Kernel_Omni_Whitepaper_v1.1.md) | Unified completion and release program; PR #188; SCI, PCA, BCI, ACG, K8, 15 backend families and all five harness families | Active; implementation and qualification outstanding |

The full 25-page Omni v1.1 text is reproduced from the December 13, 2026 PDF. The PDF is the original formatted source; its binary is pending upload to this directory as `Jack_Kernel_Omni_Whitepaper_v1.1.pdf`. Source PDF SHA-256: `1508b86aba99955bf7596ef3601a7816e1d4654a1e3a14f21f33bbe7197c7288` (364,405 bytes). The text edition does not replace the source's visual formatting.

Historical source deterministic reference: [bb332b46](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/bb332b465f1acd453e0d6f8c2f7d31ee81ecc13d), [1,370 passed, 0 failed, 2 warnings, 72.75 s](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49233306113). R13-25–27 were new OPEN implementation obligations at that checkpoint, not qualified by that run; consult subsequent register entries and v1.6 for current disposition. Combined security and live qualification remain outstanding.

Historical deterministic candidate reference: [f22a5696](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/f22a56962eb8184b53d9aec91bf26ba2cfae92cd), [1,344 passed, 0 failed](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49169641124). The v1.3 model-independence corrective audit remains OPEN. Green CI does not establish live qualification.

Earlier candidate reference: [c41e4d7e](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/c41e4d7e11246086057695e6db5916e365aa4974), 1,254 passing regression tests, six successful specialized workflows, two skipped audit workflows. This is a dated experimental baseline, not the current Main release and not live backend/harness qualification.

## Lifecycle

- Add only owner-approved, active governing work plans, completion whitepapers or binding build orders. A document describes scope, acceptance criteria, dependencies, known limitations and evidence anchors.
- Identify the authoritative version for each active program. Keep historical or superseded versions distinguishable; do not create competing active documents.
- Reconcile new findings against existing obligations. Do not remove unfinished work without a recorded, justified disposition and owner approval.
- Use exact source, test and live qualification evidence. An implementation commit or passing CI alone does not close a release program.
- After formal closure, archive the completed governing document in [Historical Build Record](../Historical-Build-Record/README.md), update this index and preserve the evidence/decision lineage. Do not leave completed plans masquerading as current instructions.
- The permanent Building Philosophy and this active-document index survive every closure. Neither completion nor cleanup authorizes their deletion.

When no build program is active, retain this directory and index with an explicit no-active-program status.
