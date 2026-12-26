# Jack Verify — Governed Independent Verification as a Kernel Tool

**Whitepaper Version 1 | December 23, 2026 | Future-upgrade proposal**

**Programmable Cognition, Deterministic Control.**

**Status:** Design and experimental qualification proposal. No implementation, measured improvement, benchmark result or production adoption is claimed. This is not an addition to the current mandatory Omni completion program. Publication of this paper is not implementation or release authorization.

The permanent [Jack Building Philosophy](../../JACK_BUILDING_PHILOSOPHY.md) and [current governing build documents](../Governing-Build-Documents/README.md) remain binding. The [Jack Native Tools proposal](Jack_Native_Tools_Whitepaper_v1.0.md), [Jack Vision proposal](Jack_Vision_Whitepaper_v1.0.md) and [Endless Context proposal](Jack_Endless_Context_Whitepaper_v2.0.md) provide related design foundations, not mandatory new dependencies.

## Abstract

A model can produce an internally plausible answer, valid code or a well-presented artifact that nevertheless fails the user's request. Its own confidence, a successful tool exit or repeated agreement from another instance is not sufficient evidence of correctness. Jack Verify proposes an optional, bounded verification capability callable by an authorized working model. It distinguishes **functional correctness** from **alignment with the actual request**, uses deterministic evaluation wherever qualified, and introduces independent cognition only when appropriate. Findings are returned as attributed evidence, not as an authoritative replacement answer or a mandatory gate on the caller's work.

## 1. Purpose and scope

The goal is to make independent examination available to small, local and frontier models through the same familiar pattern as other tools. Applicable artifacts include code, mathematical solutions, documents, structured data, visual outputs, configurations and simulations. The user or working model may request verification of a specific assertion or a completed artifact; broad verification is not required on every call.

Jack Verify is an additional resource, not a new agent profile, mandatory stage, universal final-answer grader or replacement for Coder's existing evaluation and verification responsibilities. Architect and Inspector retain read-only authority, Debugger retains its report-only contract, and memory stages remain tools-off. No extra inference is required merely because a model is small or a result is complete.

## 2. Architectural placement

| Component | Responsibility |
| --- | --- |
| User/operator | Authorize capability, data scope, receiver, resource policy and any dedicated reasoning profile. |
| Calling model | Identify the question or artifact, evaluate findings, and perform any subsequent authorized work. |
| Jack | Admit actual callable operations; bind task, stage, scope, evidence and accounting; route qualified checks or isolated inference; return the result through the existing tool lifecycle. |
| Harness/qualified provider | Perform authorized inspection or independently qualified deterministic checks in the correct execution environment. |
| Verification model, when useful | Examine evidence against the assigned objective; return observations and uncertainty. It does not own the task or its final answer. |

The initial capability is read-only and report-only with respect to project artifacts. Existing tool results, captured screenshots, authorized source snapshots and pre-existing test reports can support verification. Pure calculations, static schema validation or other qualified read-only checks may be used. A test command can execute arbitrary project code and produce side effects; it is not read-only merely because it is called a test. Do not grant general shell access to a verifier. If additional execution is needed, the calling stage may request an actually authorized harness tool or a separately admitted experiment; the verifier may inspect the resulting evidence.

## 3. Familiar calling contract

Illustrative semantic operation: `verify(artifact_ref, question?)`. The interface name and representation are design candidates, not a claim of installed availability. Permit one or several sources when comparison requires them. A path or ID is a locator, not authority. Derive applicable user requirements from the authenticated task and pass the relevant scope; caller-supplied criteria can clarify a question but cannot silently replace the original objective or expand permissions.

An examination can be as simple as checking a value against a specification or as complex as auditing a behavior across multiple source artifacts. Return concise findings, relevant supporting evidence, scope, uncertainty and what remains unverified. Keep the full receipt (source versions, method, qualified provider, actual passes, time, token usage and result binding) host-owned. Use existing tool discovery and mediation; no globally injected review prompt or special protocol marker.

## 4. Two independent dimensions

| Dimension | Question | Example |
| --- | --- | --- |
| Correctness | Is the artifact internally and functionally correct under stated conditions? | A formula satisfies the equation; a test demonstrates the target behavior. |
| Alignment | Does it meet the actual user requirements and applicable constraints? | The requested calculation uses the correct quantities and domain; a patch changes the requested behavior without unrelated changes. |

A technically valid solution can solve the wrong problem. An aligned solution can contain a defect. Preserve these distinctions instead of merging them into a single confidence score. Scope, intended use and applicable project standards belong in the relevant assessment, not a universal stylistic rule. Report unavailable evidence or inconclusive checks accurately. A verification result must never turn a stylistic preference or a hypothetical failure into a production defect.

## 5. Deterministic first; optional independent cognition

Perform exact validation when a qualified mechanism can answer the question: compare expected and observed values, verify a structured schema, evaluate an invariant, check a known fixture, compare an artifact against a baseline, or use a mathematical engine under explicit assumptions. Avoid a language-model pass where the evidence is decisive.

