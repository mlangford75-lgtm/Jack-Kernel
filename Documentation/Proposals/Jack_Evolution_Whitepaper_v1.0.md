# Jack Evolution — Governed Continuous and Recursive Self-Improvement

**Version:** 1.0 | **Date:** December 26, 2026
**Status:** Proposed post-Version 1 research architecture; not implemented or qualified as a complete system.
**Authority:** [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md), particularly §6.2, Kernel Responsibility Principle.
**Repository baseline reviewed:** `346d203e62212eb80f5e3573d91c744c4f73aed9` (Main).
**Scope:** Model-independent environmental learning, frontier-assisted local-model improvement, governed empirical evaluation and reversible knowledge admission.

*Jack Kernel — Programmable Cognition, Deterministic Control.*

## Abstract

An inference system's realized capability depends on more than the intelligence of its generative model. A capable model may repeatedly encounter unfamiliar APIs, unavailable tools, poor environmental information, inefficient context projections or operational failures. Replacing that model with a larger one does not necessarily correct the underlying infrastructure.

Jack Evolution proposes an optional, offline-from-the-serving-path improvement process coordinated by Jack. A dedicated local model performs authorized tasks. A frontier model, or another suitable cognitive resource, periodically examines selected evidence, identifies causes of failure and consequential discoveries, proposes targeted improvements and designs discriminating experiments. Jack binds each investigation to its authorized objective, isolates candidates, records observed outcomes, and governs evaluation and admission. Independent tests and authorized reviewers, not the proposing model, determine whether a candidate warrants promotion.

Improvement is directed at external, inspectable artifacts: verified knowledge, scoped procedures, environmental guidance, capability integration, and separately authorized infrastructure changes. Model weights need not change. A subsequent compatible model may inherit these improvements without inheriting another model's reasoning transcript or operational authority.

The primary hypothesis is that accumulating independently verified environmental improvements raises realized task performance for a fixed model at acceptable total cost. A second, more ambitious hypothesis is that the improvement process itself can become more effective under externally protected evaluation and owner-controlled governance. Neither hypothesis is established by this paper.

## 1. The research question

Can an inference kernel coordinate a dedicated local model and an intermittently available frontier model in a productive, measurable cycle of improvement without allowing either model to redefine what counts as success, acquire new authority, or degrade the current system?

This extends the author's *The Disposable Library* design (§6.7, Self-improvement loop) and the earlier Jack Evolution selective-memory concept referenced in Endless Context §15. It generalizes the loop beyond retrieval while preserving the original distinction between episodic history and verified reusable knowledge.

The central proposition is that **cognition is a replaceable resource; verified improvements in its operating environment need not be**. The model makes judgments. The harness owns interaction and native execution. Jack governs mediated activity, identity, evidence, continuity, resource policy and admission at qualified boundaries. An operating system and the actual executor retain responsibility for process, filesystem and network enforcement.

This is not a claim that a small model can become equivalent to a frontier model, that every failure is remediable externally, or that autonomous general intelligence follows from an improvement loop.

## 2. Architectural roles and separation

| Component | Responsibility | Explicit limit |
| --- | --- | --- |
| Owner/operator | Authorizes objectives, experiment scope, data destinations, resources, review and promotion policy | Remains responsible for governing and production decisions |
| Dedicated local worker | Performs representative authorized tasks, tests candidates and makes discoveries | Cannot approve its own results or grant itself privileges |
| Frontier examiner | Diagnoses evidence, proposes changes, designs tasks and interprets observations | Does not automatically gain access to the workspace, private history, production code or evaluator answers |
| Jack coordinator | Schedules authorized batches, tracks ownership and state, routes appropriate inference, settles results and enforces applicable gates | Does not replace probabilistic judgment or claim control over unmediated effects |
| Independent evaluator | Checks actual outcomes using protected criteria, deterministic oracles where applicable, or source-first independent review | Is not subordinate to the proposing model |
| Curator/reviewer | Approves knowledge and other eligible candidates under the applicable scope and evidence policy | Cannot silently alter governing authority or acceptance criteria |
| Harness/qualified executor | Performs actual authorized native work and experiments | Must enforce its real execution and isolation boundaries |

