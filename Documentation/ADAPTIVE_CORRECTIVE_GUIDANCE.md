# Adaptive Corrective Guidance (ACG)

**Status:** experimental in [PR #188](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/188). This document describes the design and reviewed candidate, not a released Main feature or a measured superiority claim.

## Purpose

Staged Reasoning organizes cognition. Dynamic Reasoning manages computational opportunity. ACG improves operational feedback: when Jack has deterministic evidence about a failed action or unavailable capability, it can provide timely, concise guidance at the existing continuation boundary. The model still chooses how to solve the task. Jack does not judge subjective reasoning quality, replace agent judgment, add a model inference or expand authority.

## The control loop

1. **Proactive:** the Universal Jack Kernel Message identifies the actual host-selected mode, stage, authority and projected tool catalog. Tools-off stages receive no action guidance.
2. **Admission:** the model proposes an action; Jack validates known schemas, stage permissions and deterministic security before release.
3. **Outcome:** bind the reported result to its admitted call. Explicit structured outcomes take precedence; a narrow recognized error envelope can identify a reported failure. Ambiguous text remains unknown.
4. **Correction:** a bounded, stage-appropriate notice follows the failed action. Preserve the original evidence and valid siblings.
5. **Continuation:** the model chooses an authorized next step. Existing recovery ceilings, immutable denials and terminal boundaries remain authoritative.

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

## Role-aware recovery

Inspector may provide useful text when saving a file is prohibited. Architect must remain non-executing: carry consequential findings, constraints and unresolved prerequisites into its specification. Coder independently evaluates the plan and evidence, selects an authorized implementation method and verifies the result. Do not import transient Architect repair notices as Coder instructions.

The reviewed candidate attempts proportional Architect recovery and shared guarded inspection, but its deterministic regression and live harness qualification remain open. See [Release Status](RELEASE_STATUS.md).

## Evidence and acceptance

The development record includes an earlier Inspector session with 33 failed goal updates and a later session with two, followed by successful textual delivery. This is observational evidence, not a controlled comparison; request wording differed and model behavior is stochastic. It does not establish causal speedup or superiority over other frameworks.

Qualify actual wire payloads, correct classification, catalog accuracy, retained evidence, unaffected successful calls, role boundaries, repetition limits, security controls, cache/prefill behavior and useful task outcomes across the five target harnesses. Never classify a stochastic model choice alone as a deterministic Jack defect.

[Inspector](INSPECTOR.md) · [Cognition and Context](COGNITION_AND_CONTEXT.md) · [Experimental implementation notes at the reviewed SHA](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/3ca282519e26abb20ec7e2472339a3d8b1680592/Documentation/UNIVERSAL_KERNEL_MESSAGE.md)
