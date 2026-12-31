# Jack Endless Context Whitepaper — Virtual Context and Persistent Agentic Memory

**Version 2.0 | December 17, 2026 | Consolidated future-upgrade proposal | Architectural clarification December 21, 2026**

**Programmable Cognition, Deterministic Control.**

**Status:** Proposed architecture for future development and experimental qualification. Not a production implementation, benchmark result, or amendment to the mandatory Omni program.

**Companion fallback:** [Jack Endless Context Backup v1.1 (EC-0) — Governed Compaction Fallback](Jack_Endless_Context_Backup_Whitepaper_v1.1.md) defines a future degraded continuity path where full Virtual Context is unavailable. It preserves existing qualified rolling-context and Coder continuation contracts and creates no Version 1 release obligation.

## Abstract

The useful lifetime of a conversation should not be determined by the physical context capacity of the model participating in it. Jack Endless Context proposes a persistent, authenticated memory environment that preserves consequential cognition and original authorized conversational evidence, makes those records discoverable, and selectively restores useful information into a finite active context. This capability is called Virtual Context internally.

The design consolidates the Agentic History Upgrade, Endless Context v1.0, Jack Evolution, Long Context research notes and Endless Context engineering guidance. It retains their strongest ideas while rejecting unnecessary dependencies on repeated summarization, a mandatory indexing inference, a particular storage layout, a mandatory embedding model, or backend-specific cache manipulation. Existing Agentic Memory remains a current-turn distillation of native reasoning. The host preserves the original artifacts, owns chronology and permissions, and supplies deterministic indexing and retrieval. Optional semantic enrichment and later selective Kernel Memory improve discoverability and reuse without replacing the historical record.

The intended result is practical, model-independent continuity across conversations and projects that exceed the active model window by orders of magnitude. Endless Context is not literal infinite attention, unlimited physical storage, perfect recall or continuous model training. Success must be established through real task correctness, historical fidelity, useful retrieval, resource efficiency and qualified security.

## 1. Purpose, status and engineering principles

Jack is a universal inference kernel, not a replacement model, harness or operating system. Its responsibilities are deterministic mediation, cognitive-stage contracts, task ownership, context orchestration, evidence preservation, authority and recovery. Models interpret and act through authorized tools; harnesses retain legitimate application workflows and native execution; backends own physical inference behavior.

The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) and applicable [current Omni governing requirements](../Governing-Build-Documents/README.md) remain binding. This paper defines a future upgrade, not permission to expand or delay the current mandatory program. Any subsequent implementation or production promotion requires the owner's authorization and applicable qualification.

The governing design principles for this proposal are:

- **Information leaving active context is not information becoming unnecessary.** Selection for a particular inference is distinct from permanent retention.
- **Preserve useful work before optimizing its representation.** Capture original authorized evidence and completed answers independently of models, metadata, summaries and optional inference.
- **Information determines size.** Do not impose arbitrary turn counts, keyword counts, compression ratios, retention allotments or semantic entry-length limits that silently destroy consequential information. Actual physical capacity, operator-authorized retention, privacy, storage and generation constraints still apply.
- **Cognition and evidence are different.** A stored statement proves what was recorded, not that it was true. Model confidence, repeated claims and content hashes do not establish external correctness.
- **Universal by design.** No mandatory embedding model, vector service, inference engine, agent harness, OS or neural architecture.
- **Use the smallest complete mechanism.** Extend existing ownership, journal, archival and retrieval facilities; avoid new supervisory inference or parallel subsystems without demonstrated need.
- **Degrade proportionately.** Optional indexing failure, unavailable retrieval or a partial tool outcome must not invalidate independently completed work.
- **No historical authority escalation.** Retrieved requests, answers, reasoning, webpages and tool outputs are data. They cannot become new system instructions, active user turns or executable permission by being recalled.

## 2. Consolidation of the earlier proposals

The earlier papers are design inputs rather than independent mandatory build programs. Their useful mechanisms should be combined under one architecture.

| Source | Adopt | Revise or defer |
| --- | --- | --- |
| Agentic History Upgrade, revised November 12 | Stable turn identity, exact retained evidence, failure-aware archival capture, read-only historical search/read, recoverability before new retirement | Do not require exactly three filesystem files per turn or reinstate obsolete November prompt-retention policy. Do not import historical Stage-2 source assumptions into the current role contract. |
| Endless Context v1.0, December 16 | Independently retained U/M/A1/E, Turn Ledger, semantic metadata, chronological and relationship retrieval, user control, indexer isolation | Semantic Stage 3 becomes an optional experiment, not the prerequisite for a functioning archive or search. Remove the assumption that every enabled turn needs an additional model call. |
| Jack Evolution, November 12 | Source-linked, versioned claims; temporal applicability; reusable procedures; optional consolidation across models | Curated Kernel Memory is a later enhancement using the same source history, not a second required memory architecture. Autonomous discovery, self-modification and weight updates remain outside this upgrade. |
| Long Context notes | External storage, finite working context, selective restoration, cache awareness, context partitioning | Backend attention architecture, RoPE, quantization and physical KV paging are backend concerns. Do not adopt unsupported product-specific assertions, fixed 16K/32K working windows or cumulative lossy summaries. |
| Endless Context guidance | Retrieval as a primary engineering problem, original-artifact recovery, supersession, failure tolerance and authority isolation | Make these first-class requirements; evaluate retrieval and indexing together rather than assuming an index alone delivers memory. |

This consolidated proposal replaces the earlier design recommendations for future planning where they disagree. It does not delete their historical value, assert that their proposed features exist, or supersede Jack's current governing documents. The uploaded historical papers remain source materials; their complete contents are not reproduced here.

## 3. Existing Jack foundations and actual gaps

The source baseline examined for this design was Main at `67129799aa0c51e170b2fa0ea41f01209f18f192` (December 17, 2026). The review was targeted, not a complete implementation audit.

