# Jack Endless Context — Aku-Informed Engineering Guidance

**January 2, 2027 | The Jack Project | Companion engineering guidance**

**Status:** Owner-directed guidance for future Endless Context development and qualification. This records transferable lessons from reported Aku live testing. It is not a production implementation, independent audit of Aku's run artifacts, amendment to Omni, authorization to begin implementation, or additional Jack Version 1 release gate.

**Governing references:** [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md), [Endless Context v2.0](Jack_Endless_Context_Whitepaper_v2.0.md), [EC-0 v1.1](Jack_Endless_Context_Backup_Whitepaper_v1.1.md). Existing qualified cognitive contracts and owner-approved continuation behavior remain authoritative.

## 1. Purpose

Aku has demonstrated useful file-backed task continuation across finite inference windows. Jack's objective is broader: persistent, authenticated cognition and historical evidence that remain selectively accessible to a finite receiving context.

**Aku provides practical evidence that work can outlive a context window. Jack must establish that cognition and its supporting evidence can outlive a context window.**

Transfer engineering lessons, not Aku's entire runtime. Aku is a model-directed harness; Jack is an intelligence kernel. A Jack-connected model must not be responsible for implementing the infrastructure that preserves its own cognition.

## 2. Reported empirical foundation

These observations come from developer-reported live Aku runs in project discussions, not a new inspection of the local journals or an independent replication. Preserve the original run artifacts and configurations for later empirical publication.