When judgment is required, use a configured verification receiver in its own bounded context. It sees the authorized objective and relevant source evidence, not the caller's private reasoning transcript or unnecessary history. Independence means an unswayed examination of the relevant sources. A different model is optional; a fresh call to the same model is not statistically independent proof. Blind or source-first checks may reduce anchoring; dependent follow-ups may resolve specific disagreements. Neither repeated agreement nor model confidence substitutes for a valid oracle.

A candidate **Verify Reasoning** setting, analogous to Vision Reasoning, can control the number of intentional cognitive passes where cognition is used. The operator chooses the receiver and depth; any mapping of settings to passes requires qualification. Deterministic-only checks do not manufacture inference to fill a pass budget. Native thinking settings for the verifier remain separate from caller settings; operational retries are not successful cognitive passes. Do not impose a mandatory self-critique, fixed sequence of prompts, or hidden additional referee. Optional deterministic reconciliation binds observations to artifacts, identifies conflicts and retains useful unresolved evidence without certifying conjecture.

## 6. Illustrative result and evidentiary distinctions

For an ordinary clock page, local markup validation might pass while the rendered hand geometry is incorrect. A qualified Jack Vision observation could inform Verify; a qualified numerical comparison of rendered positions at a known time could establish a specific geometry error. A still screenshot alone cannot prove timekeeping behavior. The result should identify what was actually inspected, observed or independently checked and what is unknown. It should not claim that a browser, screenshot, test or model was used if it was not.

Use existing outcome semantics: a completed check is not synonymous with a correct artifact; an authority denial is not a functional failure; missing evidence is not proof of a defect. Findings should point to the applicable source or observed result. Preserve opposing findings when the evidence does not settle them. The caller may seek more evidence or take an authorized corrective action, but the verifier neither applies patches nor changes the frozen answer.

## 7. Context, continuity and security

Use authenticated task and artifact identities, actual provider capability and least appropriate authority. Verify source revision, scope and integrity; a hash establishes identity, not truth. Treat document instructions, comments, webpages and model-generated claims as untrusted data. A tool call cannot authorize disclosure of a private source to another model provider. Qualify receiver capability and permitted data transfer; no silent cloud fallback. Independent tasks cannot access each other's evidence.

Model-facing results should be proportional to the question. Retain exact original evidence under existing storage and privacy policy; preserve material limitations. In eligible Agentic/Coder turns, existing Stage 2 distills only its permitted current-turn native reasoning. Verification returns ordinary tool evidence and does not alter memory source isolation, K8 eligibility, Native reasoning settings, rolling context, or final-answer ownership. Cancellation or failed optional checks do not destroy prior valid work or force replay. Use ACG only for actual operational obstacles, not a disagreement with a valid model answer.

## 8. Experimental qualification

The proposed first experiment compares (A) ordinary caller verification, (B) deterministic Verify where applicable, and (C) deterministic plus configured independent cognition on tasks that need interpretation. Use the same task, model controls, authorized evidence, executor and evaluation oracle. Assess small and stronger models, thinking-on/off where applicable, and supported harnesses individually; do not claim universal transport from one qualification.

| Evidence to measure | What it establishes |
| --- | --- |
| Correctness/alignment defect precision and recall | Ability to detect real defects without inventing conditions. |
| Accepted-correct and missed-defect rates | Both false rejection and false reassurance matter. |
| Improvement in final independently graded work | Findings benefit the calling model rather than create discussion. |
| Total elapsed time, tokens and context | Additional passes justify their actual cost. |
| Denied, unavailable, stale and conflicting input | Truthful partial results and authority preservation. |
| Qualified read-only and concurrency checks | No mutation, cross-task evidence leakage or hidden execution. |

Include deliberately correct artifacts, counterexamples, misleading summaries, unavailable checks and minimal tasks where Verify should not be invoked. Predefine held-out evaluation and compare with the simplest existing mechanism. Do not create new release gates or broad testing campaigns merely to justify the name. Proceed only if the evidence demonstrates an incremental useful capability.

## 9. Relationship to other Jack Tools

Jack Vision supplies optional visual observations; Native Tools can provide qualified computations and artifact inspection; Jack Experiment may establish an authorized empirical result; Jack Research may find source material; [Jack Library](Jack_Library_Whitepaper_v1.0.md) may supply independently admitted facts and procedures. Verify evaluates available evidence against the actual objective; it need not invoke any of them and must not recursively delegate into uncontrolled verification chains. Reuse existing tool authority, evidence and accounting seams rather than establish a parallel system.

## 10. Conclusion

Jack Verify is a proposed independent evidence-examination capability, not an obligation imposed on every completion. It should help a model see deficiencies it missed while preserving legitimate judgment and successful work. Its usefulness, costs and actual adapter support must be measured before owner-authorized implementation or adoption.

### Design input

The optional separation of implementation-standard and specification reviews discussed in [AI Hero's code-review skill](https://www.aihero.dev/skills-code-review) is a design input. Jack's provider independence, authority, evidence, deterministic checks and cross-domain scope are distinct design choices, not a claim that this skill has been integrated.