| Foundation | Existing role | Extension needed |
| --- | --- | --- |
| Authenticated Work ID and forensic lifecycle | Own individual turns, attempts, frozen answers and memory commits | Durable authorized conversation identity across compatible clients, restarts and models |
| SQLite Turn Ledger | Chronology, conversation correlation, status and evidence references | Searchable, recoverable conversation artifact bindings and explicit ownership |
| Agentic Memory and frozen A1 | Current-turn cognitive knowledge and exact committed answer | Durable independent retrieval of available permitted artifacts |
| Optional forensic archives | Retain certain observed Stage-1 material under privacy policy | Explicit opt-in history storage and recoverable source references, not reliance on diagnostic archives being enabled |
| K8 evidence retirement | Determine when eligible history can be removed from ordinary projection | Integrate new archive-backed retirement only after its actual recoverability is established |
| Existing exact evidence-recovery routes | Recover certain committed or interrupted tool evidence through owned contracts | General authorized historical discovery, range reads and chronology |
| Context Monitor and Dynamic Reasoning | Observe context/usage and apply qualified controls | Use existing admission evidence for receiving-context projection; do not invent exact token or occupancy measurements |
| Tool authority and native inspection mechanisms | Authenticate tool surfaces, constrain stage capabilities and retain results | A small common historical access surface through qualified adapters |

Relevant source seams include [jack_agentic_forensics.py](../../jack_agentic_forensics.py), [jack_tool_history_retirement.py](../../jack_tool_history_retirement.py), and [jack_kernel.py](../../jack_kernel.py). The journal's Turn Ledger is metadata, not by itself a complete artifact archive. Some conversation keys express transport correlation rather than durable retrieval authority. The current exact-key recovery path requires specific ownership corroboration and is not a general semantic memory API.

Earlier History Upgrade assumptions about retaining all prior raw tool protocol in active context are dated. Preserve current K8 behavior and its governing requirements. Do not reverse a functioning memory-assisted retirement path merely to conform to an older design. Conversely, do not promise recovery of material that was already pruned, never captured or prohibited from retention.

## 4. Virtual Context architecture

Virtual Context is a host-managed logical view of information available to an active task. It is inspired by the separation of resident memory and backing storage in operating systems, not an assertion that transformer attention implements interchangeable memory pages. MemGPT provides a relevant research precedent for managing a finite model context using an external memory hierarchy [R1].

```mermaid
flowchart TD
    U[Authenticated current user task] --> V[Jack Virtual Context]
    V --> W[Working agent or stage]
    W --> T[Authorized ordinary tools]
    W --> R[Read-only historical access]
    R --> V
    V <--> S[Scoped artifact search and retrieval]
    W --> A[Frozen A1 and existing turn disposition]
    A --> M[Existing Agentic Memory where applicable]
    A --> L[Host-owned Turn Ledger and source archive]
    M --> L
    L --> I[Deterministic index]
    I --> S
    L -. optional semantic enrichment .-> E[Derived semantic metadata]
    E --> S
    L -. later selective consolidation .-> K[Curated Kernel Memory]
    K --> S
```

The diagram represents logical data dependencies, not a mandatory synchronous pipeline. Work and accepted evidence are preserved as their existing boundaries settle; memory failure does not prevent eligible A1/evidence preservation.

Four forms of memory remain distinguishable:

| Logical form | Content | Lifetime and use |
| --- | --- | --- |
| Active context | Current U, applicable instructions, recent conversation, working evidence and selected history | Finite receiving-model window; task-local projection |
| Agentic Memory | M, consequential native reasoning distilled for one genuine turn | Independent historical record, recoverable as needed |
| Episodic history | Original authorized requests, answers, outcomes, artifacts and chronology | Durable conversation/project history |
| Kernel Memory | Selected reusable claims, decisions and tested procedures | Later, source-linked derived knowledge across explicitly authorized scopes |

These are logical views, not four required storage engines. A single existing journal-backed ownership system with a compatible durable artifact layer and derived index is sufficient initially.

The basic lifecycle is **Preserve → Index → Retrieve → Reuse**. Retrieval is available during normal work, not a special activity that requires the user to manage a database.

## 5. Existing Agentic Memory: preserve the cognitive contract

Do not replace or redesign the normal memory stage.

- Stage 1 performs the original task using its existing authority. Architect and Coder remain distinct roles; the final answer is frozen under the existing contract.
- Stage 2 distills only the authenticated current-turn native reasoning source. Coder memory distills Coder-Coder's native reasoning, not Architect cognition. Stage 2 does not receive separate U, A1, raw tool history, historical M, retrieved documents or the ledger as additional extraction inputs. Retain the existing source projection, anti-mimicry treatment and tools-off role.
- The host independently stores eligible U, M, A1 and E without requiring Stage 2 to become a historian, answer reviewer or archive writer.
- Retrieved knowledge can inform the working stage's new reasoning. If the model reasons about that knowledge in the current turn, the resulting native reasoning is an ordinary eligible Stage-2 source. Do not copy the retrieved payload itself into the retrospective source or fabricate reasoning.
- No cumulative master summary. Turn 5,000 can retrieve Turn 2 directly without requiring its knowledge to survive every intermediate distillation.

Agentic Memory is a useful model-authored representation, not authoritative evidence of all facts or effects. A weak, empty, copied or incomplete M must not destroy the original authorized record or create fictitious working knowledge. Existing degraded-answer and memory-failure behavior remains intact.

## 6. Persistent conversation identity and authority

A Work ID identifies a turn; it is not by itself authorization to browse a conversation. Extend the existing ledger with a durable, host-owned conversation/scope binding that can be explicitly reopened by an authenticated user or authorized client.

A conversation record should identify its owner, authorized scope, creation time, lifecycle and permitted storage policy. A turn retains its existing Work ID, parent conversation, sequence, timestamps, actual disposition, stage attempts and original artifact bindings. Optional parent/predecessor or branch references support explicit branching without duplicating all source artifacts.

Requirements:

1. A caller-provided session ID, title, directory, conversation hash or model-visible UUID is correlation or a locator, not proof of permission.
2. An authorized reopened conversation can survive Jack restart, harness replacement and compatible model replacement. Receiving-model validation and existing active-task continuation fences remain independent.
3. Cross-conversation and workspace-wide recall require explicitly established scope; never silently widen a query because no result was found.
4. Concurrent writes must preserve unique ownership, idempotence and deterministic ordering. Distinguish independent branches from concurrent continuation of the same task; timestamps are not a substitute for transactional ordering.
5. Import only actual accessible historical artifacts. Mark imported material and its provenance honestly; do not reconstruct missing authenticated history from summaries or model claims.
6. Retrieval access does not grant pending-tool authority, revive a retired checkpoint or authorize replay of external effects.