| Reported run / candidate | Observation | Interpretation |
| --- | --- | --- |
| Four-book marathon, 20270102-041605-399eb1, [Aku 1809be8](https://github.com/mlangford75-lgtm/Aku/commit/1809be8) | 2-bit 27B local model; 32K configured context; dedicated vision; 19 clean handoffs (18 safety-net, 1 stage boundary); zero pauses or manual resumes; four manuscripts totaling 18,707 prose words, 66 SVGs, five HTML pages, live scope/footer changes, and Auto-Critic PASS; 171.6 minutes active work | Reported multi-window production and redirect durability under a constrained model. Not proof of efficiency superiority, perfect factual accuracy or exact historical recall. |
| Qualification copy 20261231-230242-921ced-qual, [Aku 27718a0](https://github.com/mlangford75-lgtm/Aku/commit/27718a0) | Reconstruction of a reported 73,326-token history exceeded the receiving window; recovery began from authoritative task and preserved frontier at about 5.5K / 32K | Supports admission checks and bounded recovery. Not proof that all prior conversational details were retained or recoverable. |
| Earlier marathon iterations | Truncated handoff tool calls, missing fresh frontier files, overwritten scope redirects, repeated verification, resume offset replay and large review payloads caused recoverable failures or pauses | Concrete failure classes to avoid. A safe pause preserving work is not equivalent to successful continuation. |
| RTX 5090 specification run 20270102-081841-b7cd6d | 128K configured context, one clean handoff, 57m57s, completed two-page artifact, no Auto-Critic or manual interventions; reported 3.38M main input tokens | Productive continuity at larger windows, but logical cumulative input is not actual prefill cost. Cache behavior, model reasoning and repeated verification require separate accounting. |

No matched controlled Jack/Aku or Pi comparison is established here. Do not attribute all progress to the harness, extrapolate time savings, or use an Auto-Critic verdict as an independent benchmark score.

## 3. Transferable implementation principles

1. **Preserve before selecting.** Retain authorized original evidence, completed answers, accepted tool receipts, current task authority and eligible native reasoning artifacts before changing the active projection. Retirement is not archival deletion.
2. **Prepare before exhaustion.** Use actual rendered input, observed generation requirements, backend capacity and relevant uncertainty to prepare successors at valid inference boundaries. Reserve adequate headroom. Do not shorten approved rolling Coder generation merely because cumulative generation exceeds the physical window.
3. **Separate identity from checkpoint content.** The kernel owns session, role, task, authority, active instructions and accepted evidence. A generated checkpoint cannot replace these or revive superseded instructions. Preserve chronological corrections and additive user changes.
4. **Make recovery bounded and honest.** Never execute incomplete tool calls. Distinguish truncation, incomplete checkpoint, unavailable evidence and genuine completion. Avoid repeated identical exhausted requests. Where authorized and supported, use a bounded recovery projection or compatible auxiliary model; otherwise preserve state and pause with a precise reason. No silent lossy reset.
5. **Selective retrieval rather than compulsory ingestion.** Keep historical artifacts accessible by deterministic identity, chronology, lexical search and source-range reads. Restore relevant evidence on demand. Optional semantic enrichment or isolated research must justify its cost and preserve provenance.
6. **Do not repeatedly summarize by default.** Preserve originals and use attributed checkpoints as navigation aids, not replacement truth. Compaction of summaries alone can obscure corrections and exact facts. A checkpoint is not Agentic Memory.
7. **Measure actual cost.** Distinguish active context length, cumulative logical input, reported cached/prefill tokens, output and reasoning, retrieval cost, wall time and auxiliary inference. Unknown usage is unknown, not zero. Preserve segment and cumulative accounting across restarts without double counting.
8. **Respect model and role independence.** A new inference context or same-model consultation does not inherit authority merely because weights are identical. Bind receiving role and evidence projection deterministically. Retrieved history is evidence, not a new system instruction.

## 4. Application to the existing roadmap

| Existing phase | Aku-informed guidance (not additional release requirements) |
| --- | --- |
| EC-0 — governed fallback | Preflight receiving context; preserve originals and authority first; use bounded attributed checkpoint generation and recovery. Maintain approved Coder continuation, eligible native-reasoning pruning and validated thinking-off auxiliary compaction. Never renew an allowance or create a new user turn through compaction. |
| EC-1 — identity and capture | Retain exact source identities, chronology, role, accepted authority, partial outcomes and settled artifacts through restart. Keep user changes separate from model summaries. |
| EC-2 — deterministic history | Implement stable-ID, range, chronological and lexical retrieval first. Source-backed exact recall and correction visibility take priority over embeddings and extra inference. |
| EC-3 — model-facing access | Expose minimal discoverable historical access only to eligible roles through qualified harness adapters. Return bounded, attributed receipts without promoting historical instructions or mixing roles. Preserve native tool interactions and compatibility. |
| EC-4 — Virtual Context | Select useful historical evidence into an admitted receiving context while preserving protected anchors, K8 timing, authority, originals and applicable caching behavior. Demonstrate productive continuation and remote exact recall. |

EC-5 through EC-7 remain optional enhancements evaluated under the primary whitepaper, not prerequisites to the first useful baseline.

## 5. Jack-specific boundaries

Preserve the existing qualified Agentic Memory contract: current-turn distillation of native reasoning only, not growing historical summaries or replacement source evidence. Preserve frozen A1, authenticated tool receipts, stage/role isolation, protected orientation, source-only memory contracts, user authority, K8 timing, accounting and model-independent task continuity.

EC-0's derived H checkpoint is not U/M/A1/E history or Agentic Memory. Do not expose new privileges to protected Architect, Inspector, Debugger or other restricted roles through remembered instructions. Never treat a tool result or model-authored file as authority.

Jack may cooperate with Aku as an independently authorized execution resource and retrieve relevant accepted artifact references. Aku retains its own session, workspace and execution ownership. Jack must not require Aku's filesystem layout, .next_window trigger, Bash-only interface, planning checklist or model-maintained frontier for its own continuity. FauxNet supplies external reference evidence, not the authoritative historical record of a Jack session.

Reuse existing kernel infrastructure wherever feasible. No new supervisory model, mandatory embeddings, fixed summary cadence, fixed compression ratio or blanket handoff threshold is prescribed.

## 6. Proposed evidence-led qualification

Use the existing roadmap and a frozen comparison baseline. Begin with a bounded model window, original evidence capture, recoverable exact historical retrieval and honest failure handling. Extend to longer workloads only where they add useful evidence.

Suggested capstone (illustrative, not an acceptance quota): a 32K local reasoning model, progressively accumulated history approaching one million tokens, substantive project work, explicit changes to the user's objective, older exact decisions and evidence needed for later steps, interruptions and model replacement. Demonstrate recovery of selected historical facts and accepted artifacts without loading the entire conversation.

Compare matched task, model, template, settings, harness, hardware and endpoint against the applicable established rolling/EC-0 baseline. Independently evaluate artifacts and exact historical source checks. Report total time, correctness, coverage, retrieved evidence, active context peaks, actual available cache/prefill usage, auxiliary inference and recovery. Distinguish manual repairs from autonomous continuation. Unexercised capabilities are not passes.

Negative controls: superseded requests, fabricated or conflicting historical claims, role-conflicting recorded instructions, missing/corrupt or removed artifacts, incomplete compaction, oversize receiving projections, interruption during settlement and restart accounting. Verify useful prior work is not lost, completed external effects are not replayed, and memory is never invented. Test ordinary short work separately; avoid imposing long-task machinery when unnecessary.

## Conclusion

Aku reduces uncertainty about the feasibility of durable task continuity while revealing concrete failure modes and remaining efficiency questions. Jack's stronger promise—authenticated, model-independent, selectively accessible cognition over a long lifetime—still requires its own implementation and qualification.

**Preserve useful work and evidence. Keep active context proportionate. Let intelligence remain free within the user's authority.**
