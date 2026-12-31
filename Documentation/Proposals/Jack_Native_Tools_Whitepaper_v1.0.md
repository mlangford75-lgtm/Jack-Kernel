# Jack Native Tools

## A Universal Computational Capability Layer for the Jack Kernel

**Whitepaper v1.0 | December 17, 2026 | Proposed experimental architecture**

**Programmable Cognition, Deterministic Control.**

### Abstract

Language models routinely expend reasoning on work that is not fundamentally cognitive: finding executable programs, constructing platform-specific commands, performing exact arithmetic, navigating file formats, or translating a request into a temporary script. Such work increases latency, consumes context, creates opportunities for failure and makes otherwise identical tasks dependent on the model, agent harness and operating system.

Jack Native Tools (JNT) proposes a small, capability-aware interface between model cognition and established computational engines. Jack would own tool discovery, dispatch, authority, evidence, recovery and continuity, while replaceable open-source providers perform specialized operations. A model could solve an equation, capture a rendered page, inspect an image or parse a document without first learning how to assemble the necessary local software stack. Where the receiving model already supports vision, Jack would deliver visual evidence directly to its native multimodal input rather than require a second model.

The objective is not to build another monolithic agent framework or duplicate every harness tool. It is to establish a portable, governed execution interface that makes useful computation accessible to interchangeable models. This paper defines the proposed architecture, tool families, security boundaries, mathematical and visual prototypes, integration strategy and evidence required before promotion. JNT is an experimental proposal, not an assertion of an implemented or benchmarked capability. Existing Omni obligations remain unchanged.

## 1. The problem: cognition consumed by operational friction

A model should decide what needs to be accomplished, formulate operations, interpret evidence and verify the result. It should not routinely have to rediscover deterministic execution details that a stable host interface can resolve once.

Consider an operator-provided Jack execution trace dated December 17, 2026. The request was simple: take a screenshot of a clock application, save it in the workspace and review it. The model successfully located Chrome, overcame a failed capture, saved a PNG and used the image-reading tool. However, it first explored installed programs, searched the filesystem, composed headless-browser commands, recovered an access-denied error, copied an artifact and interpreted shell output.

| Recorded operation | Time |
|---|---:|
| Discover available browser and Node tooling | 0.2 s |
| Search filesystem for browser executables | 16.8 s |
| Resolve Chrome installation | 0.1 s |
| Attempt capture; access denied | 0.8 s |
| Capture to a temporary path | 0.9 s |
| Copy image to the workspace | 0.1 s |
| Read the image | Not recorded |
| Recorded tool time, excluding image read | **18.9 s** |

Six shell calls and one image-read call were recorded. About 89% of the measured tool time came from one broad filesystem search. The model also spent reasoning on the meaning of file-listing columns, invoked Chrome with its sandbox disabled, and the later memory output misstated a successful capture parameter (2,000 ms rather than 3,000 ms). These observations are not evidence of a failed overall task; they illustrate avoidable operational work and loss of precision when exact host facts must be reconstructed from model prose.

The trace reports a successful visual review and a 395,555-byte screenshot. The underlying image, complete backend payload and token totals were not supplied with the trace; this paper does not independently certify visual correctness, native vision delivery or an achieved speedup. The proposed comparison must obtain those missing measurements in a controlled experiment.

The design opportunity is broader than screenshots. Models often write programs to perform a calculation, parse a document, analyze a data file or find a symbol in code. When a mature library already provides that operation, repeated program synthesis is often unnecessary.

## 2. Thesis and design philosophy

**Models own cognition. Harnesses own user interaction and application workflows. Jack owns the cognitive execution environment. Providers supply specialized computational capabilities.**

JNT should act as an AI-oriented system-call abstraction. The analogy is architectural, not literal: Jack runs in user space and cannot substitute for operating-system privilege separation, scheduling or memory protection. Its responsibility is to make an operation available under a stable contract, identify the authorized execution environment, preserve its outcome and return the result to the correct task.

The tool abstraction separates an operation from the mechanism used to implement it. A request to solve an equation describes a mathematical object and domain, not a Python program. A request to capture a page describes the target and capture conditions, not Chrome's installation directory or shell syntax. The same operation may use different qualified providers on different systems while retaining equivalent semantics.