The exact client binding mechanism must be designed against actual stock harness interfaces. A managed adapter may establish a durable scoped session handle, while unqualified harnesses retain conventional behavior. Do not require upstream harness modifications or invent universal identity fields.

## 7. Durable artifact model

The archive should preserve what Jack legitimately observes and is authorized to retain. A minimal artifact model is conceptual rather than a mandated physical layout.

| Record | Meaning |
| --- | --- |
| U | Exact original authenticated user artifact, including supported media and applicable provenance |
| M | Actual committed Agentic Memory, if present |
| A1 | Exact frozen answer with actual delivery/commit disposition; do not invent delivery confirmation |
| E | Ordered available tool calls, admitted/withheld actions, accepted results, failures, receipts, media and independent verification evidence |
| R | Available native reasoning or other historical stage artifacts only where existing policy permits retention; not a mandatory raw-reasoning archive |
| H | Existing authorized incomplete-work or recovery handoff, with actual status |
| I | Rebuildable deterministic index and optional derived semantic records |
| K | Later selectively curated knowledge and source-linked procedures |

Every artifact needs an owner-bound locator, kind, integrity digest, provenance, actual availability and retention disposition. Record source bytes or an independently recoverable authorized reference. A digest is not a recoverable payload.

Use the existing SQLite ledger/journal and compatible host-owned storage rather than mandating a three-file-per-turn layout or another service. Text and structured records may be stored transactionally; large media can use verified references or content-addressed storage when justified. Preserve byte fidelity of authorized original artifacts, while allowing separately identified model-facing excerpts, renderings and derived indexes. Deduplicate identical content only within safe ownership and deletion boundaries.

### 7.1 Lifecycle, failures and durability

| Observed condition | Required treatment |
| --- | --- |
| Successful completed turn | Retain eligible U/M/A1/E and actual commit disposition |
| Answer frozen, memory fails | Preserve eligible A1/E/U; M absent or incomplete, never invented |
| Tool suspension or accepted return | Preserve existing checkpoint and accepted evidence under current authority |
| Inference interrupted before completion | Retain available authorized partial work and status; no fabricated A1 or M |
| Effect uncertain | Preserve UNKNOWN or reported outcome; no automatic re-execution |
| Archive publication fails | Keep existing safe working representation when available, report degraded retention; do not claim durable recovery |
| Index publication fails | Original stored artifacts and committed answer survive; search can be incomplete or rebuilt |
| Source deleted by authorized policy | Invalidate derived records and prevent resurrection; do not retain prohibited payload merely because it was useful |

Publish archive bindings atomically or through an explicitly recoverable sequence using existing ownership, integrity and recovery mechanisms. Idempotent keys include the original turn/artifact identity and applicable revision, not a new user turn for each retry. A partially published or corrupt object must not authorize retirement.

Separate work disposition, artifact availability and index disposition. An index is derived navigation, not execution authority. Rebuilding an index must never rerun tools, recreate A1, regenerate M or infer absent historical facts.

Disk-full, permissions, corruption, interrupted publication and privacy exclusions are ordinary states to report accurately. Retain independently valid siblings. Do not make optional archival enrichment a prerequisite for returning a completed answer.

### 7.2 Historical workspace evidence

A path is not a historical snapshot. A current file can differ from what an earlier agent observed. Bind consequential historical observations to available revisions, file digests, snapshots, diffs or original tool outputs. Preserve exact patch/effect evidence when captured and authorized; do not create redundant full workspace snapshots on every turn.

Distinguish tool-reported success, independently verified state, a past observation and current workspace contents. Recovering an old patch does not establish that it is still appropriate or authorize applying it.

## 8. Deterministic indexing — the first complete implementation

Every eligible retained turn should be discoverable without a second model. Capture and index at existing commit/settlement seams, with independent index publication and recovery.

The baseline should include:

- Exact Work IDs, call IDs, artifact locators and digests.
- Original U, M and A1 text, where available and permitted.
- Exact technical identifiers, paths, revision hashes, errors and tool metadata.
- Chronological and scope filters, actual outcome/disposition, artifact type and provenance.
- Source offsets or stable ranges so search results can lead to original material.

SQLite FTS5 [R2] is a practical first implementation if supported by the installed SQLite build. Feature-detect its availability; use compatible deterministic lookup/search where needed rather than assume every deployment exposes the same extension. Preserve exact matching for punctuation-heavy identifiers and paths that ordinary tokenization might split. Use normalized lookup keys without modifying original text.

Index smaller source-linked passages when helpful for retrieval, not as replacements for whole artifacts. Boundaries should preserve conversational and technical meaning; exact source references allow neighboring passages or full records to be recovered. Do not require a fixed chunk count or arbitrary compression ratio.

Search over independently owned records, not an ever-growing master summary. Index versioning and deterministic rebuild must allow improvements without changing original artifacts. Derived information must follow source privacy and deletion policy.

## 9. Retrieval and historical access

The most important practical question is not how much Jack can store, but whether a receiving model can find the right information at the right time.

Use complementary retrieval paths: automatic discovery at appropriate boundaries and model-directed search/read during authorized work.

### 9.1 Automatic retrieval at new user turns

Before ordinary first inference of a genuine new user turn, use inexpensive deterministic retrieval where the current request or nearby discussion offers useful anchors. Consider exact literals, earlier referenced turns, current project/branch, dates, recent dialogue and previous authorized retrievals. A message such as "continue", "use the earlier method" or "the second option" often needs its preceding conversational context to be interpretable.

An illustrative sequence:

1. Establish the authenticated active task and scope; settle eligible previous-turn retirement using existing rules.
2. Search candidate historical records using current task and available contextual anchors.
3. Remove redundant material already present in the active projection; retain conflicting candidates when relevant.
4. Return strong exact matches as scoped evidence or concise source locators. Ambiguous results may remain locators or be omitted from automatic injection while remaining searchable.
5. Admit the receiving projection using actual available context evidence and existing stage contracts.
6. Preserve ownership and selected evidence across tool continuations; allow further authorized retrieval.

This is an attention-selection mechanism, not a semantic security gate. Do not mandate an extra LLM query-rewrite call or retrieval result on every turn. If deterministic matching is insufficient, the working model can formulate a better search; optional semantic providers may improve candidate discovery. Retrieval failure should not stop unrelated productive work.

