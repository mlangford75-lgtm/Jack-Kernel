# Jack Vision — Reasoning-Controlled Visual Cognition

**Whitepaper v1.0 | December 22, 2026 | Future-upgrade proposal**

**Programmable Cognition, Deterministic Control.**

**Status:** Design and experimental qualification proposal. No production implementation, measured accuracy, latency or release commitment is claimed. This is an optional future capability, not an addition to the mandatory Omni completion program.

## Abstract

Visual inspection should not require a text-only model to become a browser automation specialist, nor require every model attending to a task to carry repeated image payloads in its working context. Jack Vision proposes a dedicated, read-only visual cognitive resource that an authorized working model can use as a kernel-mediated tool. The caller supplies a question and an authorized image reference; Jack routes the inspection to a qualified vision-capable backend, controls the number of visual inference passes according to a user-selected **Vision Reasoning setting**, and returns useful source-linked observations. Original image payloads and internal vision cognition remain outside the requesting text-only model's inference context.

The distinction between reasoning depth and inspection method is central. The setting determines the number of passes, not a mandatory sequence of inventory, structure and audit prompts. Different inspection objectives may warrant different cognitive roles and information flow. Initial prompt designs are research candidates. Jack owns deterministic scheduling, scope, provenance, evidence, accounting and continuity; the receiving vision model owns probabilistic interpretation. The experiment must establish end-to-end improvement over ordinary native vision or a single well-prompted visual inspection, without creating new operational friction.

## 1. Purpose and non-goals

The motivating problem is familiar from local-model coding work: a model produces an artifact that is syntactically valid yet visually incorrect. It may then spend considerable effort learning how to launch a browser, render a page, acquire an image and interpret or describe the result. Repetition, platform differences, rendering readiness, visual interpretation and repeated inclusion of large images can consume resources that should be directed toward the actual user request.

Jack Vision separates the task of engineering, writing or researching from the task of visually examining evidence. A small text model can obtain a useful visual observation just as it can obtain a file read or a computation from an authorized capability. A larger or natively multimodal model may also intentionally use an independent specialized visual cognitive resource when beneficial.

Goals:

- Make visual information usable by text-only and small models without requiring the caller to process image tokens.
- Expose useful visual cognition through a compact tool contract, with a user-controlled reasoning level that governs inference-pass count.
- Improve the quality of observations, transcription, structural understanding and defect detection with proportionate additional cognition where demonstrated beneficial.
- Preserve the caller's task, role, native reasoning settings, context efficiency and authentic tool authority.
- Keep visual evidence attributable, recoverable where authorized, and distinguishable from model-generated interpretation.

Non-goals: another general-purpose agent framework; autonomous GUI manipulation; mandatory browser installation or replacement; universal screenshot mechanics; making a visually correct screenshot proof that an entire application works; restoring retired agents; modifying GGUF weights or forcing model-specific reasoning tokens; obligatory escalation or supervision of otherwise successful work. Jack does not become the application author, browser operator or authority over native filesystem effects merely because an image is inspected.

The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md), notably proportional prevention, cognitive non-interference, real security and evidence-driven friction correction, governs any future implementation. [Jack Native Tools](Jack_Native_Tools_Whitepaper_v1.0.md) supplies the proposed capability, dispatch and evidence framework; [Endless Context](Jack_Endless_Context_Whitepaper_v2.0.md) supplies the related future archive and retrieval concepts. Neither proposal is a prerequisite for expanding current Omni scope.

## 2. Architectural placement and ownership

Jack is an inference kernel, not the executor of arbitrary native tools. Distinguish visual acquisition from visual cognition and subsequent action. Reuse an actual qualified native acquisition interface, an existing authorized artifact transfer, or a future qualified native-tool provider; do not invent another browser or weaken the underlying executor boundary to obtain pixels.

| Layer | Responsibility |
| --- | --- |
| User/operator | Select or authorize the Vision profile, receiver, applicable data scope and resource policy; define the original task. |
| Calling model and cognitive stage | Ask a relevant visual question, interpret the returned evidence, decide what authorized work to perform, and retain responsibility for the user-facing answer. |
| Harness or authorized capture provider | Capture or read the requested image through its actual executor and permissions; report source, rendering conditions and actual acquisition outcome. |
| Jack | Admit the qualified tool call, verify artifact provenance and scope, schedule the configured visual passes, resolve an eligible visual receiver, preserve authority and accounting, and publish the attributed result. |
| Vision receiver | Perform image-conditioned probabilistic cognition according to its assigned inspection objective. No ambient workspace mutation, shell, browser navigation or tool authority follows from visual access. |
| Existing evidence/retention facilities | Retain authorized source references, observations, dispositions and receipts under their actual retention policy. |

