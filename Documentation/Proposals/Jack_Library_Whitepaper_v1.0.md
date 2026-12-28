# The Disposable Library — Jack Library: Governed Offline Search and Selective Knowledge

**Version:** 1.0 | **Date:** December 26, 2026

**Status:** Proposed post-Version 1 research architecture; implementation, trials and benefits not established.

**Classification:** Kernel system services / offline retrieval / selective long-term knowledge.

**Authority:** [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md), especially §6.2, Kernel Responsibility Principle.

**Design baseline:** Owner-supplied *The Disposable Library — Jack Library: Governed Offline Search as a Jack Tool*, Version 1; repository Main `822e79cb0d02fce84c6286c8d9475317ea8a37f2`.

*Jack Kernel — Programmable Cognition, Deterministic Control.*

## Abstract

A local reasoning model can encounter an unfamiliar API, a version-specific failure, or a previously discovered procedure despite possessing sufficient reasoning ability to complete the task. Increasing its reasoning budget does not necessarily supply the missing knowledge. Conversely, indiscriminate retrieval can increase context pressure and introduce irrelevant or obsolete information.

Jack Library proposes a model-independent, read-only kernel capability for familiar offline search and fetch. It combines a compact collection of independently verified reusable facts and procedures with separately admitted reference corpora. Ordinary retrieval uses exact and full-text search rather than requiring embeddings, a persistent retrieval agent or an additional inference. A qualified optional cognitive resource may resolve ambiguity when its measured incremental value justifies its cost.

The disposable part is the **lookup working context**, not the knowledge, source record or search index. A caller receives relevant evidence rather than a retrieval transcript. The durable library can be renewed through evidence-driven curation, including frontier-assisted diagnosis of local-model failures and consequential successful discoveries. [Jack Evolution](Jack_Evolution_Whitepaper_v1.0.md) governs that improvement loop; [Endless Context](Jack_Endless_Context_Whitepaper_v2.0.md) governs authenticated historical recall. Jack Library is independently useful without either complete future subsystem.

The research hypothesis is that selectively acquired, verified external knowledge improves realized task performance for fixed models at acceptable total cost. No experiments, speedups, offline-search parity or storage measurements are claimed by this paper.

## 1. The problem and architectural thesis

A model solving a software task may already know how to reason about an error but lack the precise procedure appropriate to the installed version. It may know where documentation normally lives but not where it is stored in the actual environment. Another model may have established the answer in a previous authorized experiment. Requiring every subsequent model to rediscover it wastes useful experience.

External knowledge and cognitive capability are related but different resources. Jack should not expect the model to maintain an index, remember which versions are current, establish permission to retrieve private data, or decide which model-produced claim becomes established knowledge. These are operational responsibilities that can be governed outside probabilistic cognition.

The intended interaction is the familiar progression: recognize a knowledge gap, search, inspect results, optionally fetch a selected source, evaluate applicability, then continue the task. The model remains responsible for identifying relevant information and making its own decisions. Jack maintains the availability, authorization, provenance, lifecycle and bounded projection of the resource. The actual retrieval provider performs the search.

Jack Library is not a replacement for reasoning, ordinary file search, live web research, model training or a conversation archive. It is not mandatory passive RAG, and it must not prevent a model from taking an alternative valid approach.

## 2. Design principles

1. **Evidence-driven admission.** A demonstrated knowledge/procedure gap or an independently verified consequential discovery justifies a curated candidate. General reference material is deliberately imported and separately identified.
2. **Curate once, retrieve proportionately.** Perform source checking, scope establishment, conflict resolution and indexing outside the normal serving path. Do not repeat expensive cognitive work where deterministic retrieval suffices.
3. **Active, familiar lookup.** Search and fetch are ordinary advertised capabilities. A model may search, fetch, use other available tools or proceed without retrieval. No required new prompt ritual or cognitive stage is introduced.
4. **Disposable lookup, durable knowledge.** Release per-query working context after its bounded return. Keep the authorized evidence, source snapshot, persistent index and reusable provider warm where appropriate.
5. **Offline retrieval.** Search and fetch operate on local admitted sources without live network access by the Library provider. Authorized online collection occurs separately during building or updating. Existing live research remains available independently; local evidence is never represented as current web research.
6. **Model and harness independence.** Use a stable semantic contract, actual callable interfaces and narrow qualified adapters. Avoid required embeddings, extra models or a particular storage implementation. Unsupported delivery is reported honestly.
7. **Trust and authority separation.** Knowledge is evidence, not permission. Neither a search result, a successful experiment nor a confident curator can alter the caller's authority, prompt hierarchy or release gates.