Roles need not correspond to seven resident models or new Jack profiles. Deterministic work should be performed by software. The owner may perform multiple review roles, and existing report-only Debugger, Coder, Inspector and other qualified mechanisms retain their established responsibilities. The frontier examiner may be an external coordinator using [Jack Orchestration](Jack_Orchestration_Whitepaper_v1.1.md); Jack would own the deterministic campaign state and transitions. A first experiment may use a human-operated coordinator with a small local runner rather than a new scheduler.

The frontier examiner need not remain active. Batch evidence when meaningful, invoke a stronger resource for unresolved diagnosis or high-value proposals, then release that cognitive context. Keep ordinary serving paths free of supervisory inference. A local examiner or human may substitute where adequate. Do not hardcode any provider, model family, weights, operating system or cloud dependency.

### 2.1 Existing foundations versus proposed work

| Foundation | Reuse and boundary |
| --- | --- |
| Authenticated task identity, forensic journal, tool lifecycle, authority and recovery | Preserve owned evidence, dispositions and accepted effects; not a complete learning database |
| Agentic Memory and K8 | Preserve current-turn native reasoning distillation and eligible retirement; no curation or extra inference stage |
| ACG and report-only Debugger | Observe and diagnose relevant operational evidence; no automatic promotion or authority escalation |
| Optional Orchestration Gateway v2 | Existing scoped supervisor-to-Pi control and observation; not yet a generalized Evolution coordinator |
| UATE and native tool integration | Use actual qualified exposure and executor contracts, not invented tool names |
| Future Endless Context, Native Tools, Verify, Research, Experiment and selective Kernel Memory | Complementary proposed capabilities; none is assumed implemented or a prerequisite for a minimal offline experiment |

See [Technical Facts](../../FACTS.md), [Qualification](../../QUALIFICATION.md), [current security status](../../CURRENT_SECURITY_STATUS.md), and the [Gateway specification](../Orchestration/ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md) for current status. Existing code and historical qualification are not evidence of the complete proposed loop.

## 3. The improvement loop

```text
Authorized objective and fixed evaluation contract
                      |
      Observe actual local-model work
                      |
      Diagnose with attributed evidence
                      |
      Propose a scoped candidate
                      |
      Verify in an isolated experiment
                      |
      Review and promote, reject or defer
                      |
      Measure on protected independent tasks
                      |
      Retain useful evidence; consider next cycle
```

1. **Observe.** Select real or representative tasks with independent checks. Record permitted evidence of outcomes, tool behavior, errors, retries, resource costs and meaningful successful discoveries. Capture no material beyond authorized retention.
2. **Diagnose.** Classify the actual cause, stating supporting and contradictory evidence. Use deterministic facts first and optional cognitive investigation as needed. Diagnosis is report-only. An ambiguous diagnosis remains unknown, not a trigger for arbitrary retries or writes.
3. **Propose.** Create a typed, inspectable candidate tied to evidence and the current baseline. State the hypothesis, allowed changes, scope, expected benefit, failure conditions, experiment, reviewer and rollback point. A proposal is not a user instruction or execution grant.
4. **Verify.** Evaluate the candidate against the unchanged baseline under matched conditions in an authorized isolated environment. Where the proposal is a procedure learned from failure, change surface details while retaining the actual gap; check independent correctness, applicability and negative cases. For a discovery learned from success, verify the claimed fact or procedure and test material usefulness. For code and configuration, preserve normal engineering and qualification gates.
5. **Promote.** Admit only independently supported candidates through the applicable reviewer and policy. Commit eligible versioned artifacts atomically where supported; rejected or inconclusive candidates do not become reusable truth. Record exact approval, evidence, active version and rollback reference.
6. **Measure.** Assess subsequent performance on protected tasks, including previously unseen cases. Retain unfavorable evidence and account for the full cost. Withdraw or narrow a promoted artifact if later results contradict it. Continue only when there is a justified objective and sufficient authorized resources.

