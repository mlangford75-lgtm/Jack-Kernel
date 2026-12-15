# Jack Kernel Documentation

The central technical reference. Start with the [project overview](../README.md) or [quick start](../GETTING_STARTED.md). Main, published packages and experimental development have distinct qualification states.

## Engineering governance

[Jack Building Philosophy](../JACK_BUILDING_PHILOSOPHY.md) is the permanent engineering charter. [Governing Build Documents](Governing-Build-Documents/README.md) contains the active governing plans; completed programs are archived without retiring the charter.

## Architecture and cognition

| Subject | Reference |
| --- | --- |
| Runtime and authority boundaries | [Current runtime architecture](CURRENT_RUNTIME_ARCHITECTURE.md) |
| Cognitive stages, memory and evidence | [Cognition and Context Management](COGNITION_AND_CONTEXT.md) · [Agent profiles](../Agents/README.md) |
| Inspector (experimental) | [Read-only cognitive operation](INSPECTOR.md) |
| Dynamic Reasoning (experimental) | [Independent reasoning and output budgets; One-Shot Max](DYNAMIC_REASONING.md) |
| Adaptive Corrective Guidance (experimental) | [Evidence-driven operational recovery](ADAPTIVE_CORRECTIVE_GUIDANCE.md) |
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