The permanent Jack Building Philosophy governs the proposal: universality, resilience, useful-work preservation, genuine security, model-independent continuity, cognitive separation and efficiency. Do not add a provider merely because it is available. Do not turn native tools into mandatory paths for tasks already served effectively by the harness. Do not equate deterministic computation with infallibility: incorrect inputs, unsupported domains and library limitations can still produce incorrect conclusions.

### 2.1 Scope and non-goals

JNT should complement existing harness tools and MCP integrations, not replace them. The initial experiment excludes general shell execution, arbitrary Python execution, unrestricted browser automation, autonomous installation, training new models, persistent agents and a separate task scheduler. These capabilities may already be available through authorized external mechanisms; they are not prerequisites for native mathematics or image capture.

This is not a new mandatory Omni completion dependency. Promotion would require explicit owner approval, qualified behavior and an evaluation of the incremental cost and benefit. No new service should be built merely to give the concept a name.

## 3. Proposed architecture

JNT is a capability surface within Jack's existing tool execution and lifecycle machinery. The smallest useful implementation adds provider descriptors and adapters to the established authority and result path. It does not create an independent tool authority, evidence ledger or cognitive orchestrator.

| Layer | Responsibility |
|---|---|
| Harness and user | Supply task, legitimate tool grants, executor scope and presentation of results. |
| Receiving model | Select a tool, formulate a request, interpret the result and decide subsequent work. |
| Jack kernel | Resolve capability, validate arguments and effects, bind the operation to owned task and stage, dispatch, record results and project evidence. |
| Provider adapter | Translate the stable operation contract to a concrete library or executable; return structured results and failure facts. |
| Execution environment | Run under the appropriate OS identity, filesystem and network boundaries, with resource isolation and cancellation. |

### 3.1 Capability-aware exposure

A capability is eligible only when its provider is operational, its executor is reachable and authorized, the receiving model and transport support the relevant input/output format, and the stage may perform its effects. A text-only model may request an authorized screenshot artifact without being able to interpret the pixels. A visual-review tool must not be advertised as usable merely because the model has a multimodal name: the actual backend and result transport must be qualified to deliver images.

Provider descriptors should declare operation/schema version, supported features and formats, dependency identity, required effects, execution location and result semantics. Reuse existing discovery mechanisms; check installation and actual callable functionality at a suitable boundary, not by repeatedly launching probes during every model inference. Unknown capability remains unknown. Never silently send images to a cloud service or install an optional dependency on behalf of the model.

Use a compact visible catalog. Start with a small stable set of schemas and operation enums that weak models can reliably select. Expose relevant installed tool families through configuration and existing stage controls, not a new mandatory model-based routing pass. Do not re-project a changing tool catalog on every continuation when nothing has changed; assess schema and cache overhead before broader adoption.

### 3.2 Ownership and routing

Distinguish the model inference host, Jack process and workspace executor. They may be on separate machines. The provider that accesses a workspace must run in, or receive an explicitly authorized transfer from, the correct executor environment. A path written by the model is not proof of access or identity. Never resolve it against Jack's unrelated local working directory.

Where the existing kernel can execute a pure operation locally, it may handle it without sending an executable call to the harness. For workspace-bound operations, use the established executor or a qualified adapter bound to the correct environment. Both paths must preserve the same task ownership, authorization and evidence semantics. Harness tools and native tools may coexist; routing must have unambiguous host-owned identities, not inferred name similarity.

A change of model, provider or backend does not reset task accounting or authorize replay of completed effects. If a receiving model cannot consume the original artifact, retain it and use a qualified representation or report the limitation. Ordinary tools must remain usable when JNT is absent or disabled.

### 3.3 Tool result contract

Illustrative tool contract fields, not a new wire protocol:

| Field | Semantics |
|---|---|
| Operation and schema version | Stable provider-independent meaning. |
| Call ID and task/stage binding | Host-owned correlation, never a new grant from model arguments. |
| Provider and execution provenance | Actual implementation, version and executor identity where verified. |
| Outcome | Completed, failed, incomplete or unknown; distinguish reported and independently verified facts. |
| Result | Typed data, exact or approximate value, text, media or authorized artifact reference. |
| Evidence and effects | Input/output identity, relevant settings, observed changes, unresolved effects and limitations. |
| Resource usage | Measured elapsed time and relevant computational cost; separate from model-token usage. |

