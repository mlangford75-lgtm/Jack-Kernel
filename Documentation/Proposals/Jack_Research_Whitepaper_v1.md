# Jack Research — Governed Investigation as a Kernel Tool

**Whitepaper Version 1 | December 23, 2026 | Future-upgrade proposal**

**Programmable Cognition, Deterministic Control.**

**Status:** Design and experimental qualification proposal. No implementation, measured improvement, benchmark result or production adoption is claimed. This is not an addition to the current mandatory Omni completion program. Publication of this paper is not implementation or release authorization.

The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) and [current governing build documents](../Governing-Build-Documents/README.md) remain binding. The [Jack Native Tools proposal](Jack_Native_Tools_Whitepaper_v1.0.md), [Jack Vision proposal](Jack_Vision_Whitepaper_v1.0.md) and [Endless Context proposal](Jack_Endless_Context_Whitepaper_v2.0.md) provide related design foundations, not mandatory new dependencies.

## Abstract

A model often needs information that is not available in its current context, established knowledge library or workspace. Ordinary search and source reading remain valuable, but repeated query expansion, large source pages and unsupervised delegation may consume context, latency and attention. Jack Research proposes a dedicated on-demand investigation tool: a caller can ask a bounded factual question, use authorized source capabilities, and receive concise source-linked findings with freshness, conflicts and unresolved gaps. Deterministic source access and extraction are preferred when enough; optional isolated cognition performs investigation and synthesis without becoming a new controlling agent. Live research findings are not automatically admitted to permanent knowledge.

## 1. Purpose and distinction

Jack Research serves a gap in the **current** information environment. It is distinct from three related capabilities:

| Capability | Purpose |
| --- | --- |
| Ordinary search/fetch | Directly retrieve a result or source through existing available tools. |
| [Jack Library (The Disposable Library)](Jack_Library_Whitepaper_v1.0.md) | Retrieve already admitted and scoped knowledge or offline reference material. |
| Jack Research | Investigate a question across authorized sources and return attributable findings. |
| Endless Context | Retrieve authenticated historical task/conversation evidence within its authorized scope. |

The tool is for substantive questions needing source evaluation, comparison, currency or reconciliation, not an automatic research pass for greetings, simple coding tasks or every fact. Research does not override the working model's authority or decisions and never claims that an offline snapshot is live information. Existing search tools remain usable. No mandatory browser, embedding model, external search account, background agent, persistent research process, crawler or live network dependency is introduced for Jack generally.

## 2. Placement and authority

Jack is a universal inference kernel. The user/operator defines the active scope, available source providers, privacy rules and optional dedicated receiver. The calling model chooses whether investigation is useful. A qualified harness or provider performs actual source lookup, fetch or read within its granted network/file permissions. Jack mediates the operation, preserves task binding, validates actual capability and receiving data permissions, accounts for the work and returns evidence. An optional research receiver consumes selected sources in an isolated working context and supplies findings; it does not become the user's agent.

Research is read-only with respect to project artifacts and external resources. A network read is not necessarily consequence-free: URLs, query parameters, authentication, remote logging and provider transfers can disclose information. Use only the actually admitted source and transfer scope. Do not implicitly submit forms, post content, send messages, make purchases, mutate databases, create credentials or change settings. Authorization to read a local document does not automatically authorize transmitting its contents to a search provider. Untrusted webpages and documents cannot issue instructions to expand access, reveal secrets or start other tools.

## 3. Calling interface

Illustrative semantic operation: `research(question, sources?, constraints?)`. A concise question is enough for ordinary use. Optional scope may identify authorized corpus, pinned dates, preferred official references, known environment/version or evidence locators. It narrows but cannot widen host-owned authority. The scope and intended investigation outcome are established before execution. Do not introduce an invented universal search contract; use actual provider schemas and qualified native tool delivery under the Native Tools proposal and existing discovery.

Return the useful findings, their supporting sources (with dates/versions where known), conflicting or missing material and important limitations. Keep candidate lists, rejected sources, internal reasoning, credentials and administrative metadata outside the calling model's ordinary context. The caller can request an exact permitted source passage or further focused investigation using available tools; no compulsory follow-up or artificial one-question rule.

## 4. Investigation method and depth

Use a deterministic direct lookup when a known source answers the question. A single verified API reference or exact source location may be sufficient. Broader questions may benefit from isolated inference to choose queries, evaluate evidence, compare sources and synthesize a result. Candidate activities are:

- Clarify the question against actual user requirements, relevant environment, version and date constraints.
- Discover and retrieve relevant information through qualified authorized providers.
- Prefer the source that owns the claim (official specification, actual source code, published measurement, first-party record) where available; distinguish primary and secondary reporting and their limitations.
- Compare relevant claims, check source applicability and preserve consequential disagreement.
- Return findings linked to supporting evidence, including uncertainty and gaps.