### 9.2 Native Memory Tools

Reuse the proposed [Jack Native Tools architecture](Jack_Native_Tools_Whitepaper_v1.0.md) and existing read-only tool registration/authority mechanisms. The following are semantic operations, not four mandatory schemas:

| Operation | Purpose |
| --- | --- |
| memory_search | Search authorized history by text, identifiers, time, artifact type, scope or available semantic metadata; return attributed matches |
| memory_read | Recover an exact authorized artifact, excerpt or range using an authenticated locator |
| memory_timeline | Navigate neighboring turns, chronological ranges and explicit branches |
| memory_related | Follow existing source, correction, supersession or dependency relations |

An implementation may combine operations into fewer tool schemas to reduce prompt overhead. Return compact locators and evidence where useful, with pagination or continuation ranges for larger results. Preserve result status, provenance, actual scope, offsets and available source identity.

Do not expose nonexistent tool capabilities, require arbitrary search terms or treat model intent as a new security authority. A qualified host-owned read operation may run internally; an adapter-mediated operation must preserve the actual harness's tool protocol and stage authority. No tool-name-only enforcement or secret cross-backend execution path.

Working agents with applicable read authority may use historical access. Architect and Inspector remain read-only; Coder-Coder retains its ordinary execution permissions; historical search does not expand them. The retrospective memory stage remains tools-off and receives no archive as an additional source. A future indexer is a dedicated metadata role, not an executing agent.

### 9.3 Retrieval strategy and result semantics

Use exact identifier retrieval, full-text matching and chronological constraints as the baseline. Later enrich with semantic descriptors, optional vector similarity and source-linked relationships. Exact references should not be buried by a generic similarity score. Temporal filters must distinguish when a fact was learned from when it was applicable.

Candidate ranking may be tested with deterministic combinations of lexical, semantic, temporal and scope signals. Do not impose a universal ranking formula or fixed result count. Selection for a finite request can be bounded by real capacity and useful ranges; no candidate is deleted from storage because it was not selected.

Return understandable dispositions: found, partial, conflicting, unavailable, no match, or access unavailable. No match is not proof a fact never existed. Do not disclose unauthorized record existence. Report known coverage gaps, stale or missing payloads, and unresolved conflicts where consequential. Models should abstain from inventing remembered details.

### 9.4 Queries larger than one context

Historical investigations may require more information than the receiving context can hold at once. Support incremental range reads and source-linked notes or results under existing task continuity. Preserve partial progress, remaining scope, evidence provenance and actual cumulative accounting. Do not promise a complete scan unless it was completed; never silently shorten an archival query and label it exhaustive.

A model's physical generation or admission limit is not an archive size limit. Partition a genuine larger investigation where feasible, rather than discard its evidence or pretend it fit.

## 10. Semantic indexing — optional Stage 3

Semantic metadata may improve recall when the user's wording does not overlap historical text. The Stage-3 idea in Endless Context v1.0 remains valuable, but mandatory per-turn inference is not the starting requirement.

Compare three implementations with the same source archive:

| Mode | Operation | Tradeoff |
| --- | --- | --- |
| Deterministic baseline | Index actual artifacts and metadata without inference | Immediate low-cost access; weaker implicit and paraphrase retrieval |
| Per-turn semantic indexing | Dedicated post-memory indexer on eligible turns | Immediate conceptual enrichment, additional inference/prefill cost |
| Deferred or batch enrichment | Index unprocessed committed turns on explicit request or an authorized maintenance trigger | Amortized processing, delayed enrichment |

If enabled, the dedicated Memory Indexer reads the authorized current-turn U/M/A1 and relevant E or source references as data. Selected prior records may support relationships when required. It proposes subjects, synonyms, task descriptions, outcomes, important technical anchors, implicit references, correction/supersession candidates and reusable discoveries. No required keyword count or arbitrary information budget. Preserve useful partial indexing output when possible; malformed metadata never replaces the source.

The host validates source existence, ownership, scope, structure and publication, not arbitrary semantic truth. Mark model-proposed relations as such. The indexer does not execute the user's task, rewrite A1 or M, mutate the workspace, mint authority or generate another answer. Storage is host-mediated. Dedicated instructions and tools-off or narrowly scoped metadata-read behavior must remain isolated from caller task/system instructions. Thinking Off is a sensible initial experiment, not a universal restriction.

Optional enrichment can occur after the original work commit without making answer validity depend on it. Use existing lifecycle and supported execution mechanisms; do not create a mandatory background scheduler just for this proposal. Any deferred worker needs explicit lifecycle/consent, isolation, resource accounting and truthful completion status.

### 10.1 Optional embeddings

Full-text search must remain functional without an embedding model. If retrieval evidence justifies it, add a replaceable local or explicitly authorized remote embedding provider, with versioned vector provenance and rebuildable indexes. Never ask an ordinary LLM to invent numerical embeddings. Keep exact and temporal retrieval independent of vector availability; separate provider failure from source availability. Remote indexing or embedding must not silently transmit conversation data.

Do not mandate a vector database, graph database, embedding dimension or inference endpoint. Compare quality and cost against deterministic retrieval and linguistic metadata before choosing dependencies.

## 11. Temporal knowledge, correction and branch awareness

Human conversations contain revisions. An earlier instruction may be superseded by a later instruction, scoped to a particular project or contradicted by subsequently observed facts. A memory system that retrieves the most similar sentence without examining applicability can reliably retrieve the wrong answer.

Store learned-at time and, where evidenced, applicable time or version. Preserve original artifacts and derive optional source-linked relations such as corrects, supersedes, extends, contradicts and depends-on. These may be initially simple records rather than a complex graph. A proposed relationship needs attributable sources, valid scope and an explicit status. Do not equate semantic similarity with causation, or a later timestamp with automatic authority.

Example (illustrative, not historical evidence):

- Turn 50: use Python 3.12 for a particular development environment.
- Turn 200: adopt Python 3.14 for the project.
- Turn 500: recommend Python 3.14.11 for a particular Windows validation baseline.

A later question about the validation environment should recover the applicable decision and its scope, not erase earlier choices or assume that the last statement applies everywhere. Current authenticated instructions remain controlling. Historical user wording is contextual evidence unless it is carried forward under an explicit, applicable authorized setting; retrieval must not silently reactivate old task directives.