Return ordinary tool results through Jack's existing continuation machinery. Keep evidence independently of model prose. Failed operations should provide useful diagnostic facts, not be treated as successful; incomplete or unknown effects should not disappear when a later stage succeeds. Use existing ACG mechanisms for consequential repeated failures rather than introducing another supervisor. Preserve large or unique artifacts according to existing retention and privacy policy, and make eligible evidence recoverable without inventing content from a hash. A fingerprint establishes byte identity, not the truth of a claim or proof of an external effect.

## 4. Mathematical computation

The AI Mathematical Olympiad (AIMO) competitions demonstrate that language-model reasoning can be paired with external computation. Numina's first Progress Prize solution described training with interleaved Python programs and their outputs [1]. The AIMO-2 winning solution reported extensive tool-integrated reasoning data and code execution [2]. These are precedents for the approach, not proof that a particular Jack tool schema will improve a specific model's results. Jack need not reproduce competition training pipelines, ensembles or contest-specific final-answer extraction.

### 4.1 Mathematical engine

Start with a small set of exact and approximate operations. Python's integer, rational and decimal arithmetic provide a lightweight baseline [3]. SymPy provides symbolic expression manipulation, solving and calculus [4]. mpmath is a candidate for arbitrary-precision numerical evaluation. The interface should distinguish exact arithmetic from floating-point approximation, specify precision and domains, and return mathematical conditions rather than claiming that every problem has a closed-form solution.

Candidate operations include arithmetic and fractions, expression simplification, expansion and factorization, equation/system solving, differentiation, integration, limits, modular arithmetic, number theory, matrix operations and numerical root finding. Additional providers may extend the contract to statistics, optimization and constraint solving, without requiring the model to learn their APIs.

**Illustrative model-generated request**

```json
{
  "operation": "solve",
  "equation": "x^4 - 5*x^2 + 4 = 0",
  "variable": "x",
  "domain": "real",
  "exact": true
}
```

**Illustrative result**

```json
{
  "status": "completed",
  "solution_type": "finite_set",
  "solutions": ["-2", "-1", "1", "2"],
  "exact": true,
  "domain": "real",
  "verification": "Each root satisfies the original polynomial."
}
```

The polynomial factors as (x² − 1)(x² − 4), establishing completeness for this example. A production result must record actual engine output and actual checks, not merely emit a convincing verification string. For general symbolic problems, a conditional solution set, unevaluated expression or unsupported operation is meaningful evidence. Numerical methods must report precision and residuals as appropriate; finding one root is not necessarily finding all roots.

### 4.2 Safe computation is not arbitrary code execution

The mathematical expression input is a language of mathematical data, not a Python expression to evaluate. SymPy's standard expression parsing documentation warns that its parser evaluates Python code and must not be used on untrusted input without appropriate safeguards [5]. The adapter should construct mathematical objects from explicitly supported syntax or structured expression trees; do not forward arbitrary model strings into `eval`, unrestricted `sympify`, imports or executable callbacks. Unsupported notation should produce a recoverable, informative error rather than silently change the mathematical meaning.

Use real worker/process isolation for untrusted computation and cancellation of runaway algorithms. Mathematical complexity can exhaust memory or CPU even without arbitrary code. Respect legitimate operator resource controls and available capacity; do not impose an arbitrary reasoning limit or silently truncate a useful mathematical result. Return partial evidence and unresolved work accurately where supported. A solver's result is conditional on the model's formulation and supplied assumptions.

### 4.3 Advanced providers

| Candidate | Potential extension |
|---|---|
| mpmath; Python-FLINT | High-precision numerical work; fast exact number theory and algebra. |
| NumPy; SciPy; statsmodels | Linear algebra, numerical methods, statistics and scientific computation. |
| Z3 [6] | Satisfiability, logical constraints and counterexample generation. |
| OR-Tools [7] | Combinatorial optimization, scheduling and routing. |
| Pint; optional SageMath | Units and dimensions; broader mathematical computation. |
| Optional Lean | Formal proof checking under an explicitly supplied formal statement and environment. |

