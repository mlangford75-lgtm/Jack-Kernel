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

## December 29, 2026 — Aku as an optional experimental executor

Aku offers a concrete candidate environment for Evolution's already proposed isolated worker and experiment lanes. It is an independent minimal harness whose model can author and repair its own ICM resources, scripts, references and indexes. The owner reported successful standalone visual work, an in-task repair of the visual-verification script for a Windows encoding problem, and retention of the discovered pitfall. This is an operator observation, not a controlled comparative Evolution result. Aku is not required for Jack, Jack Library or Evolution.

Within authorized containment, let a candidate worker solve a genuine task and export changes as separate workspace and environmental artifacts (for example, workspace.patch and env.patch via an optional NDJSON caller interface). The environmental patch is a proposal, not trusted guidance, a tool install, a new permission, an evaluation change or a production deployment. Bind it to the actual task, baseline digest, executable and data scope, observed evidence, verification conditions and rollback lineage using the existing candidate record. Keep the evaluation oracle, acceptance criteria, secrets, production kernel, user workspace and admission store outside the worker's writable scope. Verify actual process/filesystem/network containment; an unsafe-local run is not proof of isolation. Do not expose privileged host credentials or automatically apply exported patches. Reject stale or incompatible patches without losing useful work; preserve and review each scope independently.

Separate task completion from reusable knowledge admission. A learned operational pitfall, improved role guide or deterministic script may benefit a different model only after independent correctness, applicability, security and cost checks. For a procedure, vary incidental task details; for executable code, verify its actual authorized effects and dependencies; for an environmental contract, inspect the receiving projection and role isolation. Keep skipped, unavailable and inconclusive verification distinct from passed checks. Compare an unchanged baseline with the admitted artifact, measuring real task completion, quality, active context, inference/tool calls, latency and resource cost. Frontier discovery may be economical, but no particular model or provider is required and no performance claim follows from one demonstration.

Optional recipients include Jack Library for verified reference knowledge, a separately approved Jack engineering change, Jill's user-owned specialist environment or Aku's own next baseline. Each recipient retains independent admission and release control. Never share user project data across products merely because a candidate is useful. Ordinary serving paths do not acquire extra supervision, retrieval, or execution calls. The two cooperation seams and retained role/continuity boundaries are recorded in [Environmental Cognitive Engineering §17](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#17-december-29-2026--aku-informed-environmental-capability-and-cooperative-boundaries).

This is a refinement of the existing future Evolution proposal, not implementation authorization, a dependency, a redesign of Agentic Memory or a new Version 1 requirement.

## December 30, 2026 — Portable capability improvement

**Future proposal clarification; no new release gate.** Evolution may evaluate a versioned ICM capability environment as a reusable improvement artifact, rather than equating improvement with a prompt change, new model weights, or a kernel update. Reuse the existing isolated experiment, independent oracle, candidate record and owner-controlled promotion contracts. See [Environmental Cognitive Engineering §18](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#18-december-30-2026--portable-icm-capability-environments).

A model may propose a small guide, corrected script, reusable template, verified pitfall, or specialist folder from a real task. Preserve its exact source/version, scope, dependencies, baseline, observed defect/benefit and accepted artifacts. Evaluate the candidate in a separate authorized receiving environment against actual workload, including incidental variation and a simple unchanged baseline. Protect the evaluation oracle and target baseline from candidate writes; obsolete tests, source labels, claimed outcomes and downloaded instructions are not authority. Review executable changes and permissions separately from cognitive guidance. Preserve useful evidence when a candidate fails; a successful experiment does not install, publish or grant permission to execute its package elsewhere.

A recipient may be Jill, Aku, a qualified Jack specialist or the independently admitted knowledge layer of Library. Each retains its own install, approval, execution, version and rollback ownership. A reusable package is not a new training or deployment pipeline and does not require centralized distribution. Where a scheduled or triggered experiment is separately authorized, reuse the caller's scheduler and Jack's admitted task lifecycle when connected; do not continuously poll models or run an improvement loop in ordinary serving. Stop on verified completion or actual resource/authority limits. Measure real task quality, total cost and context on named models and operational environments before claiming transfer or improvement. This is an optional extension to Evolution, not a qualification claim.

## Operational improvement through ICM — December 30, 2026

Aku's explicit distillation and separate environment exports provide a practical starting point for Evolution, independent of model retraining or kernel modification. See its [pinned whitepaper](https://github.com/mlangford75-lgtm/Aku/blob/5f27507c0943dc621dd8ac333f8b9417a1f58fcd/aku-rs/WHITEPAPER.md) and [authoring rails](https://github.com/mlangford75-lgtm/Aku/blob/5f27507c0943dc621dd8ac333f8b9417a1f58fcd/docs/AUTHORING_RAILS.md).

An authorized improvement run should identify an observed recurring obstacle, distill only reusable learning into a candidate tool, workflow or concise note, and update that candidate's discovery map. Skip distillation if there is no durable improvement. Compare the pinned unchanged environment with the candidate on representative tasks, including a seeded failure and actual receiving model/OS/dependencies. Separate task artifacts from environment patches and protect the oracle, accepted revision and permissions. Record evidence, cost and effect on unrelated tasks. The receiving Jack or Jill authority reviews, admits and versions a successful revision; failed experiments preserve useful work without automatic promotion. Rollback restores the previous map and implementation.

For environmental improvement, prefer Aku's tested authoring pattern: a capable model or human front-runs representative tasks, converts repeated operations into deterministic tools, uses numbered stages only when sequence matters, and distills short scoped contracts and proven pitfalls. Qualify the candidate on the intended local model, using stable matched baseline and actual artifacts rather than assuming transfer from a stronger model. Maintain a generated catalog, remove stale workarounds under version history, and preserve independent verification evidence. See [Aku's authoring rails](https://github.com/mlangford75-lgtm/Aku/blob/1abf23f90856b65f75d215ad428ee5ede738fda9/docs/AUTHORING_RAILS.md) and [ECE §19.1](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#191-authoring-qualification-and-continuation-discipline--december-31-2026).

The reference mechanism is environmental capability improvement, not automatic self-rewriting of kernel code, accumulated system-prompt rules, or compulsory background learning. Orchestrator may use this mechanism as an authorized improvement operation without altering its protected contracts. No Version 1 gate is added.

## Aku beta front-running and transferable capabilities — December 31, 2026

Aku's owner-directed front-running of Jill provides a practical optional environment for Evolution experiments: develop a capability on representative work, distill verified reusable operations, compare against an unchanged receiving-model baseline, review the environment-only change and admit or reject it under the recipient's existing authority and rollback contract. The [Aku beta evidence and limits](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#192-aku-front-running-jill--beta-qualification-reference-december-31-2026) strengthen the reference for isolated experiments, not proof of transferable intelligence or qualification of Evolution. Keep workspace artifacts separate, exclude secrets and unrelated private data, and preserve independent admission for Jack, Jill and Aku. No automatic promotion, mandatory learning loop, runtime dependency or new Version 1 requirement.