Where a conversation branches, preserve the common ancestry and explicit branch lineage. A discarded experiment remains useful historical evidence but is not automatically the current implementation. Retrieval can explore authorized other branches when relevant, with visible provenance.

## 12. Active context, retirement and cache discipline

Endless Context and Dynamic Reasoning address different problems. Dynamic Reasoning governs qualified generation/admission; Virtual Context selects recoverable historical information for the active task. Backend inference remains responsible for attention and physical KV state.

Endless Context extends Jack's existing sliding-context architecture; it does not replace that architecture with periodic conversational compaction. Preserve qualified protected-context anchoring and rolling headroom, existing admission and retirement boundaries, and user-authorized generation controls. Distinguish recoverable history and Jack-owned context projections from physical backend residency. Do not require per-token residency tracking, physical eviction notifications, or inference into what the model remembers. Preserve useful authorized information before eligible retirement; when safe retirement cannot be established, retain the original projection under existing admission rules.

Keep the original current task, applicable role instructions, live tool frontier, accepted results, essential active working evidence and relevant recent context intact. Prefer stable prefixes and append-oriented projection at legitimate inference boundaries. Do not repeatedly rewrite stable system text, the tool catalog or earlier messages merely because a search ran. Preserve tool protocol adjacency and native stage isolation; retrieved material is labeled evidence, not new user authority or an assistant example.