These are candidates, not a mandatory bundled distribution. A satisfiability solver may return unknown; an optimizer may return feasible but not optimal. Formal proof checking validates the formal proposition, not whether the model formalized the original natural-language task correctly. Preserve such distinctions in results.

## 5. Visual capabilities and native model vision

### 5.1 Capture and interpretation are separate

A screenshot is a deterministic artifact of a rendering operation under specified conditions. Interpretation is a cognitive task. If a receiving model supports native image input, use that same model to examine the captured image in its next ordinary inference. A visual encoder is typically part of a compatible multimodal inference system, not a standalone source of natural-language descriptions. JNT should not presume access to internal encoder embeddings or transplant them across unrelated models.

Playwright provides a mature browser screenshot interface [8]. Its isolated browser contexts can help separate session state [9], but are not a substitute for OS-level filesystem, network and process containment. LM Studio documents multimodal image input through its SDK [10]; the actual OpenAI-compatible or other backend transport still needs validation. Pillow can perform non-cognitive image processing; an optional OCR provider can extract text when that is useful without claiming to understand the full image.

### 5.2 Proposed workflow: screenshot and review

```json
{
  "source": "clock.html",
  "output": "clock-screenshot.png",
  "viewport": {"width": 1280, "height": 1000},
  "capture": {"wait_ms": 3000},
  "return_image": true
}
```

Jack resolves the source and authorized destination in the actual workspace, checks the browser provider, renders in an isolated execution context, captures the image and verifies the artifact's basic identity. Return the image bytes through the existing multimodal projection or an authenticated artifact reference that can be resolved into the receiving model's native format. Record actual dimensions, format, capture conditions, provider and result identity. If a path cannot be written, distinguish permission failure from a broken provider and preserve an eligible temporary result without bypassing the destination policy.

Use meaningful page readiness conditions where available. A fixed wait is an illustrative capture option, not a guarantee that a page is fully rendered or animated correctly. If the provider cannot reproduce a requested timing or browser condition, report the actual condition rather than claim equivalence. Never disable browser sandboxing simply to make capture succeed.

The model can then evaluate the layout, clock hands and digital readout against the original request. A static image can support observations about a single rendered state; it does not by itself prove dynamic behavior across time. Verify animation with suitable multi-frame or programmatic checks when the task requires it.

### 5.3 Visual-tool families

`jack_screenshot` captures a page; `jack_view_image` delivers an existing image to the receiving model; `jack_image_info` reads image properties; `jack_crop_image` and `jack_image_compare` support focused inspection and reproducible comparisons. Keep these interfaces compact, or group related operations when doing so helps real model selection. Capturing pixels and saving them are separable effects: read-only inspection may consume an in-memory render only if the renderer itself is contained; writing the requested artifact requires the appropriate authorization.

A separate OCR or vision-language provider is optional and explicitly selected when needed. It must not become an obligatory extra model call for a model already capable of inspecting the image. Do not claim that OCR is equivalent to vision. A text-only fallback can report metadata and extracted text, but visual conclusions require actual visual evidence.

## 6. Candidate universal tool catalog

The following is a design inventory, not a promise that every library will ship with Jack. Promote capabilities according to observed operational friction, portable semantics, provider maturity, total installation cost and measurable benefit. Many ordinary file and search operations already exist in harnesses; native versions are justified only where they close a meaningful interoperability or capability gap.

| Family | Proposed tool surface | Candidate open-source providers |
|---|---|---|
| Mathematics | `jack_math` | Python standard library, SymPy, mpmath |
| Vision and capture | `jack_screenshot`, `jack_view_image` | Playwright, native multimodal transport |
| Image operations | `jack_image_process`, `jack_image_compare`, `jack_ocr` | Pillow, OpenCV, scikit-image, Tesseract [11] |
| Code intelligence | `jack_code_search`, `jack_code_structure` | ripgrep, ast-grep, Tree-sitter [12] |
| Code analysis | `jack_code_analyze`, `jack_code_references` | Ruff, language servers, optional analyzers |
| Documents | `jack_document_read`, `jack_pdf_read` | MarkItDown [13], pypdf, PDFium, optional Docling [14] |
| Data | `jack_data_query`, `jack_statistics` | DuckDB, NumPy, SciPy, statsmodels |
| Spreadsheets | `jack_spreadsheet` | openpyxl, qualified formula engines where needed |
| Charts | `jack_plot` | Matplotlib, Plotly |
| Optimization | `jack_constraints`, `jack_optimize` | Z3, OR-Tools |
| Media | `jack_media_info`, `jack_video_frames`, `jack_transcribe` | FFmpeg, ffprobe, whisper.cpp |
| Verification | `jack_validate`, `jack_hash` | jsonschema, Python hashlib and format-specific parsers |
| Environment | `jack_environment`, `jack_datetime` | Python standard library, psutil, zoneinfo |
| Offline knowledge retrieval | [Jack Library](Jack_Library_Whitepaper_v1.0.md) — provisional `library_search` and `library_fetch` | Local exact/full-text index, e.g. SQLite FTS5; independently curated sources |