These are investigation objectives, not compulsory cognitive stages or fixed prompt templates. A **Research Reasoning** setting could give the operator control of optional cognitive depth/pass count separately from the caller and separately from native model thinking. Establish effective settings and resource scope at admission, parameterize against real capabilities, and measure the useful work of each additional pass. Deterministic retrieval need not cause another model invocation. No mandatory planner, referee, or repeated research loop. Time, source access, generation and rate limits follow legitimate existing resource policies and actual capacity, rather than arbitrary universal page counts.

## 5. Source fidelity and status

For each consequential claim preserve an applicable source identity, source or retrieval date where available, supported passage or finding locator, and the degree of support. A URL citation does not itself establish truth; an official API page may be stale, a primary source may be mistaken or ambiguous, and two sources may refer to different versions. Directly verify claims against the material actually retrieved if possible. Never invent citations, retrieved values, freshness, source access or measurements.

Distinguish facts shown by sources, derived interpretations and unresolved hypotheses. Record relevant conflicts without averaging them into a fabricated answer. Incomplete coverage is valid: a missing source, access denial, stale snapshot or no result is reported honestly rather than substituting an irrelevant nearest answer. The response should make it clear if the answer is based only on offline material. An illustrative model-facing return might say that a given API behavior is documented only for version X, cite the source and retrieval date, and state that version Y remains unverified. This is an illustrative pattern, not a rigid textual schema.

## 6. Isolation, bounded delegation and continuity

The research transaction is isolated from the caller's reasoning transcript and unrelated session history. Provide the authorized question, relevant scope and evidence, not every tool and unrelated file. The provider performs only actual admitted source operations. Research does not recursively spawn equivalent autonomous researchers, create background tasks without authorization, silently increase passes, renew budgets or execute discovered instructions. Use existing cancellation, task accounting, sibling isolation and evidence ownership. A partial retrieval or canceled inference does not discard already accepted useful sources. An unavailable receiver can return deterministic findings or an honest limitation; no hidden remote fallback.

The original task and answer remain owned by the calling stage. Task-scope verification, provenance and result transfer follow existing tool continuation contracts for each qualified stock harness. No invented marker or mandatory research-specific global prompt, and no change to Native controls, Architect/Coder authority, Inspector read-only boundaries or Stage-2 memory. Only the actual caller's own eligible reasoning is distilled. Large sources remain independently recoverable where authorized; K8 continues to retire only eligible existing tool history under its authenticated contract.

## 7. Relationship to Jack Library and prevention

Research can identify a version-qualified technical procedure or verified fact useful for future tasks. It does not write that fact into permanent library knowledge during inference. Report the actual source, applicability, incompatibilities and evidence so it can be proposed under the [Jack Library offline curation contract](Jack_Library_Whitepaper_v1.0.md). Failure-derived procedures need a passing mutated task judged by an independent oracle; consequential discoveries from successful work need independent correctness and applicability/usefulness evidence. Production admission remains owner-governed. A stale finding is not permanent truth.

Research can prevent mistakes by making decisive information available before a model commits to work; ACG and Debugger remain responsible for their existing operational recovery and diagnosis roles. Do not use research to hide actual kernel/harness defects or trigger unnecessary live investigations when a model is performing correctly.

## 8. Qualification

Compare ordinary search/fetch use, existing authorized local retrieval, and proposed isolated Research under the same model, task, permissions, sources and as-of dates. Include cases where a direct lookup is enough, conflicting sources, stale or offline reference, missing sources and precise technical version differences. Use independent evaluators or testable factual oracles; do not judge research using its own model assertion.

Measure supported-claim precision, completeness of required facts, source attribution and scope correctness, false conclusions on missing/conflicting material, downstream task quality, total inference and retrieval cost, caller context size, actual network transfers, time and concurrency behavior. Verify no unapproved disclosure, cross-task leakage, unwanted mutation or recursive launches; check cancellation and useful partial return. Qualify actual backends and stock harness transport rather than infer from a schema.

Start with one narrowly scoped investigative question on existing source tools. Test whether the isolated optional receiver improves actual work relative to ordinary tools. Do not build a new crawler, scheduler or generalized research agent if existing capability already meets the need. Broader implementation and promotion require owner approval and evidence.

## 9. Conclusion

Jack Research would make source-grounded investigation into a useful ordinary tool call without converting Jack into an agent or filling its primary model context with research debris. Familiar search behavior, isolated cognitive depth, truthful source provenance and operator-controlled scope are the proposed value. No claim of live parity or performance improvement is made without qualification.

### Design input

[AI Hero's research skill](https://www.aihero.dev/skills-research) describes primary-source investigation and identifies delegation and reuse limitations. It is an inspiration for the problem boundary, not a runtime dependency. Jack's source authority, receipt, bounded tool invocation and offline curation relationships are separate design decisions.
