# Governing Build Documents

This is the active engineering governance section for Jack Kernel, not the historical paper archive and not a claim about released features.

Start with the permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md). It applies to every branch, agent, contributor and build program. It must never be removed during build closure or documentation cleanup.

## Current program — Omni v1.5, Priority 0

**Binding owner directive (December 13, 2026):** Architectural Resilience and Proportional Enforcement is mandatory, highest-priority and release-blocking. Correct the failures discovered from unavailable vision onward before unrelated development or Inspector live qualification. The owner-directed [Omni v1.5 governing text edition](Jack_Kernel_Omni_Whitepaper_v1.5.md) is the current governing revision. It retains v1.4 in full and adds only OPT-01, a deferred, non-mandatory Coder prompt-prefix optimization candidate. Investigation is prohibited until all existing Omni work has been completed or formally dispositioned and all applicable original-program validation is complete; implementation requires a subsequent owner decision. OPT-01 is not a release blocker and does not alter existing build order. It adds mandatory Universal Operational Stall Awareness, role-aware ACG and authenticated Incomplete-Handoff Continuity (R13-25–27), without removing any earlier work. It preserves v1.2 Priority 0 and all prior obligations while clarifying model-independent task continuity: Jack owns authenticated tasks and effects; model-specific identity is for inference provenance, capability and accounting, not task authority. Read v1.5, including the complete retained v1.4 and v1.3 bodies and corrective audit, before implementation or qualification. The v1.2 original formatted PDF remains pending publication; v1.5 is a revised text edition, not a new formatted PDF. This index is not a replacement whitepaper.

| Package | Priority 0 requirements |
| --- | --- |
| A — Universal protocol resilience | R01 unavailable vision; R02 completion-reason semantics; R03 structured outputs and sequential tool restrictions; R04 restricted Responses tool catalogs |
| B — Accurate command authority | R05 command-specific operand interpretation |
| C — Durable task continuity | R06 model-independent task continuity, receiving inference qualification and model rediscovery; R07 orphaned tool evidence and restart continuity; R13-27 authenticated incomplete-handoff continuity |
| D — Proportional cognitive recovery | R08 Architect handoff; R09 tools-off stage recovery; R10 empty and incomplete generation; R11 tool-free Debugger; R13-25 operational stall awareness; R13-26 role-aware ACG |
| E — Security configuration resilience | R12 short-credential/Canary collision resolution without weakening DLP |
| System-wide closure | [R13 failure-path audit register](Omni_R13_Failure_Path_Register.md): inventory all fatal termination, discarded work, rejected continuations and capability restrictions; justify or correct each with evidence |

**Required:** apply the permanent Jack Building Philosophy. Audit findings are investigative input, not implementation authority. Fail closed on unauthorized effects, preserve safe work and evidence without granting unproven authority, normalize legitimate variation, retain stage and budget contracts, and bound recovery without replaying effects. Genuine security exposure containment remains immediate. Within Priority 0, respect kernel/security/universal/agent dependencies. Keep all original Omni work open until disposition; no merge or release without independent qualification and explicit owner approval.

### Retained governing baseline

| Governing document | Scope | State |
| --- | --- | --- |
| [Jack Kernel Omni v1.4 — full text edition](Jack_Kernel_Omni_Whitepaper_v1.4.md) | Mandatory operational stall awareness, role-aware ACG and incomplete-handoff continuity | Superseded by v1.5; entire text and all unfinished obligations retained |
| [Jack Kernel Omni v1.3 — full text edition](Jack_Kernel_Omni_Whitepaper_v1.3.md) | Model-independent task continuity, original Priority 0 and corrective audit | Superseded by v1.4; entire text and all unfinished obligations retained |
| [Jack Kernel Omni v1.2 — full text edition](Jack_Kernel_Omni_Whitepaper_v1.2.md) | Original 33-page P0 program; retained source and evidence | Superseded by v1.3 and v1.4; obligations remain binding as clarified |
| [Jack Kernel Omni v1.1 — full text edition](Jack_Kernel_Omni_Whitepaper_v1.1.md) | Unified completion and release program; PR #188; SCI, PCA, BCI, ACG, K8, 15 backend families and all five harness families | Active; implementation and qualification outstanding |

The full 25-page Omni v1.1 text is reproduced from the December 13, 2026 PDF. The PDF is the original formatted source; its binary is pending upload to this directory as `Jack_Kernel_Omni_Whitepaper_v1.1.pdf`. Source PDF SHA-256: `1508b86aba99955bf7596ef3601a7816e1d4654a1e3a14f21f33bbe7197c7288` (364,405 bytes). The text edition does not replace the source's visual formatting.

Current source deterministic reference: [bb332b46](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/bb332b465f1acd453e0d6f8c2f7d31ee81ecc13d), [1,370 passed, 0 failed, 2 warnings, 72.75 s](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49233306113). R13-25–27 are new OPEN implementation obligations, not qualified by that run. Combined security and live qualification remain outstanding.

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