A code structure provider should return syntactic facts and distinguish them from semantic references that require a language server. A document converter should identify extraction limits, page references and whether OCR was used. A spreadsheet tool should distinguish stored formulas, cached values and actual recalculation. A data tool must not expose unrestricted SQL to filesystem or network resources; DuckDB's own security documentation recommends OS-level isolation for untrusted queries [15]. A transcription tool may use a specialized local neural model; it is not a deterministic proof of the audio's meaning. All providers must represent their limitations honestly.

## 7. Authority, security and resilience

JNT must be governed by actual effects, not the tool name. A nominally read-only tool can start a browser that loads active code or accesses remote resources. A solver can consume unbounded memory. A document parser can encounter malformed or hostile content. A database query can access files, secrets, network connections or extensions. A successful function return does not prove authorized execution.

| Stage or agent | Proposed availability under existing authority |
|---|---|
| Native and general Agentic | Authorized capabilities compatible with the active task, receiving model and tool contract. |
| Architect and Inspector | Pure computation and truly contained inspection; no new mutation or external-action authority. |
| Coder-Coder | Authorized inspection and artifact creation/modification, including screenshot saving where permitted. |
| Debugger and Debugger Deep | Diagnostic computation and inspection consistent with their report-only role; no expanded mutation authority. |
| Agentic Memory | No native tools; existing current-turn native-reasoning-only contract is unchanged. |

These are eligibility principles, not a grant for every listed tool. Respect genuine stage restrictions and separately authorized user scope. A contained rendering provider may be eligible for a read-only stage; an unrestricted browser or arbitrary shell is not made read-only by its schema or a prompt.

### 7.1 Real security boundaries

- Validate and authorize each operation at the real execution boundary. Use resolved identities and enforce path and symlink/reparse-point policies with OS protections appropriate to the executor. Do not claim path checking alone confines arbitrary subprocesses.
- Use restricted worker identities and actual filesystem/network controls where needed. Separate browser profiles and credentials; default to no ambient secrets and no unauthorized network access. Browser navigation, document resources and database operations may have indirect effects.
- Validate inputs and formats without converting untrusted data into executable code. Treat retrieved text, OCR, HTML, images and documents as data, not host instructions or new authority.
- Handle dependency provenance, versions, licenses, model weights and native executables explicitly. An open-source library does not make every bundled browser, model, codec or distribution arrangement automatically compatible.
- Respect cancellation and resource isolation. Native tools must not monopolize the inference service or interfere with unrelated requests. Record actual partial outcomes; do not rerun a possible mutation just because an acknowledgement was lost.

### 7.2 Continuity and evidence

Native tool calls should follow the same authenticated task lifecycle as harness calls. On completion, retain useful results and independently valid siblings. If execution is interrupted, preserve known evidence, mark unknown outcomes accurately and use the existing continuation/recovery infrastructure. For artifact-generating operations, prefer transactional placement and evidence of the resulting bytes. Exactly-once external effects cannot be guaranteed merely by assigning an ID; never claim this where the provider cannot corroborate it.

JNT must remain compatible with Extension's experimental goal of fresh cognition over existing evidence. A fresh Architect should be able to inspect a screenshot or calculation from the preceding cycle without triggering it again solely to reconstruct history. The normal memory stage continues to distill its own current-turn source under the existing contract; native results do not become an additional mandatory memory input. Existing retention and retrieval mechanisms determine when exact historical evidence is still required.