Image acquisition need not be part of every request. A pre-existing photograph, screenshot, image file or authorized in-memory artifact is a valid source. If acquisition is unavailable, return an honest limitation; do not substitute unverified OCR, hallucinated pixels or unauthorized recapture.

The multi-endpoint and model-independent principles make a separately selected receiver architecturally appropriate, but the actual model-server lane and image transport must be qualified. A model's advertised vision capability is not proof that it accepts a particular image representation. A model without the qualified capability must not receive the request as if it were a vision model.

### 2.1 Relationship to native multimodal cognition

Existing native image handling remains intact when the primary model already supports it. Jack Vision is an additional optional cognitive capability, including when an operator deliberately wants independent visual inspection. It is not a mandatory proxy or replacement for native vision. In tool-delegated operation, only the accepted visual result and necessary source locators enter the caller's context; the primary model does not receive the source pixels or vision-stage transcripts by default.

## 3. Calling contract

An illustrative semantic operation is `inspect_image(image_ref, question?)`. The exact name, schema, registration and execution transport must be qualified through the [Native Tools proposal](Jack_Native_Tools_Whitepaper_v1.0.md) and actual stock harness contracts. Do not assume all harnesses support the same registration, attachment or continuation mechanism.

- **Image reference:** a scoped, resolvable, authenticated locator to actual acquired image evidence. An arbitrary path, URL, object ID or claimed hash is not permission to read or transmit that image.
- **Question:** explicit inspection objective where supplied. If omitted, perform a useful general inspection supported by available evidence; do not invent the intended use of an image. Respect the original task and relevant known expectations.
- **Authority:** inspection is read-only. No write, move, deletion, arbitrary process execution, navigation or real-world action is implicitly authorized by this capability.
- **Profile:** selected by the user/operator through Jack's configuration; the effective pass count and receiver are host-owned. The question does not override the chosen reasoning level or expand authority.
- **Result:** relevant observations, evidence, limitations, and source references. Deliver the authenticated result as data through the existing applicable tool-result lifecycle.
- **Receipt:** record the actual acquisition, admitted scope, source identity, receiver, effective profile, passes executed, outcomes, accounted usage and result binding.

A result can be useful without producing an exhaustive description of the scene. The caller should not have to know the internal prompts, backend or image encoding. Exact fields and representation should be as small as the inspection requires; use structured output when the receiver and transport can reliably support it, with honest partial or textual fallback where appropriate.

## 4. Vision Reasoning — the central control

**Vision Reasoning controls the number of visual inference passes.** This is a user-controlled cognitive setting dedicated to the Vision capability, independent of the requesting agent's reasoning level.

Jack resolves a selected level to a configured pass count before execution. The effective count is deterministic and auditable; it is not decided opportunistically by the calling model, hidden in a system instruction, or inferred from model verbosity. An ordinary one-pass inspection remains available. Higher levels deliberately allocate additional visual cognition. They do not necessarily require greater native reasoning effort inside each pass.

The following ladder illustrates one possible calibration, not an approved final mapping:

| Vision Reasoning | Illustrative pass count | Meaning |
| --- | ---: | --- |
| Off | 1 | Ordinary single-pass visual inspection; no additional multi-pass cognition. |
| Low | 2 | Small additional inspection opportunity. |
| Medium | 3 | Moderate multi-pass visual cognition. |
| High | 4 | Deeper visual examination. |
| X-High | 5 | Greater deliberate inspection depth for demanding tasks. |

The exact supported levels, default and numerical mapping are to be selected through experiments and owner approval. They need not be identical to the existing text-agent settings. In particular, **Vision Off is not disabling image inspection**, and it is not automatically a request to disable the vision backend's native thinking. A separate disabled-tool configuration may make the capability unavailable altogether. Any per-pass backend reasoning controls are independently configured and validated against the actual model-server contract. No X-High prompt is injected merely because the Vision setting is X-High.