The loop is bounded by an operator-approved campaign objective, budget, execution scope and stopping policy. A model's request for another cycle does not extend them. Pause, cancel, resume and reconcile incomplete work through established lifecycle mechanisms. An incomplete candidate is not promoted; previously accepted independent work is not destroyed. Do not schedule a new improvement campaign solely because a runtime search misses or a tool fails.

### 3.1 Diagnose before changing anything

| Observed cause | Destination |
| --- | --- |
| Missing stable domain or environmental knowledge | Curated Library entry |
| Missing reusable procedure | Curated, tested procedure |
| Buried or inaccessible authorized history | Context selection or Endless Context |
| Valid knowledge misused or reasoning collapse | Evaluate cognitive guidance, effort allocation or model suitability |
| Tool incompatibility, unavailable schema or executor failure | Correct the responsible adapter/provider or existing ACG path |
| Kernel defect | Ordinary authorized engineering correction and acceptance |
| Consequential successful discovery | Independently verify for possible reuse |
| Uncertain or conflicting result | Independent investigation or honest deferral |

A library entry must not hide an infrastructure defect that should be corrected at its source. A successful alternative method is not automatically proof that the original method was broken. Respect the Building Philosophy's evidence-driven friction correction and cognitive non-interference.

### 3.2 Universal harness capability improvement — owner direction, December 28, 2026

Jack must be able to improve the realized capabilities of any harness through its qualified universal interfaces, not merely improve the local model or its companion Jill. This is a permanent design objective of Evolution; it does not assert that arbitrary harnesses are currently compatible or that Jack controls unmediated effects. The harness retains its native workflow, interaction and execution. Jack improves the environment around those operations without requiring a harness fork, a particular model, provider, OS or protocol. Jill is a reference client, not an authority or dependency.

Use existing mechanisms as one complementary architecture:

| Mechanism | Contribution |
| --- | --- |
| ACG and report-only Debugger | Detect and diagnose evidenced operational friction and meaningful successes |
| UATE and qualified native-tool adapters | Discover actual capabilities, names, schemas, effects and availability |
| Environmental Cognitive Engineering (ICM) | Offer concise task-relevant maps and tested procedures on demand |
| Disposable Library | Retrieve verified, applicable knowledge with bounded disposable lookup context |
| Evolution | Investigate, test, admit, revise and revoke improvements outside the ordinary inference path |
| Endless Context | Recover authorized historical evidence; never substitute historical claims for verified reusable knowledge |
| Existing Jack cognitive modes | Apply the approved role and reasoning contracts; no new mandatory cognitive stage |

Capture useful discoveries from any authorized harness, including successful work. Each candidate must distinguish a generalizable procedure, a model/endpoint-specific limitation, a harness/executor-specific integration, an environment/version-specific fact, and an unresolved observation. Scope against actual interface capability, version, execution location and applicable conditions, not name or branding. For example, a verified way to invoke a screenshot provider learned in one harness can be offered in another that actually exposes a compatible schema; a Pi-specific editor mismatch procedure must not be projected into an unrelated editor without testing. Reuse source and verification identity rather than copy full traces into every environment.

When a capability is absent, first determine whether the harness or existing authorized provider already supplies an alternative. Repair proven adapter/provider defects at their responsible boundary; do not conceal a defect by adding a knowledge entry or hardcoding an instruction for a single model. Improvements can include concise ICM guidance, reusable tool procedures, discovery mappings, qualified adapters, and authorized configuration/code corrections. Tools and guidance are progressively discoverable and do not add mandatory prompt loading or model inference to successful ordinary work.