## 8. Implementation and operational economics

The proposed implementation is intentionally incremental. Start with capability descriptors, a pure-computation adapter and a workspace-bound capture adapter using existing runtime boundaries. Prefer ordinary library calls over a persistent service. If a particular provider requires a worker process for real isolation, use the platform's appropriate execution mechanism rather than claiming in-process restrictions are a sandbox.

Offer a minimal core plus optional dependency groups. Python's standard library can supply elementary computation and metadata without adding packages. A mathematics extra could add SymPy and mpmath. A visual extra could add Pillow and Playwright, with its browser installation handled explicitly by the operator. Native engines such as solvers, OCR and FFmpeg remain optional. Qualify the actual Python version, platform, architecture, native wheels and licensing before choosing a dependency set. Where a provider is unavailable, leave the normal authorized harness route intact and report the missing capability.

The model should not spend tokens on installation or environmental discovery each time it calls a qualified tool. Conversely, a large catalog may cost more prefill than the work it saves. Stable compact schemas, provider reuse and observed capability data can reduce that overhead. Do not assume zero cache penalty or free computation: CPU-intensive solvers, browsers and native workers compete for CPU, RAM and I/O; GPU-backed OCR/transcription can compete for VRAM. Measure throughput and latency under realistic concurrent workloads.

## 9. Experimental development order

| Package | Scope | Acceptance focus |
|---|---|---|
| JNT-0 | Existing tool/authority audit, provider descriptor and dispatch seam | No parallel authority or regression in existing tool behavior. |
| JNT-1 | Exact arithmetic and symbolic math | Safe expressions, exact/approximate distinction, domains, failures and cancellation. |
| JNT-2 | Screenshot capture and native image delivery | Actual image delivery, authorized save, contained inspection, cross-executor identity. |
| JNT-3 | Select code/document/data capabilities | Measured benefit over existing harness tools; format and provenance correctness. |
| JNT-4 | Specialized solvers and optional media engines | Provider-specific qualification, cost and genuine community demand. |

Only JNT-0 through JNT-2 are recommended for the first prototype. JNT-3 and JNT-4 remain conditional. The complete catalog is not a completion checklist. Do not build a generalized infrastructure project before the two first capabilities demonstrate an advantage.

### 9.1 Qualification and community demonstrations

Run matched comparisons with JNT disabled and enabled using the same model, quantization, context capacity, effort profile, harness, workspace state, backend and equivalent task authority. Include weak local and stronger models and at least two independent harness/OS combinations before claiming universality. Use multiple trials rather than attributing a single stochastic success or failure to Jack. Test ordinary authorized workflows, missing providers, model modality mismatch, malformed inputs, resource exhaustion, cancellation, partial effects, concurrency, restart boundaries and independent sibling results.

Measure end-to-end correctness as the primary outcome, then completed tool calls, failed operations, generated reasoning/output tokens where trustworthy, rendered input/prefill overhead, elapsed time, CPU/RAM/VRAM, artifact correctness and operator setup cost. Compare total resource use rather than merely reducing the number of tool calls. For mathematics, use exact reference cases, numerical tolerance cases, adversarial expression inputs and examples for which the correct answer is unknown or conditional. Selected AIMO-style problems may supplement the suite, subject to dataset licensing and contamination considerations; do not equate calculator success with olympiad-level reasoning.

The clock screenshot is a useful first public demonstration. Publish the original task, exact configuration, comparable traces, resulting images, measured correctness and resource costs. The target workflow is a single native capture operation with an image result followed by ordinary model review; actual tool count and latency are results to measure, not predictions to present as achieved facts.

For a mathematics demonstration, ask a model to solve a problem requiring exact arithmetic, symbolic solving and verification. Compare its stock shell/Python workflow with `jack_math`. Include a case where the solver cannot complete symbolically, so the audience can see the handling of a real limitation. Keep these examples and benchmark records outside governing documents. Promotion should depend on observed usefulness without unacceptable authority, continuity or performance regressions.

## 10. Conclusion

Jack Native Tools extends the cognitive-kernel concept with a stable interface to specialized computation. It provides a way to move operational complexity out of model-generated reasoning while retaining the model's responsibility for intent, judgment and verification. Its potential advantage is not the invention of new computational engines, but the disciplined integration of mature engines across interchangeable models, harnesses and authorized execution environments.

