# Jack Kernel Documentation

The central technical reference. Start with the [project overview](../README.md) or [quick start](../GETTING_STARTED.md). Main, published packages and experimental development have distinct qualification states.

## Future architecture and research whitepapers

[**Future Architecture and Research Whitepapers**](Proposals/README.md) is the dedicated entry point for Jack's long-term research: distributed cognition, persistent AI memory and virtual context, specialized cognitive resources, deterministic computation and recovery. It includes [The Disposable Library — Jack Library](Proposals/Jack_Library_Whitepaper_v1.0.md), a proposed offline search and verified reusable knowledge service, and [Jack Evolution](Proposals/Jack_Evolution_Whitepaper_v1.0.md), a proposed frontier-assisted local-model improvement loop. It also links to the related deferred Organizer and Environmental Cognitive Engineering designs. These do not expand current Version 1 scope.

## Engineering governance

[Jack Building Philosophy](../JACK_BUILDING_PHILOSOPHY.md) is the permanent engineering charter. [Governing Build Documents](Governing-Build-Documents/README.md) contains the active governing plans; completed programs are archived without retiring the charter.

## Adaptive Corrective Guidance

[Adaptive Corrective Guidance (ACG)](ADAPTIVE_CORRECTIVE_GUIDANCE.md) is a central Jack capability: concise evidence-driven feedback after actual operational obstacles, preserving the model's judgment, legitimate work and stage authority without an additional supervisory inference. Read the control loop, concrete examples and evidence-based recovery metrics, and see the [Universal Jack Kernel Message](UNIVERSAL_KERNEL_MESSAGE.md) for the underlying host-owned messages. The implementation is on the Main development line; full live qualification and causal benchmarking remain outstanding.

## Architecture and cognition

| Subject | Reference |
| --- | --- |
| Runtime and authority boundaries | [Current runtime architecture](CURRENT_RUNTIME_ARCHITECTURE.md) |
| Cognitive stages, memory and evidence | [Cognition and Context Management](COGNITION_AND_CONTEXT.md) · [Agent profiles](../Agents/README.md) |
| Inspector (experimental) | [Read-only cognitive operation](INSPECTOR.md) |
| Organizer (planned; not implemented) | [Organizer Whitepaper v1.0 — non-destructive filesystem organization](Jack_Kernel_Organizer_Whitepaper_v1.0.md) |
| Dynamic Reasoning (experimental) | [Independent reasoning and output budgets; One-Shot Max](DYNAMIC_REASONING.md) |
| Adaptive Corrective Guidance (Main development) | [Evidence-driven recovery, examples and qualification](ADAPTIVE_CORRECTIVE_GUIDANCE.md) |
| Context efficiency (development) | [Authenticated completed-turn evidence retirement](EVIDENCE_RETIREMENT.md) |
| Recovery | [Loop Detector](LOOP_DETECTOR.md) · [Recovery boundaries](../docs/security/RECOVERY_BOUNDARIES.md) |
| Optional worker supervision | [Orchestration](Orchestration/README.md) |

## Integration and operation

| Subject | Reference |
| --- | --- |
| Harness, backend and OS support | [Compatibility](COMPATIBILITY.md) |
| Setup, runtime lanes and advanced configuration | [Operation Guide](OPERATION_GUIDE.md) |
| Harness connections | [Harness Launcher](../Harness_Launcher/README.md) · [Pi](../Pi/README.md) · [Codex](../Codex/README.md) |
| Common failures | [Troubleshooting](TROUBLESHOOTING.md) |

## Security

| Subject | Reference |
| --- | --- |
| Enforcement and limits | [Current Security Status](../CURRENT_SECURITY_STATUS.md) |
| Operator policy | [Security Center](../docs/security/SECURITY_CENTER_GUIDE.md) · [Security protections](../docs/security/SECURITY_PROTECTIONS.md) · [StreamingIRQ sensitivity](../docs/security/STREAMING_IRQ_SENSITIVITY.md) |
| Architecture and evidence | [Security architecture](Security/README.md) · [Detailed security evidence](../docs/security/README.md) |
| Vulnerability reporting | [Security reporting](../SECURITY.md) |

## Qualification and historical records

[Release Status](RELEASE_STATUS.md) distinguishes the current v0.5.0-dev.1 Main development version, the last published package and final Omni qualification. See [Test-suite rationalization](TEST_SUITE_RATIONALIZATION.md), [Independent audit register](Independent_Audit_Remediation_Register.md) and [Audit 4 evidence](Audit4_Step0_Evidence.md). These are scoped engineering records, not general model-quality guarantees.

The [Debugger demonstrations](Historical-Build-Record/Demonstrations/Debugging/) retain original reports and logs. [Historical Build Record](Historical-Build-Record/README.md) preserves dated design papers. Obsolete Agentic reports remain in Git history at [the pre-cleanup revision](https://github.com/mlangford75-lgtm/Jack-Kernel/tree/321b0d0177ac633d7b08d52560282a30a7428509/Documentation/Agentic). Historical designs are not current operating instructions. Runtime-dependent and existing security evidence paths are preserved.