## 3. Architecture and responsibility

| Component | Responsibility | Boundary |
| --- | --- | --- |
| Calling model | Recognize a gap, query, inspect evidence and apply independent judgment | Cannot approve new permanent knowledge merely by producing text |
| Jack kernel | Expose an eligible capability, authenticate scope, route requests, bind evidence, enforce applicable resource and lifecycle controls | Does not replace native execution or assert control over unmediated effects |
| Library provider | Search and fetch approved local data; maintain deterministic index and snapshot identity | Runtime access is read-only; use a qualified local or properly bound executor |
| Optional lookup model | Resolve genuine selection or synthesis ambiguity in fresh, isolated context | No curation, authority changes, unrestricted tools or mandatory inference |
| Curator / independent evaluator | Review candidate entries, verify applicability, approve under policy, expire or revoke | Separate authorized maintenance path; cannot bypass independent evaluation |
| Optional examiner | Identify evidence-supported knowledge gaps and candidate remedies | Build-time role under Evolution, not a live supervisor or sole judge |

The provider may operate within a qualified Jack-owned local service when the data lives at that boundary. Where a workspace-bound executor owns the data, use the existing qualified execution interface. A local path on one machine must never be resolved against an unrelated host. Jack does not need to become the native executor for arbitrary harness tools.

This is the proposed [Native Tools](Jack_Native_Tools_Whitepaper_v1.0.md) capability abstraction applied to retrieval. A minimal experiment may use an existing supported tool interface rather than wait for full Native Tools. Reuse authorized tool registration, lifecycle, receipts, context validation and accounting; do not create a parallel security system.

```text
Serving path (read-only, local)
  Calling model -> search/fetch -> Jack admission -> Library provider
       ^                                               |
       +-------- selected evidence + provenance -------+
                               |
                   authorized receipt and snapshot

Separate maintenance path
  Evidence -> diagnose -> candidate -> independent verification
           -> authorized curation -> versioned active snapshot
```

A warm index is reusable. Query-specific candidates, optional cognitive work and temporary selection state are isolated and released. Neither process destruction nor GPU cache flushing is a universal requirement. Concurrency must preserve per-request ownership and scope even when infrastructure is shared.

## 4. Knowledge model

### 4.1 Curated entry

A curated item is a structured, versioned claim or procedure, not an arbitrary chunk or a model's unlabeled recollection.

| Field | Meaning |
| --- | --- |
| Identity and revision | Stable entry ID, version/digest, domain and namespace |
| Trigger and aliases | Relevant symptom, error, API, concept or alternate query terminology |
| Summary | Short human-readable description for search and manifests |
| Knowledge | Concise fact or procedure; references to exact original evidence |
| Positive scope | Versions, environment, operating conditions and prerequisites in which it applies |
| Negative scope | Known incompatible conditions, exceptions and anti-patterns |
| Provenance | Source identity, relevant location, content date, snapshot identity/date and permitted reuse |
| Verification | Independent check, outcome, date, scope, reviewer and approval evidence |
| Lifecycle | Candidate/active/superseded/revoked status, review conditions and expiry |

A test-backed entry should say what was actually proven, not merely label itself verified. An observed command exit code may not establish the claimed file effect. A source quotation is not automatically a verified procedure. A hash authenticates bytes, not truth. Environment facts should be observed at the correct executor, not inferred from branding or a model's assertion.

### 4.2 Reference sources, curated knowledge and private history