Begin with exact mathematics and screenshot capture using native model vision where supported. Preserve existing tool paths, stage authority, evidence and accounting. Measure the results against actual alternatives. Adopt additional providers only when they materially improve useful work.

**The purpose of a Jack-native tool is to remove avoidable operational work from cognition, not to replace cognition or weaken its execution boundaries.**

## References and design inputs

- [1] Numina / Hugging Face, [How NuminaMath Won the 1st AIMO Progress Prize](https://huggingface.co/blog/winning-aimo-progress-prize), 2024.
- [2] [AIMO-2 Winning Solution: Building State-of-the-Art Mathematical Reasoning Models with OpenMathReasoning dataset](https://arxiv.org/abs/2504.16891), 2025.
- [3] Python documentation, [Decimal arithmetic](https://docs.python.org/3.14/library/decimal.html) and [Rational numbers](https://docs.python.org/3.14/library/fractions.html).
- [4] SymPy documentation, [Solve Equations](https://docs.sympy.org/latest/guides/solving/index.html) and [Solveset](https://docs.sympy.org/latest/modules/solvers/solveset.html).
- [5] SymPy documentation, [Parsing](https://docs.sympy.org/latest/modules/parsing.html), including the untrusted-input warning.
- [6] [Z3 Theorem Prover](https://github.com/Z3Prover/z3).
- [7] Google, [OR-Tools](https://developers.google.com/optimization).
- [8] Playwright Python, [Screenshots](https://playwright.dev/python/docs/screenshots).
- [9] Playwright Python, [Browser context isolation](https://playwright.dev/python/docs/browser-contexts).
- [10] LM Studio, [Image Input – TypeScript SDK](https://lmstudio.ai/docs/typescript/llm-prediction/image-input).
- [11] [Tesseract documentation](https://tesseract-ocr.github.io/tessdoc/Home.html).
- [12] [Tree-sitter documentation](https://tree-sitter.github.io/tree-sitter/).
- [13] Microsoft, [MarkItDown](https://github.com/microsoft/markitdown).
- [14] [Docling](https://github.com/docling-project/docling).
- [15] DuckDB, [Security guidance](https://duckdb.org/security) and [Securing DuckDB](https://www.duckdb.org/docs/current/operations_manual/securing_duckdb/overview).
- Jack Kernel, [permanent Building Philosophy](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/JACK_BUILDING_PHILOSOPHY.md) and [Omni Whitepaper v1.6](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/main/Documentation/Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.6.md), governing context; this proposal does not amend either document.
- Operator-provided clock screenshot and review execution trace, December 17, 2026 (unpublished; example summarized in section 1). No external performance claim is inferred from the trace.

## 11. Environment-first native capability implementation

The [Aku working reference](https://github.com/mlangford75-lgtm/Aku/blob/5f27507c0943dc621dd8ac333f8b9417a1f58fcd/aku-rs/WHITEPAPER.md) demonstrates that frictionless operational capabilities can be engineered as ICM-discoverable scripts and workflows with narrow host mediation. Apply [Environmental Cognitive Engineering §19](../Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md#19-december-30-2026--aku-as-a-working-reference-for-self-building-cognitive-capabilities) before adding dedicated provider machinery.

For each candidate capability, first reuse a qualified native harness operation or a small portable environmental implementation. Add Jack-owned mediation only for actual gaps in universal routing, authorization, result integrity or usability. Vision should expose a simple capture/review route with main-model or separate configured VLM support, clear evidence and honest skipped/unavailable states. Internet retrieval should use the authorized network tool/provider, with provenance and optional distinct offline retrieval. Atomic Chat is a narrow advisory inference capability, not shell access or a general-purpose external agent.

Keep provider-specific details and temporary artifact discovery out of repeated model work. Use the actual executor's path, credential, permission and recovery boundaries (including one owner for original-file preservation). No duplicate execution, compulsory Aku/Python installation, replacement of stock harness tools, or additional inference merely to discover a capability. Qualify the actual receiving routes and dependencies; adopt tested tools rather than assuming cross-platform portability. This refines the proposal, not the current Version 1 release contract.