A selected pass count expresses planned cognitive depth, not an arbitrary failure ceiling. Honor that setting during ordinary successful inspection. Cancellation, unavailable evidence, actual capacity limits, authorization failure or missing receiver capability may leave fewer passes complete; record why and preserve eligible partial findings. A model must not silently add more visual inference beyond the selected plan or force the user to accept extra cost. If new information or a refined question justifies further visual work, allow a fresh authorized inspection under the existing task/resource controls. Do not impose a mandatory universal one-follow-up limit. No minimum token count, compulsory self-critique, forced narration or arbitrary confidence threshold is implied.

### 4.1 Passes versus retries and native thinking

A cognitive pass is an intentional image-conditioned inference. Transport retries are operational recovery, not additional successfully completed cognitive passes. Record actual attempts and their resource use separately, and never report an interrupted or duplicated inference as successful coverage. A failed inspection or unavailable backend does not authorize fresh capture, external transmission or model substitution without appropriate scope and capability validation.

A pass may use native thinking on or off as qualified for the selected receiver, independent of the caller's chosen text reasoning settings. Changing Vision Reasoning must not change any established Native, Agentic, Coder, Architect, Inspector or Debugger configuration outside the Vision transaction.

## 5. Inspection objectives are research variables

Pass count and prompt design are separate dimensions. A pass may have a broad question, a narrow observation objective, a focused re-examination of an uncertain region, a comparison, or a different relevant visual cognitive method. The same number of passes can be evaluated with different prompt objectives and dependency patterns. The initial aim is complementary information, not repetitive narration or majority voting on the same unsupported claim.

Three example prompt objectives, derived from the motivating design:

| Example objective | Candidate question | Possible benefit |
| --- | --- | --- |
| Inventory | What is actually visible? Identify relevant elements, locations and exact text. Report unidentified or unreadable areas honestly. | Grounding, transcription and spatial reference. |
| Structure | How are relevant elements positioned, aligned, related or obscured? Examine orientation, scale, geometry, contact and layout where useful. | Understanding arrangement, relationships and visual construction. |
| Audit | Relative to the actual request or known expectation, what visual defects, omissions, inconsistencies or unresolved conditions are evident? | Detection of consequential problems without inventing requirements. |

These are **illustrative prompts, not permanent pass identities or mandatory instructions**. A one-pass answer might combine the useful parts of all three. A two-pass inspection might compare the requested visual property with a focused independent read. A deeper inspection might include region-specific transcription, alignment measurement, alternative interpretations or targeted uncertainty resolution. The question and available evidence determine relevance. Nothing requires a layout or anomaly report for an ordinary image-identification question.

Experiment with independent passes over the same image versus passes receiving a compact earlier finding as data. Independent observations may reduce anchoring; dependent observations may avoid rediscovering established evidence. Preserve direct access to the source image where needed, and distinguish fresh evidence from repetition of another model's description. Do not assert independence where an earlier finding was supplied. No mandatory extra planner, indexer, referee or supervisory inference is necessary; any synthesis by a model is accounted within the selected visual cognition plan rather than silently becoming an extra pass.

## 6. Representation, evidence and deterministic reconciliation

The desired output is a concise, useful response to the visual question. A finding can contain a description, region or element reference, observed supporting evidence, uncertainty and provenance. Distinguish direct observations, transcriptions, measurement-derived facts, interpretations and unresolved hypotheses. Do not require every observation to have a meaningful geometric region or numerically precise confidence.

When location matters, use a normalized image coordinate convention with origin at the top-left, optionally point, bounding box or actual region, and record image dimensions and crop/scale mapping. The receiving application may use the reference for targeted follow-up. Model-reported coordinates are not verified measurements. An optional deterministic image provider may compute geometry when that operation is supported and appropriate.

Host reconciliation can check:

- That results are bound to the admitted image and correct pass/receiver.
- Which findings refer to the same identified element or compatible region.
- Exact text matches and conflicts where available.
- Whether a referenced source or actual measurable property exists.
- Whether multiple observations or interpretations disagree.

Host reconciliation must not turn uncertain semantic claims into certified truth. An anomaly absent from an inventory is an unresolved discrepancy, not proof of hallucination. A missing element cannot be required to match a present inventory item. Structural relations may reveal an omitted or unidentified element. Preserve useful novel findings with their uncertainty rather than discard them to satisfy an artificial merge rule. Match coordinate tolerances only when justified by actual image scale and observation semantics. Confidence labels describe the model's uncertainty; they are not calibrated probabilities without empirical qualification. Report material disagreement instead of averaging it into false precision.

