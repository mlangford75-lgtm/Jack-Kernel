# Jack Kernel — Deterministic Security

**Programmable Cognition, Deterministic Control.**

![16 key protections and authority boundaries](../../assets/security/security-protections.svg)

The numbered panels separate mechanisms and authority boundaries for explanation; they are not a claim of 16 independent security products. The model proposes; Jack owns deterministic authorization within the boundaries it can establish.

| Protection | Plain-English explanation |
| --- | --- |
| 1. Host Authority | Caller/model content does not create new system authority. Jack owns stage topology, tool exposure, answer/commit boundaries and security release. |
| 2. StreamingIRQ | Holds the newest portion of represented streamed text and supported tool arguments for deterministic checks, including cross-chunk matching. Malformed protocol is handled as a fault, not automatically a security violation. |
| 3. Canary Tripwires | Registered values trigger on exact or configured contiguous partial matches. Adaptive sensitivity and per-value overrides control the threshold; quarantine derives from effective thresholds. Matching does not establish general encoded, fuzzy or aggregate leak detection. |
| 4. Reasoning Airlock | Applies represented-output protections to native reasoning fields provided to Jack. Provider-hidden reasoning is not observable. |
| 5. Credential Isolation and DLP | Protects registered known credential values at applicable input/release boundaries and recognized credential resources. It is not a general secret-discovery or encrypted-vault claim. |
| 6. Restricted Paths | Enforces represented NEVER targets, including applicable factory roots and additional operator-defined roots. Confirmed positive NEVER matches cause a hard interrupt before the consequential batch is released. |
| 7. Workspace Lock | Optional restriction on determinable filesystem targets outside the selected workspace. Does not certify unresolved shell effects, symlinks or physical filesystem object identity. |
| 8. Tool Authorization | Host-owned supported tool contracts, represented target checks and stage permissions govern release. An external executor's native authority and actual effects remain separate. |
| 9. Consequence Gate | Chooses the narrowest justified disposition. Confirmed violations can hard-interrupt; ordinary schema faults and recoverable denials can permit independently valid siblings. Already released safe output is not erased. |
| 10. Authority Ledger | Records established supported decisions in the current runtime. A recorded event is not new authority or proof of external execution. |
| 11. Runtime and Evidence Identity | Verifies runtime/lane bindings and configured API authentication, protects reserved evidence namespaces and binds evidence to authenticated transactions where supported. Ports are locators, not identity. |
| 12. Source Drift Protection | Measures protected source identity. Measurement uncertainty suspends affected authority; confirmed mismatch invalidates it. Valid completed work is not automatically discarded. |
| 13. Runtime Code Integrity | Checks selected live executable bindings, code identity and dependencies at defined boundaries. Not universal tamper resistance against arbitrary privileged same-process changes. |
| 14. Static Policy Integrity | Seals the resolved startup policy, including supported path, Canary and structured tool settings; model text cannot rewrite it. |
| 15. Dynamic Authority Integrity | Protects pending tool-transaction ownership, authorized transitions and authenticated result acceptance. Old or mismatched records do not authorize a new operation. |
| 16. Diagnostic Privacy | Withholds or redacts protected exact values in selected errors, telemetry and forensic archives. Does not guarantee arbitrary third-party logging privacy. |

## Related reliability safeguards

The configurable Loop Detector identifies exact repeated native reasoning cycles; bounded recovery distinguishes correctable invocation failures from established violations. Forensic records and tool lifecycle observations preserve provenance and useful work, but observation is not authorization or proof of physical settlement.

## Scope and qualification

Core protection composition is mandatory at secured startup. Workspace Lock and operator-defined Canaries are configurable. Native execution remains harness-owned where applicable; stock Codex CLI has scoped inference qualification, not mandatory Jack-mediated native executor admission. Jack is not a universal operating-system sandbox. This guide describes the current implementation and does not assert that every mechanism existed in the original Jack software or claim new security qualification.

For exact operator settings, scope and evidence, see [Security Center](SECURITY_CENTER_GUIDE.md), [StreamingIRQ sensitivity](STREAMING_IRQ_SENSITIVITY.md), [Recovery boundaries](RECOVERY_BOUNDARIES.md) and [Current Security Status](../../CURRENT_SECURITY_STATUS.md).