Reference documents may remain in their original format with a searchable index and source identities. They are not all independently verified claims. A curated procedure can refer to an admitted reference without duplicating its entire content. Search results distinguish direct source evidence, independently reviewed knowledge and optional generated interpretation; their provenance and uncertainty travel with them.

Namespaces preserve appropriate project, user, domain and sharing boundaries. A private discovery may be eligible for private reuse but not a shared or public library. A recorded turn does not automatically become a permanent library entry. Historical conversation and operational evidence are distinct from curated reusable knowledge.

The initial data layout may be a small local database with original sources retained separately as appropriate. Domain manifests and a top-level shard catalog are useful logical structures, not required files or material that must be injected into every model context.

## 5. Retrieval without a mandatory embedding model

The baseline uses exact identifier and trigger matching plus lexical full-text ranking (for example SQLite FTS5/BM25 or Tantivy). This is particularly attractive for error strings, version numbers, configuration keys, identifiers and other domains where a superficially similar result can be inapplicable. It is not a claim that lexical methods always outperform semantic search.

A proposed lookup sequence:

1. Resolve the authenticated scope and permitted active snapshot. Validate query arguments and result capacity.
2. Match exact keys and search relevant authorized text, triggers, summaries and aliases.
3. Apply scope, version, active-state, freshness and source-quality constraints; rank a small candidate set with stable tie-breaking for a pinned index.
4. Return bounded, relevant results; allow a subsequent direct fetch. If useful and authorized, compare optional isolated cognitive selection or other retrieval methods against the deterministic baseline.

Aliases generated during ingestion require review and negative tests. Conceptual queries with different vocabulary may still miss. Do not claim to resolve all conceptual retrieval through aliases. A later semantic or hybrid index is an experiment, not a dependency, and must preserve source identity, scope and budget.

Ranking never confers authority. A relevant current authoritative document may outrank a stale or inapplicable curated entry. A contradiction among supported applicable sources is a conflict to report, not something silently resolved by the highest numerical score.

### 5.1 Cross-harness reuse and optional agent-orchestrated retrieval — December 28, 2026

