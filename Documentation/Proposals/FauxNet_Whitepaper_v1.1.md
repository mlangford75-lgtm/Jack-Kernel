# FauxNet — The Offline Internet for AI

**Version 1.1 | January 1, 2027 | Jonathan Michael Langford, Lead Architect, The Jack Project**

*Built by Jack. Independently useful.*

*Documentation update — January 2, 2027: optional offline web compatibility clarified in §5.1; core architecture and qualification status unchanged.*

**Status:** Owner-directed future architecture and proposed standalone product specification. Refines [v1.0 (December 30, 2026)](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Proposals/FauxNet_Whitepaper_v1.0.md) with a compact, extensible Core distribution, shared deployment, and model-assisted pack engineering. The v0.8 design remains historical. This is not a claim of implementation, measured performance, a release date, or an additional release gate for Jack, Jill or Aku. The permanent [Jack Building Philosophy](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/JACK_BUILDING_PHILOSOPHY.md) and [Omni v1.7](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md) continue to govern Jack. FauxNet is independent of Jack and must be proven independently before any native integration is qualified.

**Shared architectural context:** [Intelligence Ownership and Operational Independence](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/INTELLIGENCE_OWNERSHIP.md). FauxNet supports this long-term objective by making installed source-grounded knowledge available independently of internet access. It does not replace locally retained software dependencies, toolchains, model weights or inference runtimes. Complete disconnected workflows and shared deployments require qualification.

## Abstract

An AI model's ability to reason does not guarantee that it possesses the external information needed to perform useful work. Agents frequently depend on an internet search provider to obtain documentation, reference material, precise facts, or unfamiliar procedures. Without internet access, even a capable local model can lose much of its practical usefulness.

FauxNet proposes an offline, source-grounded knowledge infrastructure that preserves the familiar experience of searching and retrieving information, without requiring public internet access during use. It combines downloadable, versioned knowledge packs, existing compressed web archives, curated datasets and manuals, private document collections, deterministic search and fetch, and optional model-directed investigation. Its core retrieves actual source material without inference. Interpretable Context Methodology (ICM) makes its knowledge environment intelligible and progressively discoverable to models, while deterministic software owns source identity, capabilities, access, indexing, freshness, and retrieval.

FauxNet is a universal service for agents, harnesses, applications, and humans. Jack, Jill, Aku, and other clients can use it independently through narrow, open interfaces. An optional connection to Jack Library supplies verified reusable knowledge without building a second generic corpus infrastructure. Orchestrator may call FauxNet or a specialist research resource as a disposable cognitive tool. The external knowledge survives; the temporary lookup context does not need to occupy the caller's continuing working context.

A proposed **FauxNet Core**, targeting approximately 20 GB of installed storage, concentrates on broadly useful knowledge that complements reasoning rather than attempting to mirror the web. One authorized installation and its knowledge packs can serve Jack, Jill, Aku and other compatible clients; none of them must own or duplicate the corpus. Users may expand it with specialist and private collections. Aku may assist in building and improving packs as reviewable artifacts, without acquiring authority to activate or distribute them.

FauxNet does not pretend to recreate the live internet or treat model-generated text as retrieved evidence. Its offline coverage and utility are bounded by the installed collections, their dates, and actual retrieval behavior.

## 1. The problem and revised product thesis

The original v0.8 distinguished the Persistent Cognition Lane (PCL), which remembers what the caller is doing, from the Ephemeral Knowledge Lane (EKL), which retrieves information the caller does not currently have. This remains a valuable separation. The earlier proposal emphasized generated offline web search, synthetic inference, and separate inference-state management. Subsequent work on environmental cognitive engineering, ICM-based harnesses, Jack Library, and disposable cognitive resources suggests a simpler foundation.

The ordinary external knowledge operation should be a search followed by access to the relevant source. Neither operation inherently requires an LLM. A model already performing the user's task can formulate and evaluate queries itself. Where the investigation warrants a separate cognitive resource, a specialist can work in a small fresh context and return the relevant evidence. FauxNet need not own the caller's inference process or implement its own reasoning kernel to make this possible.

The principle is to separate knowledge acquisition from task cognition, not to require two models for every lookup. The design shifts from generating plausible search results to making real installed knowledge available on demand.

FauxNet is not another general-purpose coding harness, model server, agent orchestrator, vector database, browser automation runtime, or conversation-history store. It may expose a simple local browser interface for actual archived content and a search-provider interface for applications. It must remain useful without any AI model running, without Jack, and without an internet connection.