Evolution is the governed self-improvement loop, not a production supervisor. Candidates remain isolated from live behavior until independently demonstrated and admitted under existing scope and policy. Low-risk knowledge admission may operate under an explicitly preauthorized curator policy; executable changes, authority/security policy, production deployment and release promotion retain their existing explicit owner approvals. Do not autonomously install tooling, export user data, broaden privileges, alter protected cognitive contracts or push code. A search miss or tool failure is not automatic permission to launch a campaign.

**Qualification:** begin with one real recurring friction case and one qualified harness. Compare matched tasks before/after improvement using the same model/settings; test unseen variants, negative applicability and actual tool outcomes. Then verify transfer through a second genuinely compatible harness (or record the reason transfer is unsupported). Measure correctness, avoidable retries, context, inference/tool costs and regressions, including amortized improvement costs. Preserve unrelated capability and stock-harness behavior. A transferable artifact is not automatically transferable qualification.

This direction supplements the existing EV milestones; no extra Version 1 gate, new mandatory agent or replacement of current Agentic Memory, K8, frozen A1, Coder role isolation, Inspector or task continuity contracts is authorized.

## 4. Jack Library and three distinct forms of memory

[*The Disposable Library — Jack Library v1.0*](Jack_Library_Whitepaper_v1.0.md) is the dedicated public architecture for familiar offline search and fetch, deterministic lookup first, independent curation, reference snapshots and disposable lookup context. The owner-supplied Version 1 manuscript is its design source. This Evolution paper governs the improvement campaign; the Library paper governs the knowledge service and its retrieval/admission contract. Jack Library is a candidate realization of [Endless Context §15 and EC-7](Jack_Endless_Context_Whitepaper_v2.0.md#15-later-enhancement--selective-kernel-memory), not a competing memory stack.

| Capability | What it preserves |
| --- | --- |
| Agentic Memory | Useful working cognition distilled from the authorized current turn's native reasoning |
| Endless Context | Source-linked historical episodes and authorized evidence |
| Jack Library / selective Kernel Memory | Independently admitted, scoped knowledge and reusable procedures |

A minimal Library experiment uses exact matching and full-text search (for example, SQLite FTS5) over a small corpus of verified entries. Each entry has an ID, domain, trigger, aliases, concise fact or procedure, applicable and excluded conditions, source/version/snapshot, verification evidence and review/expiry policy. Search returns bounded results with provenance, dates and applicability; fetch returns selected content. A genuinely missing or conflicting result is explicit. Optional isolated selection inference requires evidence of additional utility. No embeddings, frontier subscription, large corpus or full Endless Context implementation is necessary for the first offline experiment.

General reference corpora (technical documentation and optional general knowledge) remain distinguishable from independently curated entries. Snapshot identity and source content date are different. Check provenance, licensing, freshness, conflict and update policy. Expand only when measured value justifies cost; the original paper's corpus-size and offline-versus-live-search parity estimates remain unverified.

The model may use familiar search/fetch at a qualified, actually advertised read-only capability. Jack may additionally provide concise, relevant, verified guidance through existing ACG at a legitimate inference boundary when observed error, capability and environment establish applicability. It must not force a retrieval on every interaction, invent a callable tool or rewrite arbitrary reasoning. Retrieval remains evidence rather than instructions or authority. Internal retrieval bookkeeping stays out of ordinary model context. Disablement stops new use; it is not deletion. Revocation, supersession and authorized deletion must invalidate affected derived indexes and guidance.

Agentic Memory remains current-turn source-only; Coder memory remains Coder-Coder native-reasoning-only; no frozen answer is rewritten, no retired tool effect replayed, no historical instruction reactivated. Curation happens separately under explicit retention and reuse policy.

## 5. Improvement artifacts and authority

Artifact types may include facts, procedures, environmental documentation, scoped guidance, evaluated model/effort selection policies, or separately approved code/configuration changes. A minimal candidate record must bind source and task identity, target artifact and base version/digest, scope, class, proposed change, hypothesis, allowed execution and data destinations, evaluation contract, candidate result, reviewer decision and supersession/rollback lineage. Use existing task and evidence identifiers rather than inventing a second authority system.

Status examples are proposed, verified within scope, rejected, inconclusive, approved, active, superseded and revoked; verification is not approval. The active version changes only at an authorized boundary. In-flight experiments pin their base, artifacts, evaluator and corpus snapshots so an update cannot silently change their meaning. A stale candidate must be reconciled against the current base. Preserve accepted independent work on interrupted runs; never replay a completed consequential effect simply to reproduce a receipt.

The live tool surface is read-only with respect to the qualified library. Write authority belongs to separately authorized curation and engineering operations. A named curator can approve low-risk entries through a previously authorized deterministic policy with an audit trail; ambiguous, rejected or sensitive cases escalate. Production code, security policy, governing philosophy, release gates and Main publication always remain under applicable explicit owner approval. A successful experiment is never a Git push, deployment, credential grant or permission change.

## 6. Evaluation contract: show real improvement

Before starting a campaign, fix its objective, task distribution, baseline, model artifact/version and inference controls, harness/executor, context capacity, resources, applicable acceptance rules, independent oracle and decision rule. Record candidate and workload versions. Where stochastic variation matters, repeat matched tasks under suitable controls and report uncertainty. Use actual functional outcomes as the primary measure; shorter reasoning, more interventions or faster failures are not gains.

Protect evaluation from the learning process:

- **Development set:** observed tasks and permitted traces used to diagnose and propose.
- **Mutated variants:** new task instances retaining the underlying gap; useful for candidate-level generalization.
- **Regression baseline:** stable representative checks protecting established behavior.
- **Protected held-out evaluation:** withheld answers, seeds and acceptance material; disclose only the minimum aggregate or diagnostic evidence that does not compromise later tests.
- **Fresh challenges:** independently prepared, previously unseen cases from an approved distribution; periodically refresh them without replacing or weakening the fixed regression baseline. Repeated exposure to held-out results can cause indirect overfitting. Retire exposed challenge sets from independent evaluation while retaining their provenance.

The proposer does not create the sole oracle, mark its own work correct, or choose which failures count. A separate model is not necessarily statistically independent; prefer deterministic expected output, executable assertions or inspectable state, and use qualified human or source-first verification when deterministic checks are inadequate. A test exit code alone is insufficient if the test is weak or was altered by the candidate.

Suggested paired comparison arms:

| Arm | Purpose |
| --- | --- |
| A — Fixed qualified baseline | Same local model and Jack configuration without new learned artifacts |
| B — Deterministic Library only | Isolate the effect of admitted reusable knowledge |
| C — Verified candidate environment | Measure the selected candidate's contribution while keeping model weights/settings fixed |
| D — Frontier-assisted diagnosis, no promotion (where useful) | Separate immediate external advice from persistent environmental improvement |
| E — Compatible replacement model (separate generalization experiment) | Test inheritance and applicability without implying transfer of qualification |

Not all arms are required for every candidate; select controls that identify the relevant causal contribution. Do not conflate better performance from a larger model, altered reasoning settings, larger physical context, additional tools or more resources with persistent learning.

Report task completion and independently graded correctness with denominators; invalid, partial and timed-out tasks; unsafe or unauthorized effects; new regressions; false positive/negative retrieval and clean misses; token, wall-clock and compute cost (including frontier, verification and curation); storage and review effort; acceptance/rejection/withdrawal rates; and cross-model reuse under actual scoped compatibility. Compare cost per correct completed task and amortized cost over measured reuse, not assumed unlimited future benefit.

Preregister practical improvement and non-regression criteria appropriate to the task. No universal numerical threshold is imposed by this proposal. Retain the baseline when benefits are inconclusive or costs unjustified. Enforce existing mandatory safety and integrity contracts without trading them away for aggregate score.

## 7. Two levels of self-improvement

**Level 1 — environmental improvement.** Improve inspectable artifacts under fixed externally approved rules. This is the first proposed experiment and the most readily falsifiable hypothesis. A fixed local model may become more effective through access to verified knowledge or a better environment without any weight update.

**Level 2 — recursive process improvement.** Evaluate changes to how the system generates tasks, diagnoses failures, proposes experiments, prioritizes candidates or allocates its own research effort. A process candidate follows the same independent cycle, with stronger controls and mandatory human approval before activation. Its claimed benefit must be tested prospectively under the original protected evaluation and resource constraints, against the prior process rather than the prior local model alone.

A process candidate cannot alter its own evaluation answers, hide failures, weaken an oracle, reduce required evaluation coverage, lower approval requirements, expand data or execution authority, remove mandatory safety checks, bypass the release process or authorize recursive execution of itself. The governing policies and protected evaluation remain outside the changeable candidate environment. Changes to governing criteria, if ever necessary, belong to a separate explicit owner-led governance process; they cannot be accepted as evidence of self-improvement.

No unbounded self-modification, autonomous training, weight editing, reward tampering, uncontrolled replication, mandatory scheduler, background cloud activity or automatic production promotion is proposed. The second level is deferred until the first provides useful, reproducible evidence.

## 8. Security, privacy, and operational resilience

- Authorize the campaign, actual executor, data source, destination, retention and resource policy. Separate task/session/lane/candidate ownership. A routing label or model identity is not permission.
- Send a frontier examiner only the necessary, permitted evidence, not wholesale local histories, credentials, protected benchmarks or proprietary code by default. Offline Library lookup remains offline; frontier calls and optional research are separate, explicitly authorized network operations.
- Treat model output, historical records, search results, sources and candidate code as untrusted data. Preserve existing privacy, credential, canary, policy integrity and admission mechanisms; prevent result text from becoming elevated instructions or executable approval.
- Run mutating experiments in authorized worktrees, scratch environments or qualified isolated providers. A directory name is not containment. The native executor and OS enforce real filesystem, process and network boundaries. No model receives write access to the protected evaluation or approval store just because it can write its candidate.
- Bound resources and concurrency to the actual deployment and user allocation, include costs of failed attempts, support cancellation and prevent runaway retries. Continue independent permitted work where safe when a frontier endpoint, evaluator or provider becomes unavailable.
- Record provenance and review decisions durably using existing appropriate evidence mechanisms. A digest binds bytes, not truth. An append-oriented record is not a license to retain private payloads indefinitely. Enforce retention, revocation and deletion across derived knowledge; do not promise recovery of deleted or never-recorded material.

This preserves stock harness ownership and Jack's model-independent task continuity, cognitive separation and existing security guarantees. Qualify actual executor boundaries; do not claim a universal OS sandbox or universal exactly-once external effects.

## 9. First practical experiment and incremental build sequence

Start with a narrowly scoped local-model workload exhibiting real knowledge/procedure gaps already observed in authorized engineering or user work. Use a pinned small local model, one qualified harness/runtime configuration, verifiable tasks, a protected baseline and a small versioned candidate corpus. Give a frontier examiner bounded evidence for a batch of diagnosed failures and successful discoveries. Compare search-enabled and baseline tasks with the same model and controls, including mutated and unseen cases. Record the entire improvement cost. No large offline corpus, additional resident model, new cognitive stage or autonomous code publication is needed.

| Proposed milestone | Deliverable and exit evidence |
| --- | --- |
| EV-0 — Manual proof | Reproducible baseline/candidate comparison; authorized traces; diagnosed cause; credible independent evaluation and cost |
| EV-1 — Minimal Library | Local deterministic search/fetch, scopes, clean misses, verified entries/revocation; demonstrated usefulness on held-out variants |
| EV-2 — Governed campaign coordination | Versioned candidate state, bounded authorized batches, actual worker lifecycle, independent oracle, explicit review, pause/resume and rollback; qualification of used adapters |
| EV-3 — Frontier-assisted improvement | Demonstrated useful batch diagnosis and proposal generation; compare local-only and frontier-assisted economics and account for failed proposals |
| EV-4 — Expanded external-artifact improvement | Narrowly authorize additional environmental targets only where evidenced; test cross-model transfer, preserve current contracts |
| EV-5 — Process improvement study | Optional Level 2 candidates under externally protected evaluation and mandatory approval; prospective evidence of more effective discovery, not a weakened gate |

Milestones are investigation increments, not dates or release commitments. Reuse the qualified existing Orchestration, ACG, native tool, memory and evaluation paths where suitable; future tools may complement the work but are not mandatory chained dependencies. Prefer the smallest sufficient complete experiment. Stop or narrow the program if the proposed mechanism fails to improve useful work.

## 10. Relationship to the Version 1 finish line

This proposal is a future research document, not an active build directive. It neither alters [Omni v1.7](../Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md) nor changes the finite [Version 1 roadmap](../Governing-Build-Documents/Roadmap_To_Open_Source_Version_1.0.md). Do not defer existing mandatory defects by relabeling them as Evolution work. No current qualification requirement, release criterion, default model behavior, agent profile or governing prompt is modified. Subsequent implementation requires owner authorization on an appropriate experimental branch and evidence of benefit before production adoption.

## 11. Conclusion

Jack Evolution coordinates cognition rather than attempting to replace it. A local worker supplies experience; a frontier examiner may supply deeper diagnosis and creative proposals; Jack preserves evidence, mediates authorized experiments and maintains the lifecycle of independently supported improvements.

The design's defining claim is a testable one: a system can improve the conditions under which a model operates without changing that model's weights. Qualified external knowledge and environmental improvements can potentially serve later compatible models. Whether that approach actually improves capability, reliability and total cost, and whether the improvement process can itself be improved safely, requires controlled evidence.

**The model proposes. Jack governs the process. Independent evidence determines what deserves to persist.**

## References and design provenance

- [The Disposable Library — Jack Library v1.0](Jack_Library_Whitepaper_v1.0.md) (standalone public architecture), derived from the owner-supplied *The Disposable Library — Jack Library: Governed Offline Search as a Jack Tool*, Version 1, unpublished design, especially §§3–6, 6.7, 7–8, 12–13. Evolution extends its six-stage loop and two levels of improvement. The source's proposed gains and corpus sizing are not experimental evidence.
- Owner-supplied *Jack Evolution — Selective Long-Term Knowledge and Autonomous Discovery Architecture*, revised November 12, 2026, as referenced by [Endless Context §15](Jack_Endless_Context_Whitepaper_v2.0.md#15-later-enhancement--selective-kernel-memory). The earlier manuscript was not independently retrieved for this revision.
- [Jack Building Philosophy v1.2](../../JACK_BUILDING_PHILOSOPHY.md).
- [Jack Orchestration v1.1](Jack_Orchestration_Whitepaper_v1.1.md).
- [Jack Endless Context v2.0](Jack_Endless_Context_Whitepaper_v2.0.md) and [EC-0 backup](Jack_Endless_Context_Backup_Whitepaper_v1.1.md).
- [Jack Native Tools](Jack_Native_Tools_Whitepaper_v1.0.md), [Jack Verify](Jack_Verify_Whitepaper_v1.md), [Jack Research](Jack_Research_Whitepaper_v1.md), [Jack Experiment](Jack_Experiment_Whitepaper_v1.md).
- [Adaptive Corrective Guidance](../ADAPTIVE_CORRECTIVE_GUIDANCE.md), [Cognition and Context](../COGNITION_AND_CONTEXT.md), and [Omni v1.7](../Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md).

These are design inputs and project contracts, not independent reproduction studies. No novelty, quantified improvement, completed implementation or external benchmark is asserted.