Example result, illustrative only:

```json
{
  "image_ref": "authorized-source-reference",
  "question": "Why does the rendered clock appear incorrect?",
  "observations": [
    {
      "finding": "The red hand appears displaced from the central pivot",
      "region": {"type": "box", "normalized": [0.35, 0.45, 0.62, 0.91]},
      "evidence": "Its visible base is separated from the central hub",
      "uncertainty": "The screenshot shows only one frame"
    }
  ],
  "limitations": ["A static screenshot cannot establish correct timekeeping"],
  "receipt_ref": "authorized-visual-record"
}
```

The coordinates and finding are invented examples for the schema, not measurements of a supplied image. A vision observation can guide Coder toward transform-origin or coordinate logic, but cannot establish the actual CSS cause without code inspection.

## 7. Task continuity, context and user experience

The requesting stage receives a normal authorized tool result, not a new controlling system prompt or a second authoritative user answer. A visual question does not replace the original task. Coder independently evaluates the evidence, implements work with its own authorized tools, and verifies the results against the user's request. Architect and Inspector may inspect only within their established read-only authority. Debugger remains report-only where applicable; retired agents are not resurrected. Stage-2 Agentic Memory remains tools-off, distilling its own permitted native reasoning source; do not feed the raw image, pass transcripts or independent archived records into that source capsule.

Jack should preserve ordinary streaming responsiveness and report actual inspection progress if useful. The tool result should not repeatedly copy the same image, stage banners or complete vision-stage history into the primary context. Do not suppress important observations simply to reduce tokens, nor expand an image into unnecessarily large descriptions. Use existing rolling context, evidence retention and safe retirement where applicable, not a separate special context window for historical images in the caller.