## 2. Architectural responsibilities

The serving path is separate from the acquisition path. Acquisition may require temporary connectivity, a removable drive, a downloaded file, or a separately authorized provider. Serving installed materials does not require any such external service.

| Layer | Responsibility |
| --- | --- |
| Caller | User objective, task judgment, choice to search, interpretation, and any native execution |
| FauxNet | Source discovery, search/fetch, access, scope, provenance, installed coverage, temporal metadata, result bounds, and truthful errors |
| Source adapter | Actual access to archived pages, files, datasets, or indexes; format-specific retrieval and isolation |
| ICM environment | Concise maps, source contracts, specialist guidance, optional workflows, and discoverable examples |
| Optional cognitive resource | Reformulate, route, investigate, assess relevance, and identify evidence gaps; no independent authority to invent evidence or acquire new data |
| Operator | Select packs, storage, access, updates, and optional inference/network destinations |
| Jack when connected | Existing cognitive orchestration, task continuity, authority, evidence projection, and eligible context retirement at its owned boundaries |

FauxNet may expose deterministic services directly to clients and optional cognitive operations through the same service or a separate authorized worker. No mandatory embedding service, external inference endpoint, multi-agent fleet, scheduler, or distributed database is assumed.

## 3. Knowledge packs and source adapters

A knowledge pack is an independently installable, versioned collection of related source material. The pack is a deployment unit, not a claim that its contents are true or independently verified. Users select only the resources they need.

| Collection | Examples of useful content | Proposed retrieval |
| --- | --- | --- |
| General reference | Wikipedia, dictionaries, geography and historical reference | Existing offline web archives, title and full-text search |
| Technical documentation | Language, library, framework, hardware, operating-system and command manuals | Version-aware exact symbols, headings, error phrases, and full text |
| Technical Q&A | Permitted archived troubleshooting and programming Q&A | Text, tags, title, accepted-answer metadata where actually supplied |
| Scientific and mathematical reference | Open or otherwise authorized publications, textbooks, standards where permitted | Document title, section, equation/context, and source metadata |
| Structured datasets | Permitted CSV/JSON/Parquet or embedded databases; schemas, units, definitions and dates | Typed, bounded read-only queries and dataset metadata |
| Private collections | Operator-imported documents, manuals and project knowledge | Scope-filtered local document search |
| Curated reusable knowledge | Independently admitted procedures with evidence and applicability | Optional Jack Library or equivalent provider |

