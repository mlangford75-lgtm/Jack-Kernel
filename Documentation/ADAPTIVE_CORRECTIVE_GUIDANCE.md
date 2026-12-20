# Adaptive Corrective Guidance (ACG)

**Status:** implemented on the v0.5.0-dev.1 Main development line, with scoped deterministic qualification and ongoing live harness validation. [PR #188](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/188) is the integration history, not an outstanding unmerged feature. The last published package and final Omni qualification remain distinct. No measured superiority or universal live-compatibility claim is made.

## Purpose

Staged Reasoning organizes cognition. Dynamic Reasoning manages computational opportunity. ACG improves operational feedback: when Jack has deterministic evidence about a failed action or unavailable capability, it can provide timely, concise guidance at the existing continuation boundary. The model still chooses how to solve the task. Jack does not judge subjective reasoning quality, replace agent judgment, add a model inference or expand authority.

## Why this matters

**A tool failure is a normal part of intelligent work. The engineering failure to prevent is a recoverable obstacle becoming an unnecessary task failure.** ACG is a defining part of Jack's inference-kernel approach: host-owned evidence informs the model at the moment that it can act on it.

| Static instructions alone | Jack's adaptive operational feedback |
| --- | --- |
| Anticipate potential failures before they happen. | Respond to the actual represented failure or repeatedly unchanged evidence. |
| May not reflect the current tool catalog or stage. | Derive applicable alternatives from the actual authorized catalog and stage. |
| Leave interpretation of ambiguous outcomes to the model. | Distinguish reported success, failure and unknown effects using authenticated call ownership and supported outcome contracts. |
| Often rely on the model to identify an alternative. | Offer concise, relevant guidance without choosing the solution or adding a supervisory inference. |

The combination of deterministic control and probabilistic judgment is the design advantage. ACG can help a model with thinking disabled as well as one with native reasoning enabled. Its contract is shared across applicable agents and transports; backend and harness differences still require actual supported adapters and qualification. It does not increase the model's intrinsic intelligence, guarantee compliance, or imply that every error requires a message.

## Prevention and native recovery

The permanent [Building Philosophy §6.1](../JACK_BUILDING_PHILOSOPHY.md#61-proportional-prevention-and-cognitive-non-interference) and [Omni §20.5 refinement](Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md#205-owner-authorized-upgrade--stage-aware-cognitive-reinforcement-at-generation-boundaries) emphasize proportional prevention before consequential work, with existing host-owned, role-appropriate guidance. The shared objective is universal across models, agents, reasoning modes, harnesses, tasks and operating systems; it does not require identical prompts, model-specific reasoning markers, extra inference or a new subsystem.

ACG remains corrective and evidence-driven. A successful native recovery or ordinary productive continuation does not, by itself, warrant another intervention. No generic post-tool reminder is compulsory. Do not interrupt productive cognition, suppress useful evidence, discourage authorized verification or weaken real security to reduce repair counts. Preventative guidance is advisory and does not add authority or change ACG triggers, recovery ceilings, authenticated effects, independent valid siblings or stage contracts. Where existing guidance already meets the objective or benefit is unproven, preserve it. Qualify prevention by first-attempt correctness and avoidable repair alongside useful completion, genuine recovery and end-to-end efficiency. This amendment is a governing direction, not evidence that the new guidance has been implemented or universally qualified.

## The control loop

1. **Proactive:** the Universal Jack Kernel Message identifies the actual host-selected mode, stage, authority and projected tool catalog. Tools-off stages receive no action guidance.
2. **Admission:** the model proposes an action; Jack validates known schemas, stage permissions and deterministic security before release.
3. **Outcome:** bind the reported result to its admitted call. Explicit structured outcomes take precedence; a narrow recognized error envelope can identify a reported failure. Ambiguous text remains unknown.
4. **Correction:** a bounded, stage-appropriate notice follows the failed action. Preserve the original evidence and valid siblings.
5. **Continuation:** the model chooses an authorized next step. Existing recovery ceilings, immutable denials and terminal boundaries remain authoritative.

The intervention is carried as a host-owned operational continuation message, identified as internal tool recovery rather than a new user request. Existing task identity, role, budget and accepted evidence remain authoritative. Repeated unchanged evidence may also warrant advice even when the reported result is SUCCESS or UNKNOWN; this does not make it a failure or prohibit necessary polling. Ordinary successful siblings retain their independent outcome and useful work.

## Intervention domains

| Domain | Examples and boundary |
| --- | --- |
| Schema / encoding | Correct malformed representations without rewriting executable intent. |
| Filesystem preconditions | Distinguish missing path, wrong object type, inaccessible object and unknown failure; consult actual authorized inspection tools. |
| Native edit | After two authenticated exact-match failures on the same Pi target, re-read and choose an authorized alternative; no permanent edit ban. |
| Role authority | Inspector investigates; Architect specifies; Coder implements and verifies. |
| Security / Workspace Lock | Withhold prohibited action; preserve unrelated authorized work; never offer a route around a protected target. |
| Harness preconditions | Recognize narrowly established failures, such as a goal update without an existing goal. |
| Executor / interpreter | Diagnose a reported missing command, interpreter or dependency without assuming the actual environment or install authority. |
| Repeated actions / empty generation | Use established bounded recovery and terminal semantics; legitimate pagination is not a loop. |
| Capacity / handoff | Distinguish actual context admission failure, generation exhaustion, cancellation and natural completion. |

These domains have different implementation and qualification states. A known error report is not independent proof of filesystem state or external effects. Unsupported operations and unknown results are not automatic security incidents.

## Examples of adaptive recovery

The following examples describe the behavior, not verbatim transcripts or guaranteed model outcomes.

| Observed condition | Appropriate guidance | Useful next behavior |
| --- | --- | --- |
| Read reports ENOENT | Check the authorized path and use available discovery capabilities if appropriate. | Locate the intended file or truthfully report that it is absent. |
| Read reports a directory/file mismatch | Use authorized directory listing or search, when exposed. | Switch to `ls` or `find` in Pi, rather than repeating the invalid read. |
| Edit reports failure | A failed effect may be uncertain; inspect the current state before another mutation. Exact-match guidance can recommend a fresh read and an authorized alternative. | Correct the match, verify the file and preserve valid existing edits. |
| Python import or executable reports a failure | Reassess the interpreter, command or dependency using the actual available environment; do not assume installation authority. | Correct the invocation, use an authorized alternative or report a genuine blocker. |
| An authorized operation repeatedly returns unchanged evidence | Reassess whether repetition advances the task; necessary polling remains legitimate. | Change approach when useful, or continue justified observation. |
| One operation in a parallel batch fails while another succeeds | Preserve accepted sibling evidence; address the failed operation proportionately. | Continue useful work rather than restart the whole batch. |

A successful independent correction needs no intervention simply to increase a guidance statistic. A reported failure with possible physical effects needs verification, not blind replay. A genuine external blocker can be handled successfully by preserving completed work and accurately reporting the unresolved limitation.

## Role-aware recovery

Inspector may provide useful text when saving a file is prohibited. Architect must remain non-executing: carry consequential findings, constraints and unresolved prerequisites into its specification. Coder independently evaluates the plan and evidence, selects an authorized implementation method and verifies the result. Do not import transient Architect repair notices as Coder instructions.

The shared recovery path and role-aware guidance are present on Main. The Pi adapter now activates genuine registered inspection tools for ordinary default tool selections in authenticated tool-enabled flows, not only Architect and Inspector; explicit selections and stage-specific authority remain binding. See [Pi integration](../Pi/README.md) and [Release Status](RELEASE_STATUS.md). Full installed-harness qualification remains open.

## Evidence and acceptance

### Repository-verifiable evidence

At [1aae750f](https://github.com/mlangford75-lgtm/Jack-Kernel/commit/1aae750fcbf744831a395642335f6f4802671dcd), all six existing automated workflows passed, including [Omni deterministic qualification](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49711589900), [combined security qualification](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49711589931) and [independent Pi qualification](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49711590015). Relevant executable regression coverage includes [universal tool outcomes](../tests/test_universal_tool_outcomes.py), [tool recovery](../tests/test_universal_tool_recovery.py) and [Pi provider binding](../tests/pi_provider_runtime_binding_harness.mjs). These are scoped automated contracts, not a model-level performance benchmark or comprehensive live qualification.

### Live research lead — December 15, 2026

The operator reported matched Pi Native Off and Native X-High experiments using a quantized Qwen3.5-9B model with six-way concurrency. After the native inspection catalog correction, the operator reported all seven Pi tools in actual backend requests, successful task recovery and independent filesystem checks for applicable mutation tasks. In the captured intervention review, directory-read guidance reportedly named the newly available inspection tools; models reportedly changed tool or arguments after guided failures, while other failures were handled independently.

The existing private evidence is identified in [Omni v1.6 §12](Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.6.md#12-native-inspection-catalog-availability--december-15-2026). The underlying captures, task runner and fixtures are not included in the repository or independently inspected for this documentation update. No numerical campaign, speedup, recovery-rate or superiority claim is published. Observed behavior after guidance alone cannot establish that guidance caused recovery.

### Measure recovery, not raw errors

| Measure | Question |
| --- | --- |
| Recovery outcome | Did the model resolve a recoverable obstacle or preserve work and accurately report a blocker? |
| Guidance coverage and accuracy | Was warranted feedback delivered, grounded in the actual error, role and catalog? |
| Behavioral adaptation | Did the next action or arguments change appropriately, and did the task actually progress? |
| Recovery cost | How many extra calls, generated tokens, prefill tokens and seconds were used? |
| Interference | Did guidance obstruct legitimate independent recovery, inspection, polling or verification? |
| Causal contribution | Do matched guidance-on/off trials with equivalent security and tool catalogs show a reproducible improvement? |

Separate deliberate negative tests from spontaneous failures. Do not equate changed arguments with verified task success, task completion with correct effects, or successful independent recovery with missed guidance. Qualify actual wire payloads, correct classification, catalog accuracy, retained evidence, unaffected successful calls, role boundaries, repetition limits, security controls, cache/prefill behavior and useful task outcomes across the five target harnesses. Never classify a stochastic model choice alone as a deterministic Jack defect. No ACG policy change is justified solely to reduce raw tool error counts.

[Inspector](INSPECTOR.md) · [Cognition and Context](COGNITION_AND_CONTEXT.md) · [Experimental implementation notes at the reviewed SHA](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/3ca282519e26abb20ec7e2472339a3d8b1680592/Documentation/UNIVERSAL_KERNEL_MESSAGE.md)