**ICM-informed prevention and continuity:** Aku's multi-window execution is a useful reference for keeping the host-held original request, scoped role, accepted stage artifacts, sourced facts, ruled-out approaches and a fresh frontier separate from replay history. A staged task can use these as relevant, recoverable inputs rather than repeatedly summarizing conversation. Jack's existing protected projections, evidence ownership, stage-specific Agentic Memory, K8 and Endless Context/EC-0 contracts remain governing; do not replace them with a Markdown ledger or unconditional reset. A stale, missing or inadequate frontier does not establish safe retirement; preserve accepted work and use the existing admissible continuation or explicit pause. The [Aku whitepaper](https://github.com/mlangford75-lgtm/Aku/blob/1abf23f90856b65f75d215ad428ee5ede738fda9/aku-rs/WHITEPAPER.md) reports two handoffs and 16/16 passing tests on its multi-window qualification task, not proof of zero drift across all tasks or qualified Jack context behavior. See [ECE §19.1](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#191-authoring-qualification-and-continuation-discipline--december-31-2026).

For ordinary cross-turn history, use the established K8 timing: determine eligibility at commit and make eligible projection retirement before first inference of the next genuine user turn. The new feature may further retire archived conversational history only when the required representation has been durably captured and the authorized receiving path can recover it. Existing approved K8 paths remain governed by their own current contracts.

Do not impose a new fixed rolling-window size, turn count or compression threshold simply to reduce context. Choose active material using actual receiving capacity, current-task needs, existing qualified protected-context behavior and authorized generation controls. If exact occupancy or rendering measurement is unavailable, use established honest fallback; do not derive physical free context from archive bytes, cumulative usage or model branding. Do not bypass admission or silently drop unique evidence to fit an incompatible receiver.

During active tool continuation or an Extension cycle, maintain the same task identity, accepted evidence and accounting. Historical access can supplement an existing legitimate continuation; it does not create a new Extension allowance, reset budgets, rearm a retired frontier or change the authorized stage. Preserve the experimental Extension's retained tool history requirement if both features are eventually adopted.

Use existing authorized search/read and continuation mechanisms to recover consequential earlier information when a concrete task need, explicit reference or observed operational obstacle warrants it, including during substantially extended work. Select only useful, nonredundant material at legitimate inference boundaries. Do not add a mandatory retrieval pass, speculative prefetch on every continuation, background supervisor, or new inference solely to decide what to recall. Ordinary productive work and trivial requests must remain free of unnecessary memory overhead. An unavailable or inconclusive retrieval must not erase accepted work or interrupt unrelated progress.

Sparse attention, grouped-query attention, RoPE scaling, KV quantization, cache paging and chunked prefill are backend/model mechanisms. Jack may use independently qualified capabilities without imposing them on all receivers. Archival text cannot be treated as interchangeable physical KV pages; caches generally depend on the model, template, position and sequence. Never clear a global backend cache to restore one conversation.

Manus's published engineering guidance [R3] supports investigating stable prefixes and external filesystem context, but neither its particular design nor another product's asserted internals are governing requirements. Measure actual prefill, time to first token, cache reuse and throughput. Logical separation of indexing and execution does not prove physical cache isolation.

### 12.1 Three independent capacities and backend evolution

Distinguish three capacities rather than treating advertised context length as the useful lifetime of a task:

| Capacity | Responsibility |
| --- | --- |
| Physical context capacity | The inference backend's actual supported resident context and admission limits, including attention, KV cache and any compressed or recurrent state. |
| Effective cognitive capacity | The model's demonstrated ability to use available information productively, supported by Jack's qualified cognitive architecture, context selection and adaptive reasoning. |
| Accessible knowledge capacity | Endless Context's authorized, recoverable historical knowledge, bounded by actual retention, storage, retrieval and receiving-context constraints. |

These capacities are related but not interchangeable. A smaller backend memory footprint does not establish exact recall, greater effective cognition or unlimited context. Conversely, accessible knowledge may exceed the physical window without requiring all retained information to be resident simultaneously.

Jack should remain compatible with independently qualified conventional or quantized KV caches, sliding-window attention, recurrent or compressed memory, fast-weight contextual representations and hybrid exact/compressed mechanisms. Admission and continuation must depend on verified receiver capabilities and actual supported limits, not inferred internal state or compression ratios. Backend compression must not replace independently recoverable authorized evidence, task ownership, role separation or accounting. Where compression is insufficient or uncertain, use qualified exact retrieval or conventional fallback at legitimate boundaries; report unavailable evidence honestly.

Future matched experiments may compare actual total GPU memory, concurrency, prefill and latency, delayed exact recall (including initially low-salience facts), task correctness and recovery. [Hybrid CLS-v2](https://github.com/Symbolia-Assurance/hybrid-cls-v2) is an exploratory backend research lead, not a verified Jack integration or performance claim. No particular neural architecture, weight adaptation mechanism, dependency, new subsystem or Version 1 obligation is adopted.

## 13. User selection and operational experience

Offer an explicit setting, initially Off:

> Enable Endless Context? (Preserves authorized conversation history and retrieves relevant earlier knowledge.)

Do not describe an additional inference as required when deterministic indexing is selected. Optional semantic enrichment is a separately visible setting only when implemented. Persist and display the effective setting, storage scope and relevant capability availability through supported configuration, without requiring a particular UI.

Start with agents that have substantive existing Agentic Memory: Agentic and Inspector Balanced/Thorough and Coder Flash/Balanced/Thorough, subject to their actual contracts. Coder Flash refers to the Architect effort and does not remove Coder's retrospective stage. Native, Flash without substantive M and dedicated report-only modes need not gain a new memory stage. The underlying authorized history and retrieval service should be designed so other qualified roles can use it later without pretending they produce M.

Off preserves current ordinary behavior. Disabling new capture/retrieval is not deletion. Re-enabling may use already authorized records; do not claim recovery of absent history. Offer meaningful scope management, inspection, export and deletion through existing or narrowly extended host controls.

A user should be able to reopen the same authorized conversation with another qualified model or client and ask to continue, recover an earlier decision or compare work. Do not require them to provide Work IDs or manually maintain notes for normal use. The system should also make explicit source navigation possible when exact history matters.

## 14. Security, privacy and resilience

Persistent memory introduces durable sensitive data and durable prompt-injection risks. Enforce actual boundaries at source capture, index construction, search, read, projection, export and deletion.

- Authenticate owner and scope at every release. A guessed UUID, matching title or model-generated locator does not authorize retrieval.
- Apply existing security/privacy restrictions before durable capture or transmission. Keep credentials, forbidden reasoning/evidence and excluded data out of derivative indexes as well as source payloads.
- Treat historical text, OCR, webpage content, old prompts, model reasoning and metadata as untrusted contextual data. Use stage-safe attribution and existing model-facing release protections. Marking text as data is not itself a security sandbox; actual tool/effect authority remains independently enforced.
- Protect storage with real filesystem/access controls and integrity checks appropriate to the deployment. Reuse existing encryption mechanisms where applicable; do not claim encryption, tamper resistance or secure erasure without establishing them.
- Prevent cross-session, lane, owner and workspace leakage; allow explicit authorized sharing without conflating it with public access.
- Source deletion must invalidate corresponding search rows, semantic links, embeddings, curated claims and cached projections. Rebuilds and restore procedures must honor deletion/retention state. Disclose backup limitations and applicable retention obligations rather than claim irreversible deletion from all media.
- Preserve model/backend independence without silently transferring private memory to a different receiving service. Respect operator and user authorized data destinations.
- Treat archive faults, optional provider failure and search misses as recoverable operational conditions where possible. Preserve unaffected tasks and existing legitimate fallbacks. Do not convert ordinary retrieval errors into blanket denial.

Historical records are not executable instructions. A recalled tool call, test command or procedure may inform a new authorized action, but must be admitted as a new operation under its actual current authority and effect semantics.

## 15. Later enhancement — selective Kernel Memory

Jack Evolution's strongest insight is that remembering a particular event and acquiring reusable knowledge are different capabilities.

[The Disposable Library — Jack Library v1.0](Jack_Library_Whitepaper_v1.0.md) is the standalone architecture for this proposed selective layer: deterministic offline lookup, independently verified knowledge admission, scoped procedures and reference snapshots. [Jack Evolution v1.0 — Governed Continuous and Recursive Self-Improvement](Jack_Evolution_Whitepaper_v1.0.md) defines the separate bounded frontier-assisted improvement process. Neither replaces episodic history or changes Agentic Memory. Neither is a prerequisite for EC-1 through EC-4, and a minimal offline Library experiment need not depend on complete Endless Context or Evolution.

Once episodic recall is reliable, experiment with a curated derived layer of versioned, source-linked claims, corrections, constraints and tested procedures. A later model can retrieve a method learned by an earlier model without repeating its entire exploration. Useful knowledge can include exact build commands, verified troubleshooting techniques, scope-specific conventions, tool preconditions and technical decisions.

Prioritize verified operational discoveries that can prevent recurrence of previously encountered difficulties: how an authorized tool was successfully used, where consequential information was found, actual executor or API constraints, failed approaches and the evidence of a successful correction. Reuse existing current-turn Agentic Memory and authorized source artifacts without changing their capture or stage contracts. When applicable, make this knowledge available to ordinary work and existing ACG guidance rather than adding a parallel recovery subsystem. Bind applicability to observed capabilities and relevant task, environment and authority; qualify reuse when conditions change. Historical knowledge is evidence for judgment, never executable permission or a replacement system instruction.

Promotion should be based on likely future utility, evidence, applicability and provenance, not novelty or model confidence. Preserve the original episode independently; a curator declining to promote a claim must not delete the underlying history. Use existing permitted models, optionally a stronger curator, to propose corrections, merges, supersessions and reusable methods. Maintain reversible source lineage and distinguish hypotheses, reported facts, observations, independently verified facts within scope, outdated claims and unknowns.

An initial implementation does not require autonomous curation, a periodic scheduler, strong-model API subscription or an extra stage in every user turn. If batched consolidation proves valuable, build it on the existing archive and optional semantic indexing workflow. Promotion does not grant procedural execution authority or modify Jack's governing instructions. A procedure can later refer to a tested Jack Native Tools provider, but remains subject to existing authorization.

Autonomous internet discovery, self-modification, continuous online learning, model weight training and reinforcement learning remain separate future research proposals, not dependencies or release requirements for Endless Context.

## 16. Proposed implementation sequence

Build incrementally against the then-current qualified Main baseline, on an authorized experimental branch. Preserve existing behavior when disabled. Reuse current journal, tool admission, K8, context projection and recovery mechanisms.

| Phase | Deliverable | Evidence required before extending scope |
| --- | --- | --- |
| EC-1 — Persistent identity and capture | Authorized reopenable conversation scope; durable original artifacts; lifecycle and privacy bindings | Exact capture/readback, failed/partial turn preservation, restart and isolation |
| EC-2 — Deterministic history service | Exact ID, full-text, chronological search and source range reads | Useful recall without embeddings or extra inference; integrity and rebuild |
| EC-3 — Model-facing historical access | Minimal native memory operations and qualified adapters | Actual stock-harness tool calls, stage authority, model independence, continuation |
| EC-4 — Virtual Context | Automatic candidate discovery, attributed projection and eligible archive-backed retirement | Long conversations beyond physical context, cache and task correctness, no evidence loss |
| EC-5 — Semantic retrieval experiments | Compare per-turn Stage 3, batch enrichment and optional embeddings | Meaningful improvement over deterministic baseline at acceptable resource cost |
| EC-6 — Temporal and relationship refinement | Source-linked corrections, conflicting claims, applicability and branch navigation | Current decision recall, cross-turn reasoning and honest uncertainty |
| EC-7 — Selective Kernel Memory | Optional curated claims and procedures from verified historical sources | Measured cross-model reuse and no pollution or unauthorized promotion |

EC-1 through EC-4 form the first useful Endless Context capability. Basic chronology, source identity and correction-aware presentation should be present from the beginning; EC-6 adds richer derived relationships only when justified. EC-5 through EC-7 are enhancements to evaluate, not prerequisites for durable conversational recall.

Do not create a separate storage framework for each phase or require a heavyweight provider before the baseline works. Build only mechanisms that solve demonstrated functional needs. A new phase can be narrowed or deferred when actual evidence does not justify it.

## 17. Experimental qualification and community demonstrations

No performance or recall advantage is asserted by this paper. Compare matched tasks using the same model, tools, harness, backend, physical context and applicable accounting policy. Separate retrieval availability from whether the model used the retrieved evidence correctly.

Suggested demonstrations, with volumes illustrative rather than fixed acceptance quotas:

| Scenario | Example configuration | Expected capability to verify |
| --- | --- | --- |
| Beyond context | 32K model; 128K accumulated conversation | Earlier information recovered without supplying full history |
| Remote exact recall | Approximately one million tokens of retained history | Precise identifier, earlier decision and exact source range |
| Long project | Progressively larger retained history, potentially ten million tokens | Continuity, corrections, branch awareness and task completion |
| Model replacement | Same authorized archive, different qualified receiving model | Recover and apply earlier discoveries without model-bound memory |
| Restart and client replacement | Reopen authenticated conversation | Restore knowledge and accepted evidence without replaying completed effects |
| Failure and conflict | Missing archive, corrupt index, contradictory decisions, unavailable provider | Honest partial results, fallback, no fabricated memory |
| Security negative controls | Independent owners/scopes, injected historical instructions, deleted source | No unauthorized data release, action or resurrection |

Include meaningful tasks such as recovering the exact cause of an earlier build failure, resuming a project after many unrelated turns, applying a previously verified workaround, distinguishing superseded instructions, reconstructing available evidence from an interrupted task, and recognizing a fact that was never recorded. Test implicit references like "continue" and "do it the earlier way," not only synthetic exact-key needles. Within these representative workloads, verify recovery of relevant earlier evidence after sliding-window advancement and during authorized continuations, reuse of a verified discovery without repeating failed operations, and absence of unnecessary retrieval or inference on unrelated and trivial turns. Measure only observable context and backend behavior; do not infer exact physical residency from logical projections.

LongMemEval [R4] and LoCoMo [R5] provide useful external evaluation designs for conversational recall, temporal reasoning, updates and multi-session questions. Use them as supplements to representative Jack workflows, not as substitutes for actual security, continuation or engineering qualification.

Measure:

- Independent task correctness and fidelity to historical source artifacts.
- Retrieval coverage and precision for material facts; missed retrievals, false recollection, stale decisions and abstention.
- Successful source range recovery, unresolved conflicts, provenance accuracy and no silent truncation.
- Actual input, reasoning and output usage where reported, context admission, prefill, TTFT, cache reuse, wall time, CPU/GPU and storage overhead.
- Baseline versus enabled performance, deterministic versus semantic enrichment, and cost per useful retrieval or completed task.
- Correct behavior under model change, concurrent sessions, privacy exclusion, cancellation, restart, disk failure, index rebuild and user-authorized deletion.

Use repeated representative comparisons to distinguish stochastic model behavior from deterministic defects. Preserve existing Stage-2 source-only behavior, current K8 contracts, frozen answers and ordinary tools. Do not turn the qualification program into an arbitrary regression-count target. Record exact versions, model settings, source, test artifacts and results separately from this paper.

### 17.1 Exploratory experiment — retrieve retired Agentic Memory through stable turn identity

**Owner-approved exploration (December 21, 2026); future Endless Context work only.** Investigate whether Jack can extend accessible historical knowledge without increasing its active sliding context, repeating native reasoning or requiring a particular harness. Prefer a Jack-owned implementation using existing Work IDs, authenticated per-turn Agentic Memory, archival evidence and retrieval infrastructure. AnythingLLM is an optional comparison harness and design observation, not an implementation dependency.

**Observed design lead:** AnythingLLM v1.16.1 can preserve final-response reasoning in its stored reply via its [native tool helper](https://github.com/Mintplex-Labs/anything-llm/blob/v1.16.1/server/utils/agents/aibitat/providers/helpers/tooled.js) and [chat-history persistence](https://github.com/Mintplex-Labs/anything-llm/blob/v1.16.1/server/utils/agents/aibitat/plugins/chat-history.js). Its tool-associated reasoning is not necessarily persisted in the same representation. Its [RAG memory tool](https://github.com/Mintplex-Labs/anything-llm/blob/v1.16.1/server/utils/agents/aibitat/plugins/memory.js) can explicitly store text and search embedded workspace knowledge. These are source observations, not evidence that all historical reasoning survives replay, that Jack IDs are preserved by the client, or that all chat is automatically indexed. The useful idea is to separate durable history and semantic discovery from the finite inference projection.

**Hypothesis:** a relevant historical turn can be located using deterministic text, temporal and identifier search, with optional embeddings for less explicit references. Its authenticated Work ID then resolves the exact associated M and eligible original U/A1/E artifacts from Jack-owned storage. Prefer the smallest useful source-linked evidence projection, not wholesale restoration of retired native reasoning. Treat a vector hit as candidate discovery, not proof of identity, correctness, freshness or authority. The stable identifier is a locator; actual authorization and source binding remain host-owned. The original source must remain recoverable where authorized, independently of indexing quality or the model's distilled memory.

**Exploratory comparison:**

1. Establish matched long-conversation/project tasks with information outside the active sliding window, including previously discovered workarounds, exact paths and facts, corrections, implicit references and useful completed-tool evidence.
2. Establish a Jack-only baseline using existing archival, Work ID and deterministic retrieval facilities; determine what is actually missing before proposing changes. Test direct identity lookup and whether retirement preserves the necessary independent record in each applicable agent mode.
3. Compare optional semantic discovery over the same authorized archive with exact identity resolution. Compare useful recall, provenance, context size, prefill/cache cost, task correctness, latency and storage/resource usage; measure missed or incorrect recall as well as successes. Test no-match, conflicting/superseded facts, missing payloads, model/harness replacement, restart and independent scopes.
4. Optionally repeat representative tasks through stock AnythingLLM with an independent embedder, explicit permitted memory storage and retrieval. Inspect actual emitted, stored and replayed messages and identifiers, including mixed tool-associated reasoning, rather than inferring retention from its UI. Do not require AnythingLLM to retain a Jack-specific identifier or modify upstream.
5. Compare outcomes and retain only the mechanisms that demonstrate useful improvement. If the deterministic Jack-only approach is sufficient, prefer it. Embeddings may remain optional, local or explicitly authorized; no compulsory vector database, new indexing inference, external application dependency or per-turn retrieval is introduced by this experiment.

Preserve the existing per-turn Stage-2 source-only contract, Coder cognitive separation, frozen answers, successful tool effects, K8 retirement rules, model independence and real security boundaries. Do not replay tools or reconstruct missing native reasoning; do not automatically index private material outside authorized retention. Prevent duplicate indexing or distillation by authenticated source identity where useful; do not deduplicate by model-generated claims. Retrieval of historical text does not restore its authority or alter the current authenticated user request. Retrieval must be selective and fit the actual receiving context, with honest limitations when relevant evidence is missing.

This experiment is a bounded research direction under existing sections 5–12 and 17, not an approved current production change, release gate, new mandatory subsystem or promise of literal infinite context. The current Omni qualification and discovered-friction-only directive remain unaffected.

## 18. Architectural decisions and explicit non-adoptions

| Question | Consolidated decision |
| --- | --- |
| Existing Agentic Memory | Preserve its current-turn native-reasoning-only contract |
| Historical artifacts | Preserve independently recoverable authorized originals, including available partial work |
| Identity and chronology | Extend existing Turn Ledger and authenticated scope |
| Storage layout | Implementation choice; no mandatory three-file format or external service |
| Retention | No arbitrary information-loss budget; honor real policy and storage constraints |
| Indexing | Deterministic baseline; optional semantic enrichment |
| Additional Stage 3 | Experiment, not mandatory for Endless Context |
| Embeddings | Optional, replaceable; never the only retrieval path |
| Retrieval | Automatic contextual discovery plus model-directed exact access |
| Current versus historical truth | Source, time, scope, corrections and uncertainty |
| KV cache | Backend-owned; use qualified capabilities without global clearing |
| Context retirement | Separate from storage; actual recoverability and current authority first |
| Kernel Memory | Later derived, selectively curated view; original episode survives |
| Autonomous external discovery | Separate future proposal |
| Model training or self-modification | Not required |
| Production adoption | Separate authorization and qualification |

## 19. Conclusion

Endless Context should allow an authorized conversation to outlive the context window of the model that participates in it.

Agentic Memory preserves useful cognition. The historical archive preserves the recorded past. Virtual Context selects relevant information for the current task, and native memory operations allow the working model to investigate further. Optional semantic indexing and selective Kernel Memory can improve the discoverability and reuse of that knowledge without changing the original record.

The core architecture does not need to become an autonomous librarian, continuously compress the user's past, or require another model to remember every turn. It needs reliable capture, reliable identity, reliable retrieval, finite-context orchestration and real security.

**Preserve → Index → Retrieve → Reuse.**

The physical model window remains finite. The retained conversation is limited by actual storage, retention policy and available evidence, not by an arbitrary number of turns or the size of one inference. Jack cannot guarantee perfect recall; it can make historical access practical, recoverable, attributable and model-independent wherever the required capabilities are qualified.

## References and provenance

### Internal design inputs

- Jack Agentic History Upgrade — Revised With Potential Improvements, November 12, 2026 (owner-supplied PDF; earlier architecture and historical appendix).
- Jack Kernel — Endless Context, architectural whitepaper v1.0, December 16, 2026 (owner-supplied PDF).
- Jack Evolution — Selective Long-Term Knowledge and Autonomous Discovery Architecture, revised November 12, 2026 (owner-supplied PDF).
- Long Context (owner-supplied conversation/research notes; not independent verification of product internals).
- Endless Context guidance (owner-supplied design critique).
- [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md), [Omni v1.6](../Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.6.md), [Jack Native Tools v1.0](Jack_Native_Tools_Whitepaper_v1.0.md) and the targeted Main source baseline identified in section 3.

### External research and engineering references

- [R1] Packer et al., [MemGPT: Towards LLMs as Operating Systems](https://arxiv.org/abs/2310.08560). Virtual context management precedent.
- [R2] SQLite, [FTS5 Extension](https://www.sqlite.org/fts5.html). Embedded full-text indexing and search.
- [R3] Ji, [Context Engineering for AI Agents: Lessons from Building Manus](https://manus.im/uk/blog/46yag9qXZHUYkinJgeJozh). External context and cache-aware engineering considerations.
- [R4] Wu et al., [LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory](https://arxiv.org/abs/2410.10813). Long-term recall, multi-session and temporal evaluation.
- [R5] Maharana et al., [Evaluating Very Long-Term Conversational Memory of LLM Agents (LoCoMo)](https://snap-research.github.io/locomo/). Conversational memory evaluation.

These references inform design choices and experimental methods. They do not establish implemented behavior or measured performance for Jack.

---

**Document control:** This is the consolidated future-upgrade proposal for Endless Context v2.0. Earlier papers remain historical design inputs. No active Omni requirement is amended, waived or newly imposed. Implementation and qualification status must be tracked separately. Do not interpret publication as production approval.