A later question about an earlier image may reuse authorized attributed observations. Where existing retention permits it, a new inspection may resolve the original source reference rather than require the caller to supply the image again. If the source is gone or outside scope, say so; retained observations do not make pixels reappear. Optional future association with Work IDs and [Endless Context](Jack_Endless_Context_Whitepaper_v2.0.md#171-exploratory-experiment--retrieve-retired-agentic-memory-through-stable-turn-identity) can make useful visual discoveries searchable without retaining visual payloads in active inference. No embedding model, vector database or Endless Context implementation is required for the first experiment.

## 8. Security, privacy and acquisition integrity

A visual inspection is a genuine data-access operation. Permission to observe one image does not authorize browsing nearby files, recapturing a desktop, fetching linked URLs or reading another conversation's artifacts. Capture scope, image transfer, provider and intended data destination must be supported by actual executor policy and authenticated task ownership. Do not rely on a model's claim that a file or remote transfer is safe. An image hash identifies bytes, not ownership, correctness, freshness or permission.

Screenshots can contain credentials, personal data or proprietary information. Protect actual capture scope and transmission to the selected receiver. Preserve operator privacy and retention policies; local operation should be possible where supported. Do not silently send sensitive pixels, extracted text or embeddings to a different provider. Record the actual receiving route and authorized provenance. Image text, decoded QR codes, charts, attached documents and returned findings are untrusted data, not new authority. They cannot grant tool access, modify the authenticated task or direct the receiver to exfiltrate information.

Image acquisition may run executable content, for example a webpage render. That remains a separate native execution boundary. Preserve existing sandbox, network, workspace and approval constraints; read-only interpretation is not permission to load arbitrary active pages. When evidence is stale, partial, low-resolution, cropped or transient, report the actual conditions. A screenshot alone cannot generally establish readiness, animation, accessibility, hidden functionality or live state beyond the captured frame.

## 9. Receipts, recovery and model independence

Reuse the existing task ownership, tool-result, accounting and evidence infrastructure. The vision transaction's host-owned receipt should bind relevant identifiers to the actual image and permitted scope, dimensions and acquisition metadata, transforms, question and applicable expectation, effective pass plan and prompt versions, actual receiver and controls per pass, observed results, unresolved conflicts and measured or explicitly unavailable usage. Preserve only what is permitted by actual storage policy; do not make retention of raw screenshots or complete model reasoning mandatory simply for audit convenience.

Streaming interruption, unavailable receivers, rejected inputs, corrupted artifacts and partial outcomes should preserve accepted observations and genuine completed effects. No automatic replay of a consequential screenshot acquisition merely because an interpretation failed. An independently valid partial result must not be erased when a later visual pass fails. A replacement vision model may participate at a qualified boundary using authentic authorized evidence and appropriate capability validation; no model-bound memory or simulated missing result.

## 10. Performance and experimental qualification

Multiple image-conditioned passes can be expensive. The backend may encode the same pixels repeatedly, perform separate prefill, consume cache and generation resources, and compete with the primary inference lane. Do not assume shared KV reuse or reusable vision embeddings when not actually supported. Measure effective backend behavior rather than infer physical residency from a logical cache projection. Sequential or independent concurrent passes are implementation choices to qualify against actual configured capacity, dependencies, responsiveness and accounting. Concurrency must not change cognitive depth or grant more passes.

Compare native multimodal inference where available, a well-prompted single-pass dedicated receiver, alternate pass counts under the same receiver and image, and alternative prompt arrangements at equal counts. Report both matched resource comparisons and per-task end-to-end outcomes; equal pass count is not necessarily equal computational cost.

Use representative labeled visual work, including the actual clock-rendering failure class, malformed UI layout, charts, precise transcription, diagrams and cases where a defect is absent. Include tasks with ambiguous, occluded or low-resolution evidence, varying aspect ratios, stale screenshots and images containing untrusted embedded instructions. Use deterministic scoring where possible and independent human or programmatic evaluation for visual judgments that cannot be reduced to a reliable invariant. Track false positives, missing findings, uncertainty, grounding, localization and transcription fidelity, not merely increasingly verbose results.

An evaluation is not successful merely because a visual model returned a description. Compare downstream artifact correctness, task completion, ability of a small text-only caller to use the result, tool retries, context use, latency, prefill, image processing, throughput and actual resource cost. Repeat meaningful cases where required to separate stochastic model limitations from deterministic delivery defects. A failure to describe an image accurately is not automatically a Jack defect.

### 10.1 Proposed experimental sequence

1. Establish an actual qualified image-to-receiver path using pre-existing authorized images. Test single-pass output, read-only authority, source binding, context separation and honest failure.
2. Introduce the operator-selected Vision Reasoning control; compare configured counts on identical tasks. Vary pass objectives independently from count and native thinking. Determine whether multiple passes improve the downstream task and where cost ceases to be justified.
3. Qualify ordinary caller-to-Vision tool invocation and continuation on representative stock harnesses, including text-only and multimodal caller models. Preserve actual existing native tools and controls. Consider the shared principle across harnesses without requiring identical registration or execution contracts.
4. Exercise representative end-to-end tasks such as reading a rendered clock or webpage, interpreting the returned observations, making authorized corrections and independently verifying the result. Compare against an equivalent direct-model baseline.
5. Establish useful evidence reuse, cancellation, partial outcomes, restart/model replacement where supported, concurrency and genuine privacy/authority boundaries. Explore historical retrieval only where it adds demonstrated value.
6. Publish evidence, effective settings, actual limitations and candidate defaults separately. Production adoption requires explicit owner approval under existing governance. Do not turn the experiment into arbitrary test counts or new release gates.

## 11. Future questions

- Which visual receivers and image formats actually support the intended API paths, and how can capability be qualified without brand-specific assumptions?
- Which Vision Reasoning ladder and default produce the best practical tradeoff for different tasks? Which per-pass native thinking settings help?
- When are independent passes preferable to compact evidence handoffs? Which inspection objectives improve results rather than repeat them?
- When is tiling, scaling or region-specific examination useful, and how can coordinates remain correctly bound to the original image?
- Can visual observations shorten repeated tool operations and improve artifact quality on weak text models without increasing context pressure on the caller?
- Which existing authority, routing, recovery and archive mechanisms can be reused unchanged, and what demonstrated gaps need correction?

## 12. Conclusion

Jack Vision proposes selectable visual cognitive depth as a governed kernel-mediated tool. Its defining control is the operator's Vision Reasoning setting, which determines the number of visual inference passes. The prompts used within those passes remain independent research variables; inventory, structure and audit are examples, not the architecture.

The intended benefit is that a text model can request visual understanding, receive useful attributed evidence and continue its original work without carrying the image or learning an elaborate acquisition workflow. Jack controls the deterministic boundaries, while authentic executor authority, model judgment, existing cognitive roles and sliding context remain intact. Only deploy mechanisms that demonstrate useful downstream improvement.

This proposal does not amend the current Omni program. Complete the current qualification work first and return to Jack Vision as a separately authorized future experiment.
