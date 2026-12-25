# Orchestration Documentation

Orchestration Gateway v2 is the current supervisor-to-worker control subsystem for Jack Kernel v0.1.1.

**Future architecture (non-normative):** [Jack Orchestration Whitepaper v1.1 — Distributed Cognition, Deterministic Governance](../Proposals/Jack_Orchestration_Whitepaper_v1.1.md) proposes external multi-runtime coordination and authorized inter-lane handoffs. It does not amend the Gateway v2 protocol or expand Version 1 requirements.

## Current normative documents

- [`ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md`](ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md) — canonical protocol, lifecycle, authority, replay, settlement, identity, and supervisor compatibility contract.
- [`ORCHESTRATOR_INSTRUCTIONS.md`](ORCHESTRATOR_INSTRUCTIONS.md) — operating instructions for supervisory agents, including local and cloud-supervisor use.

## Scope and historical evidence

The [current architecture](../CURRENT_RUNTIME_ARCHITECTURE.md) distinguishes direct harness inference from this optional supervisor-to-Pi control path. The [older diagrams](../../assets/orchestration/README.md) are historical deployment illustrations.

- [`Historical/`](Historical/) — dated acceptance evidence and earlier bridge/runtime identities.

Historical acceptance artifacts are evidence for what was validated at the time. They are not current bridge/runtime identity authority merely because they remain in the repository.

## Current security interaction

The last formally frozen security-phase checkpoint is **Phase 8**. Phase 9A was research only; later selected Runtime Code Integrity, Policy Integrity and Diagnostic Privacy are implemented. The Gateway describes optional Pi worker control, not the full current harness architecture. For exact current security claims and identities, read [`../../CURRENT_SECURITY_STATUS.md`](../../CURRENT_SECURITY_STATUS.md).

The orchestration authority model remains separate from the security phase stack:

- **Phases 0–3:** release-boundary security may withhold model material, but does not give a supervisor authority to fabricate task/run state, cancellation, settlement, or worker termination.
- **Phase 4:** represented-path and Workspace Lock decisions remain Kernel security decisions. They do not transfer lifecycle authority to the supervisor.
- **Phase 5:** the deterministic Consequence Gate selects the Kernel disposition for typed authoritative facts at the relevant consequence boundary. The supervisor cannot override or manufacture that disposition, and the outcome does not automatically widen to the whole task/run/process.
- **Phase 6:** the Authority & Security Ledger records selected established Kernel decisions/events. It is not Pi lifecycle authority, task/run/epoch authority, cancellation authority, settlement authority, or runtime-observability authority.
- **Phase 7:** known-credential isolation and integrated DLP apply at supported model, diagnostic, and orchestration release boundaries without transferring ownership of worker lifecycle state.
- **Phase 8:** bounded active-source authority gates selected Kernel admissions and releases. Source-authority loss does not imply worker cancellation or physical settlement; safe observation and previously completed cognition remain distinct.
- **Phase 9A:** experimental research closed without loaded-code-integrity enforcement. No new orchestration authority is implied.

The separation remains:

```text
security decision / security record
!=
orchestration lifecycle fact
!=
runtime observability
!=
physical settlement
```

Pi and the existing orchestration machinery remain authoritative for lifecycle facts within their validated boundaries.

## Core orchestration doctrine

- ports and sockets are transport locators, not logical identity;
- live runtime identity verification outranks stale observational manifest status;
- observability does not become cognition, cancellation, or commit authority;
- client disconnect is not implicit cognition cancellation;
- cancellation and physical settlement remain separate facts;
- the supervisor may interpret deterministic state but must not fabricate it;
- recoverable transport or telemetry failure must not destroy otherwise valid cognition merely because coordination became inconvenient.