The Library should serve the universal harness-improvement objective in [Evolution §3.2](Jack_Evolution_Whitepaper_v1.0.md#32-universal-harness-capability-improvement--owner-direction-december-28-2026). Curated reusable facts/procedures carry explicit applicability: actual capability/schema or interface version, platform/runtime constraints where material, known exclusions, source revision, evidence of verification and freshness. Classify entries as transferable, scoped, or not yet verified for transfer. Harness identity alone neither establishes compatibility nor confers authority. A caller using Jill, Pi, Codex or another qualified integration may retrieve the same verified knowledge when applicable; no specific harness is required.

Retain exact/lexical lookup and deterministic filtering as the initial, independently useful baseline. No always-running retrieval agent, extra inference per lookup, mandatory embeddings or database server. For genuinely conceptual queries or difficult reference corpora, an optional evaluated provider may use any combination of:
- Ingest-time source-linked representations (reviewed summary, questions, entities/aliases, raw text); each view links to the same original passage/entry ID and version. Generated cards are retrieval aids, not independent evidence.
- Query-time intent decomposition, metadata filters, exact/full-text and optional vector recall; merge and deduplicate by source identity. An optional bounded model can reformulate, rerank or search again if evidence is insufficient. Return explicit misses/conflicts rather than nearest-neighbor guesses.
- Source fetch to verify actual claims, with scope and authority enforced before access and at projection. Preserve original source/version, applicable conditions, and receipt/provenance; do not treat ranking or model confidence as truth.

An embedding provider performs similarity recall, not judgment or authorization. Any index is rebuildable from admitted authorized sources and derived views; record provider/index version, avoid mixing incompatible vectors, and support revocation and rebuild. Changes to cards or curated procedures follow maintenance/verification policy, not automatic writes from live queries. Optional semantic processing must justify incremental value and total cost on representative tasks. No universal corpus-size threshold, latency or guaranteed quality claim.

### 5.2 Project databases versus Jack's operational library

The Library remains a Jack-owned utility for reusable verified operational knowledge and intentionally admitted reference material. A user/project database (including a Jill Database specialist's structured records or document index) is a separate user-owned resource. It is not automatically a Library corpus, historical memory, shared credential store or self-improvement training source. Explicit scoped authorization, provenance, verification and admission are required for any material to cross that boundary. When connected, reuse an actual qualified search/fetch/provider contract if appropriate; negotiate location, authorization, result limits and one execution owner. Do not duplicate retrieval or silently transfer private records. An ordinary relational query is a different capability from Library search; neither must require the other.

These clarifications retain the read-only live Library, durable admitted knowledge and disposable lookup context. They do not alter existing Agentic Memory or Endless Context contracts and impose no Version 1 release obligation.

## 6. The ordinary tool contract

Provisional operation names (actual schemas must be registered and qualified):

```text
library_search(query) -> ranked titles, snippets, source IDs, scope, dates, outcome
library_fetch(id)     -> selected entry or original source material, with provenance
```

Search and fetch are two operations of one Library capability. The tool description should be short and clearly identify offline scope. IDs are selectors, not grants; fetch revalidates caller scope, source availability and applicable revocation. Snapshot/version binding must be unambiguous so a source update between calls does not silently change the selected content. A bounded page or exact source location may be returned for longer documents.

| Search disposition | Meaning |
| --- | --- |
| HIT | Applicable authorized results are available; relevance is not a promise that a claim is correct |
| MISS | No sufficiently relevant and applicable authorized result was found |
| CONFLICT | Materially competing applicable claims or source versions require examination |
| Operational failure / unavailable | The provider, index, authorized access or delivery could not complete the lookup; this is not a knowledge miss |

These are logical outcomes, not a compulsory new wire format. Where appropriate return only relevant source identity, fact/procedure, applicability, exclusions, content/snapshot date and unresolved gaps. A clean miss is useful evidence. Avoid presenting a nearest but irrelevant result as an answer. Do not leak the existence of inaccessible sources through IDs, counts or error messages.

The host records an appropriately retained receipt with request/call/task binding, provider and snapshot, selected IDs/revisions, relevant match/ranking facts, result identity and disposition. Detailed administrative and rejected-candidate data remain outside ordinary projection; privacy rules apply to both queries and receipts. The actual authorized result must fit the receiving context. Retain exact evidence for appropriate later recall rather than inventing it from a summary or fingerprint.

### Illustrative example (not a measured run)

A developer model encounters a compatibility error. It searches for the error and installed API version. Two entries mention the symptom, but one applies only to an older release; the provider identifies the applicable result with source date and verification scope. The model fetches the procedure and checks it against the actual environment before making an authorized change. If the version cannot be established, the provider reports the limitation rather than prescribing an uncertain fix. The old lookup transcript is not included in the following task. The procedure remains available to another authorized compatible model.

The ordinary model makes its own judgment; Jack does not force a search, inject the entire manifest, automatically execute a returned command or require a fetch after every hit.

## 7. Acquiring and renewing knowledge

### 7.1 Diagnose first

| Observed cause | Appropriate disposition |
| --- | --- |
| Missing stable knowledge | Candidate for a scoped fact |
| Missing reusable procedure | Candidate for a verified procedure |
| Reasoning collapse despite adequate knowledge | Investigate cognition, guidance, model suitability or effort allocation |
| Tool, harness or provider failure | Correct the actual integration, ACG or executor problem |
| Relevant information buried, lost or contradicted | Correct context projection, ranking or source conflict |
| Independently supported consequential success | Candidate for reusable knowledge if useful and authorized |
| Unresolved diagnosis | Preserve evidence and investigate or defer |

Not every failure belongs in a knowledge library. Correct actual infrastructure defects at their source. Observe permitted task traces, tool results, retries and final state; no blanket collection of sensitive histories is justified.

### 7.2 Capture, verification and promotion

A candidate records the underlying gap or discovery, source, proposed entry, applicability, original evidence and target snapshot. Research can use separately authorized live sources or local documentation. A curator checks provenance and licensing, corroborates or tests the claim, deduplicates entries and identifies conflicts. Curation is a named responsibility, not an authority automatically granted to a model. A human or documented independently validated admission policy approves eligible low-risk entries; ambiguous, sensitive or rejected cases are escalated to a human.

For a failure-derived entry, mutate the task's surface details while preserving the actual missing knowledge. Require an appropriate independently checked pass on the variant and evidence that the entry applies; compare with the unchanged baseline where meaningful. For a successful discovery, verify the fact or procedure independently and test its reuse or material usefulness. Test incompatible environments and plausible false aliases as negative cases. Repeating the identical task is insufficient evidence of generalization. A deterministic oracle, independently checked state, or qualified source-first/human review determines correctness; the proposing model cannot certify its own draft.

Publish an eligible entry into the active snapshot only after recorded approval. Version changes, failed retests, expired verification or credible contradictions trigger reevaluation. Preserve approved useful material when one entry fails. Mark compromised or stale material appropriately; do not silently overwrite conflicting knowledge or treat rollback as approval to restore revoked information.

### 7.3 Frontier-assisted learning is Evolution, not another serving stage

The original *Disposable Library* proposed a six-stage improvement cycle: Observe, Diagnose, Propose, Verify, Promote, Measure. The dedicated [Jack Evolution whitepaper](Jack_Evolution_Whitepaper_v1.0.md) now defines that broader campaign, including its two levels: improving external artifacts, and separately gated improvement of the improvement process.

A dedicated local worker can supply representative task outcomes. An intermittently invoked frontier examiner can classify gaps and draft candidate entries from authorized evidence. Independent tests and authorized reviewers decide what enters the Library. Subsequent work measures whether retained entries actually improve the local model's performance. A local examiner or human may substitute; an always-resident frontier model, external submission of local histories, model-weight training and new runtime stages are unnecessary.

A Library MISS or Debugger report may inform offline review; neither is an automatic scheduler trigger, permanent write or permission to change Jack. Protect fixed regression tests and independently withheld/fresh evaluation tasks from contamination by iterative proposals. Evolution is an optional way to build and improve the resource, not a prerequisite for human-curated lookup. Its owner-controlled promotion, stopping and authority rules remain applicable.

## 8. Corpus layers, storage and freshness

| Layer | Content | Preliminary sizing hypothesis (not measured) |
| --- | --- | --- |
| Tier 1 — Curated | Scoped, verified procedures and facts selected for consequential reuse | Author's initial working estimate: 2–4 KB per entry excluding indexes, source evidence and database overhead |
| Tier 2 — Technical reference | Selected allowed language, library, API, man-page, tool and Q&A documentation | Original rough planning range: 2–8 GB; actual corpus and format must be measured |
| Tier 3 — General reference | Optional offline encyclopedic material | Original broad planning range: 1–49 GB; edition, date, compression and index overhead vary |

Under the Tier 1 assumption, 1,000 entries would be 2–4 MB, 10,000 entries 20–40 MB and 50,000 entries 100–200 MB of entry payload. The original proposal suggested that a focused curated library might be useful within tens of megabytes and that a combined configuration could fit under roughly 20 GB. These are arithmetic illustrations and unverified planning estimates, not established download sizes, capacity requirements, recommended default installs or results. No corpus should be downloaded on the strength of those numbers alone.

Start with a small collection from actual work. Grow by resolved gaps, measured reuse, corrective withdrawals and marginal task benefit—not gigabytes. Technical documentation should match the actual supported domains; optional encyclopedic breadth comes later, if useful. Check corpus license and actual artifact/install/index sizes before admission. Count index, sources, receipts, staging, old snapshots and recoverable copies in real disk consumption.

Use date-tagged, content-identified snapshots. Distinguish source content date (or explicitly unknown), acquisition/snapshot date and verification date. Prefer incremental updates where supported; unchanged data need not be recopied or reverified without reason. Validate new indexes and metadata before activation; pin allowed in-flight retrieval/experiments to defined versions, subject to revocation and privacy rules. Publish atomically where supported and retain authorized rollback lineage. Do not weaken deletion or access revocation for reproducibility.

The offline corpus may approach live-search utility on some stable material while lacking recent, obscure or absent sources. Coverage, freshness and query mismatch are empirical questions. The Library must never imply that an offline snapshot answers a current-time question.

## 9. Security, privacy and operational resilience

- **Actual authority:** read-only Library retrieval is available only to eligible task-performing roles with actual grants and supported transport. No inherited authority from source content; no file-write, arbitrary command, network, cross-project or tool-discovery privilege from a query. Tools-off memory stages remain tools-off. Native execution and OS enforcement remain at their real boundaries.
- **Untrusted material:** text in a corpus may contain malicious instructions, inaccurate procedures or model-generated fabrication. Preserve evidence framing. Do not execute content, expand permissions, activate tools or insert it as higher-priority instructions. Restrict index queries to supported data operations; no arbitrary SQL, path escape, active document execution or network fetch by the Library.
- **Poisoning and drift:** independent evidence, named approval, source/license checks, scoped aliases and negative cases mitigate—not eliminate—poisoning, false generalization and stale claims. Keep an auditable disposition; revoke contradicted entries instead of blindly preferring recent hits.
- **Privacy and deletion:** restrict scopes before result exposure, including caches and optional selectors; isolate concurrent users/projects and minimize retained query/trace data. A remote inference backend may see authorized result content delivered to it; offline lookup is not a promise of end-to-end offline inference. Never send private content to another provider by default. Respect authorized removal and retention policy across original content, indexes, summaries, aliases, caches, guidance and other derived representations; record permissible deletion status without retaining prohibited content. Do not claim universal secure erase.
- **Resource bounds:** respect the actual receiving context, authorized work and disk/compute capacity. Avoid huge results or repeated indexing on the serving path. An optional provider timeout, unavailable index or interrupted maintenance must not erase accepted work or pretend a lookup succeeded. Fail honestly, preserve the qualified baseline and allow ordinary tools where authorized.
- **Operator control:** proposed optional configuration enables the capability and permitted sources/scopes, exposes actual availability and freshness, storage and update/retention controls without changing Native parameters. Disablement stops new lookup, not automatically deletes data. Curation, bulk importing, sharing and deletion are separately authorized operations.

## 10. Relationship to Jack's other research

| Capability | Separate responsibility |
| --- | --- |
| Existing Agentic Memory | Current-turn native reasoning distillation; Coder memory derives only from Coder-Coder native reasoning |
| [Endless Context](Jack_Endless_Context_Whitepaper_v2.0.md) | Authenticated historical events and evidence retrieval into finite model context |
| [Endless Context Backup (EC-0)](Jack_Endless_Context_Backup_Whitepaper_v1.1.md) | Degraded, governed session continuity when full historical retrieval is unavailable |
| Jack Library | Read-only selective knowledge, versioned procedures and admitted offline reference |
| [Jack Evolution](Jack_Evolution_Whitepaper_v1.0.md) | Governed improvement experiments and knowledge/artifact promotion over cycles |
| [Jack Native Tools](Jack_Native_Tools_Whitepaper_v1.0.md) | Qualified capability/provider registration and dispatch |
| [Jack Research](Jack_Research_Whitepaper_v1.md) | Optional source investigation, including separately authorized live research |
| [Jack Verify](Jack_Verify_Whitepaper_v1.md) / [Jack Experiment](Jack_Experiment_Whitepaper_v1.md) | Optional independent checks and observations for candidate evidence |
| [Jack Orchestration](Jack_Orchestration_Whitepaper_v1.1.md) | External coordination of independently governed workers, where qualified |

Library realizes one candidate form of selective Kernel Memory described in Endless Context §15/EC-7. It is not another conversation-history stack. Shared eligible indexing and source access may be reused, but complete Endless Context, orchestration, specialized agents or an Evolution scheduler are not required for a basic offline lookup.

If a working model reasons about a Library result, its normal memory stage may distill consequential knowledge from its *own permitted current-turn native reasoning*. Do not feed raw search results, historical turns, prior memories, user instructions, frozen answer or other stages' reasoning separately into that memory stage. Preserve frozen A1, Coder-Coder source isolation and the exact K8 eligibility and next-turn retirement boundary, including Flash's lossless constraints. Library cannot authorize retirement, erase unique evidence or change Native modes, protected context anchoring or rolling continuation.

Existing ACG may supply concise applicable verified guidance at a legitimate inference boundary only when actual evidence establishes relevance and existing role/authority permits it; qualify this separately from active lookup. No pervasive automatic retrieval, new supervisory pass, role collapse or authority escalation follows from adding Library access. Environmental Cognitive Engineering may make the capability discoverable in its compact optional environment documentation; it is not necessary for ordinary qualified tool use.

## 11. Related research and limits of comparison

External knowledge retrieval and active search are established research areas. KILT evaluates knowledge-intensive tasks grounded in a common source snapshot with provenance [1]; BEIR compares retrieval architectures across heterogeneous tasks and finds BM25 a strong lexical baseline [2]. Atlas and RETRO explore ways to combine language models with retrieved external documents [3, 4]. WebGPT demonstrates a search/navigation interface with references [5]; Self-RAG and FLARE investigate adaptive retrieval, using different learned or generation-time mechanisms [6, 7].

This proposal makes no claim to originate retrieval augmentation, BM25, search/fetch, or external memory. Its specific design combines failure- and discovery-driven admission, scoped versioned procedures, ordinary local search, disposable lookup working context and independent verification at a model-independent kernel boundary. Other systems can implement overlapping mechanisms. The cited results do not establish Jack Library's performance, nor justify a categorical claim that lexical retrieval beats dense methods or that passive retrieval is always harmful.

## 12. Evaluation and implementation sequence

### 12.1 First useful experiment

Use a small hand-reviewed collection of real diagnosed knowledge/procedure gaps and verified discoveries from authorized work. Include a version-specific error, an applicable procedure, a misleading alias, an outdated or conflicting entry, a clean miss and an inaccessible namespace. Use a local exact/full-text index and two actually advertised search/fetch operations. Test actual worker requests, exact returned source identity, operator scope and resulting task correctness. Do not download a broad corpus, implement a scheduler, modify weights or add a retrieval model for the first experiment.

### 12.2 Controlled measurement

Before execution preregister the target task distribution, independently graded outcomes, matched model/weights, inference settings, harness, context, tool availability, resource limits, snapshots, and improvement/non-regression rule. Repeat where stochastic variance matters. Use development tasks for curation, mutated variants for generalization, a protected fixed regression baseline and untouched held-out/fresh tasks for independent evaluation.

| Comparison | Question |
| --- | --- |
| Same local model and harness without vs with verified Library | Does the curated knowledge improve first-attempt and final correctness? |
| Plain local reference search vs reference plus curated entries | Do distilled procedures add value beyond the same admitted sources? |
| Exact/full-text baseline vs optional semantic/cognitive selection | Does additional retrieval complexity pay for itself? |
| Authorized live search vs pinned offline reference vs reference plus Library | How much utility is retained on stable tasks, and which coverage gaps remain? |
| Tier 1 and later justified corpus combinations | What is the marginal gain per installed byte, retrieval cost and curation effort? |
| Weaker and stronger compatible models | Does the same verified knowledge transfer in practice without changing the model's weights? |

Choose the arms needed for the actual hypothesis; protect the no-Library control from candidate information leakage. Match available evidence and resources except the intentional variation. Exclude genuinely current questions from the stable-knowledge parity test, and characterize them separately as coverage limits. Test active invocation rates: a useful entry that a model never finds is not established practical benefit.

Report task/attempt denominators, correctness, completeness, timeouts, partial work, unauthorized effects and regressions. Report applicable-source precision, misses, false matches, conflict/stale handling, missed opportunities, exact-fetch fidelity, first-attempt correctness, user-visible wall time, lookup latency (cold/warm), model and optional selector tokens, compute, storage, indexing, update and curation costs. Include frontier drafting and independent review where used; amortize only across measured reuse. A smaller prompt, faster failure or bigger dataset is not success.

Verify permissions, revocation between search and fetch, concurrent isolation, malformed requests, failure recovery, deletion propagation, and actual supported stock harness delivery. Compare relevant Native and dedicated roles without weakening existing tool grants or changing cognition. Test provider offline operation separately from optional live research. Do not infer successful invocation solely from a completed HTTP response.

### 12.3 Candidate engineering slices

| Slice | Acceptance before advancing |
| --- | --- |
| JL-1 — Small local reference and curated store | Source/entry identity, lifecycle, scope, deterministic lookup, exact fetch, clean miss/conflict and revocation |
| JL-2 — Qualified read-only tool delivery | Actual user/model calls, preserved roles and Native controls, source-bound receipts, failure and isolation behavior |
| JL-3 — Evidence-driven curation | Independent admission, negative scope, mutated tests, safe update/revocation and rollback lineage |
| JL-4 — Measure and selectively extend | Held-out task improvement, total resource accounting, optional larger corpus/selector only when justified |
| JL-5 — Optional Evolution integration | Authorized campaign linkage, protected evaluation, no live self-publication or new production authority |

These are proposed research slices, not newly binding Omni requirements. The smallest complete serving experiment may combine JL-1 and JL-2 with human-reviewed entries. Only expand after evidence. Outstanding qualification questions include curator cost, oracle coverage, false alias matches, size versus context pressure, actual installed corpus sizes, snapshot refresh cadence, rate of reusable knowledge growth and supported harness delivery.

## 13. Conclusion and release disposition

Jack Library is a kernel-maintained resource that lets a model obtain established information on demand and then continue its work. A successful implementation would preserve verified knowledge across compatible models, contexts and authorized sessions without turning every lookup into an agent or every conversation into automatic permanent learning.

The research proposition is not that models need no knowledge or reasoning. It is that knowledge acquisition, maintenance and retrieval can be engineered separately from the cognitive resource that uses it.

The library is disposable in lookup context and persistent in admitted knowledge. Its value must be demonstrated by actual correct, useful work and independently checked efficiency.

This is a post-Version 1 future-upgrade proposal. No current [Omni v1.7](../Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md) obligation or [Version 1 roadmap](../Governing-Build-Documents/Roadmap_To_Open_Source_Version_1.0.md) gate is changed; no implementation is authorized by publication. Preserve existing working cognition and delivery contracts. Implementation, evaluation and production adoption require separate authorization and evidence.

## References and design provenance

- Primary design source: owner-supplied *The Disposable Library — Jack Library: Governed Offline Search as a Jack Tool*, Version 1, unpublished design manuscript (12 pages). This standalone public architecture preserves its core concepts, scopes the storage hypotheses, separates lookup from curation, and cross-references the now-dedicated Evolution improvement process. No measurements were supplied.
- [Jack Building Philosophy §6.2](../../JACK_BUILDING_PHILOSOPHY.md#62-kernel-responsibility-principle), [Jack Evolution v1.0](Jack_Evolution_Whitepaper_v1.0.md), [Endless Context v2.0 §15](Jack_Endless_Context_Whitepaper_v2.0.md#15-later-enhancement--selective-kernel-memory), [Native Tools v1.0](Jack_Native_Tools_Whitepaper_v1.0.md), and the [future architecture index](README.md).
- [1] Petroni et al. (2020 preprint). [KILT: a Benchmark for Knowledge Intensive Language Tasks](https://arxiv.org/abs/2009.02252).
- [2] Thakur et al. (2021). [BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models](https://arxiv.org/abs/2104.08663).
- [3] Izacard et al. (2022 preprint). [Atlas: Few-shot Learning with Retrieval Augmented Language Models](https://arxiv.org/abs/2208.03299).
- [4] Borgeaud et al. (2021 preprint). [Improving language models by retrieving from trillions of tokens](https://arxiv.org/abs/2112.04426).
- [5] Nakano et al. (2021). [WebGPT: Browser-assisted question-answering with human feedback](https://arxiv.org/abs/2112.09332).
- [6] Asai et al. (2023 preprint). [Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection](https://arxiv.org/abs/2310.11511).
- [7] Jiang et al. (2023). [Active Retrieval Augmented Generation](https://arxiv.org/abs/2305.06983).