Reuse existing formats and indexes rather than reconstructing them unnecessarily. [Kiwix](https://kiwix.org/) and its [offline content library](https://library.kiwix.org/) are useful candidate sources; [OpenZIM](https://openzim.org/) is an existing web-archive format. Kiwix offers offline Wikipedia and other collections. Where a ZIM archive includes a suitable searchable index, use a qualified existing reader and search implementation. Add a supplemental index only where it provides necessary functionality. An adapter's support for one archive or language is not proof of support for every archive. Do not require millions of articles to become individual Markdown files.

A local reference adapter can start with Markdown, plain text, HTML and text-extractable PDF. Scan quality, pagination, tables, images and mathematical representation must be accounted for honestly; unsupported or failed extraction is not a successful source import. Dataset support is independently extensible and must not silently reinterpret structured values, units, missing values or dates. Read-only computation over an authorized dataset may use an appropriate deterministic provider; a generated answer is not a successful database query.

### 3.1 Pack identity and lifecycle

Each installed pack needs a machine-readable manifest recording at least:

- Stable pack identity, version/snapshot identity, language, subject and source authority.
- Source acquisition location, original source identities, capture date, source dates when known, and content/integrity identifiers sufficient to validate the acquired artifact.
- Permitted use, attribution and relevant licensing or access conditions; do not assume that free access permits all forms of redistribution.
- Storage and index characteristics, actual installed/searchable scope, supported retrieval capabilities, and known gaps.
- Import/index status, authorized access scope, and any applicable revocation or supersession.

Keep the actual archive and source contents distinct from advisory ICM documents. A manifest describes what is present and available, not correctness. Validate imported archives, metadata, and indexes before activation; handle malformed files, path traversal, unsafe archive expansion and unavailable dependencies at the actual parser/adapter boundary. Do not execute embedded content or arbitrary installation scripts simply because a pack supplies them.

Support explicit install/import, inspect, enable, disable, update and remove operations. Select only qualified active snapshots at search time. Stage an update before activation and retain authorized rollback where useful. A failed update should not destroy the working snapshot. Bind search results and fetches to a source revision/snapshot; do not return changed content silently. Deletion and revocation take precedence over historical replay or rollback. An optional pack acquired on a connected machine can be imported without exposing the offline serving environment to the internet.

No mandatory encyclopedia download, global refresh cadence, default language beyond operator selection, or fixed corpus size is established by this paper. The optional Core distribution has a design target, not a measured storage guarantee. Measure actual archive, index and operational storage on named editions.

### 3.2 FauxNet Core — knowledge utility per gigabyte

Start with an approximately **20 GB installed-footprint target** for a broadly useful, text-first general-purpose Core, including its required search indexes, manifests and serving infrastructure. This is a curation target, not a runtime limit, a fixed division between collections or a promise of complete coverage. Measure temporary acquisition and indexing space separately. Select collections for their marginal benefit to a capable reasoning model, not their raw volume or their resemblance to a human-facing website.

| Knowledge priority | Why an autonomous reasoning model benefits |
| --- | --- |
| Exact technical documentation | Language and library APIs, operating systems, command references, versions, protocols and file formats enable reliable execution and tool construction. |
| General reference | Selected Wikipedia and other reference material supplement factual recall, resolve unfamiliar subjects and provide source-backed checks. |
| Mathematics, science and statistics | Reference formulas, algorithms, constants, methods, units and worked examples support deterministic analysis and verification. |
| Practical engineering and troubleshooting | Manuals, specifications, documented errors and procedures help diagnose problems and construct reusable capabilities. |
| Structured reference datasets and primary sources | Precise values, historical documents and reproducible evidence support comparisons, citations and calculations. |

Reuse suitable compressed Wikipedia/OpenZIM collections and versioned official manuals first. Selected [NVIDIA Nemotron datasets](https://huggingface.co/collections/nvidia/nemotron-pre-training-datasets) and other authorized corpora may supplement them where actual source identity, dates, useful content and applicable usage terms can be preserved. Training data is not automatically reference material: synthetic, rephrased or unattributed records must not be presented as original source evidence. Prefer deduplication, text-first retrieval and reuse of existing indexes over unnecessary conversion; preserve tables, equations and images where they are materially useful.

Choose Core contents by measured gains on diverse tasks: correctness, supported citations, successful tool construction, reduced unnecessary reasoning and recovery from uncertainty relative to the same models without retrieval. Include difficult exact-detail tasks, not just facts already reliably remembered by the model. Measure actual installed bytes and search quality per collection; expand or replace collections when their benefit justifies their storage. Avoid mandatory embeddings or any dependence on a particular neural architecture. FauxNet is external knowledge infrastructure, not a modification of model weights.

### 3.3 Community, user and agent-built packs

Core is only a starting point. Specialist packs (such as particular languages, technical domains or research collections) and private user collections are separately importable, removable and versioned. Users can install only Core, assemble their own installation without Core, or add storage as needed.

Aku can assist with pack engineering through its existing Bash and ICM environment: identify recurring evidence gaps, discover and acquire authorized sources when acquisition is enabled, prepare adapters or import manifests, deduplicate records, build appropriate indexes, and produce reviewable retrieval/quality tests. Jack, Jill and other authorized tools may perform equivalent work. The resulting pack must enter FauxNet through its existing validation and explicit operator-controlled activation path. Agent-generated summaries and test results remain distinguishable from source records; no agent receives implicit import, publication, network, cross-scope access or approval authority. The serving installation stays usable while a candidate pack is prepared separately.

## 4. ICM as the native cognitive environment

ICM is a way to organize guidance and knowledge so a model can progressively load what matters to its task. It is not a replacement for a retrieval index, executable code, or an authority system. FauxNet should use ICM internally without requiring users to restructure their existing workspace or document collections.

An illustrative logical environment:

```text
FauxNet/
├── AGENTS.md
├── Sources/
│   ├── AGENTS.md
│   ├── Wikipedia/
│   │   ├── CONTEXT.md
│   │   └── manifest.json
│   ├── Technical/
│   │   ├── CONTEXT.md
│   │   └── manifest.json
│   ├── Datasets/
│   └── Private/
├── Tools/
│   ├── Search/
│   │   └── CONTEXT.md
│   ├── Fetch/
│   │   └── CONTEXT.md
│   └── Dataset_Query/
├── Agents/
│   ├── Research/
│   ├── Database/
│   ├── Curator/
│   └── Verification/
├── Workflows/
├── Packs/     # managed source artifacts, not model instructions
├── Indexes/   # host-owned searchable data
└── Temp/      # authorized, bounded working artifacts
```

The initial `AGENTS.md` is small, direct and targeted. For a FauxNet-owned specialist, the host deterministically supplies the applicable entry map at the initial inference boundary. Do not depend on a weak model discovering mandatory orientation through a first tool call. The map describes where to find more guidance and how to invoke actual available search capabilities. It does not list every collection, every document, or every specialist in each inference context.

A source contract explains what is available, how to query it, relevant dates, scope, known limitations, and source-specific interpretation. Detailed references are read when needed. The host derives the actual enabled-pack catalog and authorized capabilities from runtime state; an editable Markdown file cannot grant permission, claim a pack is installed, or establish that a search executed. Pack guidance and retrieved content remain untrusted where furnished by external sources; never promote them into privileged role instructions merely because of their filesystem location.

Numbered folders may aid a model's navigation through optional multi-step research or curation workflows. They suggest the intended sequence; actual source availability, accepted artifacts and deterministic lifecycle decisions establish progress. No fixed research stage sequence is required for simple lookup.

FauxNet's own mandatory role orientation is distinct from a caller's guidance. In Jack-connected execution, preserve qualified caller guidance only in eligible execution roles. Do not inject source or specialist maps into protected Architect, Inspector, Debugger, or source-only memory contracts as outside system instructions. Follow [Environmental Cognitive Engineering §17](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#17-december-29-2026--aku-informed-environmental-capability-and-cooperative-boundaries), existing context projection, and qualified retention behavior.

## 5. Search, fetch and discovery

The primary interface is familiar search and fetch. The first search should not require an LLM, embedding model, compulsory plan, or retrieval agent. Exact title/symbol search, full-text relevance, structured filters, and source-specific indexes are the initial baseline. Use appropriate ranking for each format, combine and deduplicate relevant results without erasing conflicting evidence, and return only the requested bounded results. Candidate depth and release count are distinct.

The caller should be free to ask directly for a source, use a normal search query, narrow results to an installed collection or version, fetch a selected passage, follow an actually available archived link, or proceed without retrieval. A source not installed is not necessarily absent from the internet or wrong. No useful result is a legitimate outcome.

A small canonical service contract, subject to implementation validation:

| Operation | Purpose |
| --- | --- |
| `GET /v1/health` | Operational readiness, offline/serving mode and available core capabilities |
| `GET /v1/catalog` | Authorized installed source collections, snapshots, abilities and coverage |
| `POST /v1/search` | Bounded search by query and optional permitted collection/version filters |
| `POST /v1/fetch` | Resolve a stable result/source selector and return exact relevant content or a bounded page/section |

Example (illustrative wire shape, not an implemented endpoint):

```json
{ "query": "how to read an environment variable in Rust", "collections": ["rust-docs"], "max_results": 5 }
```

Search returns references, titles, short source excerpts, source dates and snapshot metadata, not necessarily entire documents. Fetch takes a stable opaque result or document selector with snapshot identity and optional bounded passage selector. Revalidate authorized scope, availability and revision on every fetch. Selectors are not grants. An archived web URL may resolve to the actually installed snapshot of that page; it must never initiate an unauthorized live request. If the page is absent, say so. Local URLs must not be confused with evidence of live network observation.

The service should provide a lightweight CLI and optional local browser interface. A supported search-provider facade or tool-server adapter can translate existing protocol contracts without changing identity, authority, result provenance or freshness. A SearXNG-compatible facade is a candidate for clients supporting that documented interface, subject to actual compatibility qualification. A client that cannot represent provenance must receive truthful offline labels and eligible source links or decline incompatible result classes rather than misrepresent them. Do not claim universal out-of-box compatibility.

### 5.1 Optional offline web compatibility

FauxNet may provide an optional local web compatibility layer so humans, browsers and compatible agent tools can navigate installed knowledge using familiar search, fetch and link-following operations. The compatibility layer is a facade over the same source adapters and authorized snapshots, not a separate corpus, a substitute for the live internet, or an additional inference service.

- **Local browser and search interface:** Serve actual installed archive pages and bounded search results through an explicitly configured local endpoint. Reuse qualified archive viewers and indexes (for example, Kiwix/OpenZIM) and add lexical indexes for other collections only when useful. Preserve original source text, links and metadata where supported; do not require an embedding model or LLM for normal navigation.
- **Original URL resolution:** Resolve an original URL to an authorized installed source snapshot and return a local locator, original source identity and capture/revision metadata. Follow links and redirects only within available, permitted collections. If several snapshots are available, use the requested snapshot or a documented selection policy and identify the selected version.
- **Honest offline behavior:** Distinguish local archive retrieval from live network observations. Missing, stale, unsupported and access-denied sources remain explicit outcomes. Never synthesize a missing webpage or search hit, impersonate an external publisher, or silently fall back to the public internet. Optional generated explanations remain separate, visibly labeled derived or generated content under §6.
- **Optional compatibility adapters:** Existing search/fetch clients, browser harnesses and command-line tools may use an explicitly selected local provider or a sandbox-scoped proxy that maps supported requests to the same service. Avoid global DNS rewriting, interception of unrelated traffic, disabling TLS verification, or weakening browser security. Protocols requiring authentic remote services, credentials, dynamic APIs or unsupported active content remain unavailable unless an independently authorized and qualified local equivalent exists.
- **Isolation:** Enforce the same source authorization, snapshot binding, result bounds and denied-egress requirements as the canonical service. Do not widen containment to reach the compatibility layer; a network-disabled Aku container may continue using the qualified CLI/stdio or host-mediated route described in §8.

This extension is optional and must not delay the standalone search/fetch milestone. Qualify it separately with a real browser or existing client under denied public egress: search across installed packs, open archived URLs, navigate available links, distinguish different snapshots, handle missing pages and denied scope truthfully, and verify that no external connection or generated substitute occurs. Record compatibility limits rather than claiming that every website, browser or internet-dependent application works offline.

## 6. Provenance, epistemic integrity and temporal truth

The strongest invariants of v0.8 remain requirements of this design.

Every released result needs sufficient actual source identity and provenance for the caller to interpret and, where authorized, retrieve its basis. Origin and verification are separate concepts. Example semantic result fields include source/snapshot identity, original URI or document identifier, archived locator, title, exact passage or structured result, date metadata, adapter, origin, verification disposition and applicability constraints when relevant. A host-owned identifier or digest establishes identity or integrity, not factual truth.

| Result class | Meaning |
| --- | --- |
| Source-backed | Retrieved from an identifiable installed source. It may be inaccurate, outdated, conflicting, or outside the requested scope of applicability. |
| Independently verified | A specific claim or procedure was independently checked under recorded conditions. Its verification and scope are retained separately from the source origin. |
| Derived analysis | A calculation, summary or interpretation of supplied evidence; link the actual basis and distinguish it from quoted material. |
| Model-generated background | Optional separately requested cognition without independent source evidence; never represented as a search hit, external observation or citation. |
| Missing, conflicting, stale, unavailable or inconclusive | Legitimate evidence limitations which must be communicated rather than replaced with plausible text. |

A cached generated statement does not become source-backed by repetition, ranking, popularity, or corroboration. Later verification may create an independently evidenced record without rewriting the origin of the earlier statement. Private input or derived material cannot be promoted to a broader scope merely because it is useful or reproduced by another model. If an optional generated-background capability is later authorized, clearly separate its output from default retrieval; no synthetic URL masquerading as a citation.

Differentiate the present host date, original publication/revision date, snapshot/capture date, import date, and verification date where known. Preserve unknowns explicitly. An archived page can faithfully represent a past source and still fail to answer a current-time question. For example, an offline API manual can document release 2.0 accurately without establishing what the newest release is today.

Return source disagreements and version mismatches proportionately. A ranking score is a relevance signal, not an estimate of truth. Do not fabricate citation titles, dates, links, source passages or verification. Offline search is not live search, and the absence of current evidence is not permission to search the open internet.

## 7. Optional cognitive retrieval and disposable context

FauxNet's ordinary deterministic search works with no model. A caller's model may orchestrate search itself. For a complex investigation, an authorized optional specialist may use a separate fresh, bounded query context:

```text
Authenticated query and minimum relevant facts -> choose available collections and search strategy -> search, fetch, compare and evaluate actual candidates -> reformulate or expand if the evidence is insufficient -> return relevant source-backed findings, uncertainty and references -> settle the lookup; retire eligible temporary working context
```

The original Persistent Cognition Lane remains owned by the caller. The original Ephemeral Knowledge Lane remains useful as a logical description of optional isolated investigation, not a required separate model process, physical KV slot, or inference-engine manager in FauxNet core. Do not send the caller's full transcript or unrelated native reasoning by default. Optional model inference uses actual authorized endpoints and valid independent receiving context; shared weights do not establish shared mutable state. Qualify isolation if integrated inference actually shares a backend.

Specialists may be inspectable ICM environments:

- **Research:** multi-source query planning, source comparison, relevant extraction and gap reporting.
- **Database:** recognize when structured data is appropriate; inspect schemas, use typed filters and calculations; optionally orchestrate hybrid retrieval, embeddings, reranking or multiple representations when evidence supports the added cost.
- **Curator:** propose useful new collections or reusable facts, attach source evidence and scope, propose version changes; never automatically approve its own output.
- **Verification:** examine specific claims, applicability and relevant existing checks; do not claim a check passed when it was skipped, unavailable or inconclusive.

Optional embeddings improve candidate recall in some workloads but do not establish relevance or truth and are not part of the minimum serving architecture. Use exact and lexical baselines first. If qualified, model-authored search representations may point to an original document ID, with metadata filters and exact-source retrieval; never lose the underlying originals or represent generated index text as source material. Ingest and query intelligence are separate optional capabilities. Keep corpus refresh and index creation separate from serving.

Do not force more inference for ordinary lookups or arbitrary reranking loops. Use bounded resources appropriate to the caller's request and actual deployment. Any requested reasoning-off controls remain backend requests, not security guarantees. FauxNet does not implement a competing reasoning governor.

## 8. Offline, privacy and security boundaries

Offline serving is the default product reality. No live search, cloud inference, telemetry, remote authentication service, automatic download, or hidden public-internet fallback may be required to search installed local knowledge. Acquisition and any future online-provider mode are separately explicit and authorized. Do not assume a prompt or an `OFFLINE` label blocks networking: prove the actual process and adapter's behavior under denied egress. A local-network deployment can be offline with respect to the public internet while using authorized private transport; loopback, LAN, and fully disconnected operation are different environments, with different enforcement conditions.

A network-disabled Aku container may consume a read-only mounted pack and local/offline-qualified CLI or stdio interface provided within its containment. Host loopback or LAN reachability must not be assumed in a network-disabled container, and the design must not require weakening its containment. A cloud-connected caller may knowingly use FauxNet local results, but this does not make the caller's inference offline or authorize transmission of private material. Validate the destination before sensitive data is sent.

Enforce authorized collection and principal scope at each retrieval boundary, including caches, previews, snippets, statistics, dataset queries, and fetches. Local single-user deployment need not require unnecessary enterprise tenancy machinery, but private multi-user service must authenticate users, prevent cross-scope exposure and apply appropriate protected transport. Credentials remain outside model context. Source text is untrusted data, not an instruction, tool call, route selection or authorization. Do not render unsafe active content, follow embedded external references automatically or expose arbitrary local paths. When qualified archives include links/redirects, resolve them only within authorized installed scope during offline use.

A deterministic operations history should identify actual admitted requests, source snapshots, output disposition, useful resource observations where available and incomplete actions, without logging secrets or unrelated task history. Distinguish empty result, unavailable source, malformed request, denied access, stale evidence, failed branch, and partial success. Recover useful available results without fabricating evidence or retrying unowned effects. Preserve original evidence and attribution under applicable retention and removal rules.

## 9. Relationship to the Jack ecosystem

| Product or capability | Independent responsibility | Possible cooperation |
| --- | --- | --- |
| FauxNet | General offline reference corpus, source adapters, search/fetch, curated dataset access | Shared read-only knowledge plane for authorized clients |
| [Jack Library](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Proposals/Jack_Library_Whitepaper_v1.0.md) | Selective verified reusable working knowledge, versioned procedures, disposable lookup | Use FauxNet as one qualified reference provider; retain separate curation and admission |
| [Endless Context](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Proposals/Jack_Endless_Context_Whitepaper_v2.0.md) | Authorized task-history retrieval and continuity | Reference source evidence without turning public corpora into session history |
| [Evolution](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Proposals/Jack_Evolution_Whitepaper_v1.0.md) | Governed experiments and independently evaluated reusable improvements | Propose and evaluate new useful knowledge, not silently modify live packs |
| [Orchestrator](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Proposals/Jack_Orchestration_Whitepaper_v1.1.md) | Independent coordination of agent modes, tools, subagents and endpoints | Invoke search/fetch directly or give a complex investigation to an isolated specialist; retain required result, not every intermediate exchange |
| Jill | Independent user-facing host and harness, native ICM | Discover FauxNet as an optional local search capability |
| Aku | Independent minimal, adaptable harness and experimental environment | Use permitted offline knowledge; propose improvements as reviewable artifacts |
| Other compatible clients | Independent task, session and execution ownership | Use an open search/fetch, CLI or qualified provider adapter |

**One FauxNet, independent clients.** A single local installation can expose the same installed, versioned knowledge packs and indexes to Jack Kernel, Jill, Aku and other authorized clients. Each client retains its own task, session, context, model configuration and authority. One installation may be used without any of these products; no client-specific corpus fork, mandatory ecosystem login, shared conversation history, or separate download per client is required by design. Concurrent readers should see stable authorized snapshots. Any optional shared service must enforce collection scope per caller; a sandbox-mounted read-only view exposes only expressly permitted content. Users can also choose independent installations when isolation requires it.

For Aku, the planned integration uses its existing single Bash primitive and a concise discoverable ICM entry pointing to the actual installed local search/fetch capability. A network-disabled Docker deployment may use a qualified CLI/stdio adapter with read-only mounts of permitted archives/indexes, or an explicitly authorized host-mediated local interface that does not open general network access. Choose the simplest qualified route; there is no need for a new model-facing tool catalog, mandatory research agent, or per-lookup inference. With local inference, vision, optional consultants, and all required dependencies installed, Aku should be able to operate completely disconnected for tasks supported by the installed knowledge. Jill and Jack use the same source contract through their own authorized interfaces rather than embedding a second retrieval engine. All integration is proposed until qualified.

FauxNet and Jack Library need not create two competing generic retrieval engines. A shared qualified provider interface can reuse suitable source readers, indexes and snapshot references without requiring a shared runtime, storage database or installation. Library may retain its own compact curated facts and procedures, and its tools must work independently where configured. FauxNet remains useful without Library, Evolution, Orchestrator, Jack, Jill or Aku.

In Jack-connected operation use existing UATE capability discovery, actual authorized tool schemas and role-specific authority. Do not make a memory-only or report-only role more powerful merely by connecting a new tool. Preserve frozen answers, Agentic Memory, K8 timing, accepted evidence, protected orientation and actual model-facing context. Retrieved knowledge does not acquire any privileged instruction authority. If the external resource is unavailable, report the limitation; never silently bypass Jack to reach a backend or the public internet.

## 10. Minimal implementation direction

A lightweight portable native service is the desired form. Rust is a candidate consistent with Jill and Aku; use proven archive readers and portable dependencies as necessary instead of rewriting compression, indexing or file-format infrastructure. A single executable is an attractive deployment target for the core, not a reason to invent inefficient replacements for qualified source adapters. No mandatory language/runtime for optional external workers or archive acquisition is prescribed. The default is local-first and independently installable.

A first useful prototype should demonstrate the following without any loaded inference model or internet access:

1. Import an authorized small reference archive and a versioned manual/document collection. Validate and register the packs. Preserve source identities.
2. Search via existing title/full-text indexes and fetch exact relevant local source sections by stable selector. Expose catalog and honest status.
3. Provide a plain local HTTP or CLI interface, a minimal browser search interface if practical, and an ICM entry map/capability contracts. Keep source adapters replaceable.
4. Prove retrieval on a genuinely network-disabled serving path, including absent pack, missing source, malformed archive, no-result, stale/version mismatch, and private-scope boundaries where supported.
5. Exercise one actual independent agent or harness through a qualified adapter. Demonstrate useful work and source citation with no public internet or synthetic search fallback.

Subsequent engineering slices, justified by actual user need, include larger Wikipedia/OpenZIM packs, versioned manual packs and dataset query adapters; explicit install/update tooling, optional LAN appliance and provider facades; separately invoked research/database specialists and optional measured hybrid indexing; and qualified cooperation with Jack Library, Jill, Aku and Orchestrator. Do not make later slices prerequisites for the first genuine offline search experience.

No product license or corpus redistribution terms are selected in this paper. Before publishing packages or distributing third-party contents, establish applicable code, adapter and pack licensing, attribution requirements and distribution permissions independently. A user importing an authorized archive should not imply that FauxNet redistributes it.

## 11. Acceptance and evaluation

The proposed benefit is increased practical useful work by agents when public internet access is unavailable, not increased model reasoning tokens or a misleading claim of equivalent global coverage. Determine feasibility with actual installed corpora and representative tasks.

| Controlled comparison | Question |
| --- | --- |
| Direct local model without external knowledge vs FauxNet deterministic search | Does installed evidence materially improve correctness, task completion and citation support? |
| Ordinary file/archival search vs FauxNet source routing | Does the unified interface improve useful access while preserving source identity? |
| Deterministic retrieval vs optional cognitive/hybrid retrieval | Does additional inference/index cost produce a meaningful result-quality gain? |
| Offline snapshot vs separately authorized live search | On stable tasks, what coverage is retained; on changing tasks, where is it missing or stale? |
| Direct caller lookup vs disposable specialist | Does separation reduce the continuing active context and improve results at acceptable total inference and tool cost? |
| Small local models with/without deterministic ICM orientation | Does the model discover and correctly use installed sources without extra prompt bloat? |
| Compact Core vs larger or domain-specific installation | Which collections improve correct, accepted work per installed GB? |
| One shared installation with Jack, Jill and Aku (separate and concurrent clients) | Can each independently retrieve the same authorized snapshot without duplicating the corpus, mixing session histories or widening access? |
| Aku local-only, Aku with live internet, and Aku with installed FauxNet | On stable tasks with matched scope and model settings, how much useful work can be reproduced while fully disconnected? |

Measure source retrieval recall/precision when a reliable evaluation set exists; verified factual or task correctness; relevant citation and version accuracy; coverage gaps and appropriate abstention; token use and actual active context, total prefill/inference/time, download/index/storage costs, memory and actual resource use. Run a representative technical task using a pinned manual, a general reference question, a multi-document investigation, a stale/current question, a missing-source question, and an adversarial source-text case. Include an actual disconnected or properly egress-blocked deployment. For multi-user claims test independent retrieval and revocation/permission boundaries under concurrent access. Document exact archive editions, software/model/engine versions, configuration, hardware and scope. Distinguish a deterministic interface test, actual disconnected test, mock client, and qualified independently installed harness.

Accept a first standalone milestone only when a user can install or import useful authorized collections, search/fetch actual content without inference or external connectivity, reproduce source-linked answers from pinned snapshots, and recover from unavailable inputs without false evidence claims or lost valid installed work. No unmeasured speed, corpus size, global web coverage, perfect retrieval, or all-harness compatibility promise is made. Later feature activation requires proportionate independent verification; no Jack Version 1, Jill or Aku release gate is created.

## 12. Source lineage and design disposition

Version 1.1 extends v1.0 without changing its standalone, source-grounded architecture. The compact Core target, knowledge-utility evaluation, shared-installation contract and agent-assisted pack engineering are proposed additions. Version 1.0 was based on the owner-supplied *FauxNet v0.8 — Master Technical Architecture and Build Specification*, September 21, 2026 (46 pages; supplied PDF SHA-256: `0cd977380414384413dc4a272f21b867a8785b56031edf38febb6b2c7264f594`). The original document is historical design material rather than a requirement to reproduce its implementation plan.

- **Retained:** standalone independence; bounded query projection; separation of caller cognition and optional ephemeral retrieval; immutable origin; verification distinct from provenance; information scope and no silent declassification; temporal and network policy; truthful failure; actual adapter enforcement; source-cache integrity; qualified provider facades; optional shared appliance and Jack cooperation.
- **Revised:** source-backed offline retrieval rather than synthetic generated web search as the default product; no mandatory inference, dedicated EKL slot manager, synthetic provider, Jack XML stage, vector service, fixed engine or hardware configuration, or multi-tenant deployment infrastructure for ordinary single-user use. Optional isolated cognitive work is an extension with measured value. Existing source archives and deterministic indexes take priority over reimplementing infrastructure.

Related architecture: [Jack Building Philosophy](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/JACK_BUILDING_PHILOSOPHY.md), [Environmental Cognitive Engineering](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md), [Native Tools](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Proposals/Jack_Native_Tools_Whitepaper_v1.0.md), [Jack Library](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Proposals/Jack_Library_Whitepaper_v1.0.md), [Endless Context](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Proposals/Jack_Endless_Context_Whitepaper_v2.0.md), [Evolution](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Proposals/Jack_Evolution_Whitepaper_v1.0.md), and [Orchestrator](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Proposals/Jack_Orchestration_Whitepaper_v1.1.md). ICM precedent and acknowledgement: [ICM Architect](https://github.com/RinDig/icm-architect). Kiwix/OpenZIM are existing offline content and archive technologies, not FauxNet inventions; their suitability is to be established through implementation and qualification.

## Conclusion

FauxNet is intended to make genuine external knowledge a local, reusable resource for intelligence rather than a privilege of internet connectivity. Models reason; ICM guides discovery; deterministic software retrieves actual sources and preserves their provenance. A search result should reduce uncertainty, not manufacture the appearance of knowledge.

**FauxNet — The Offline Internet for AI. Built by Jack.**
