# Jack Kernel Orchestration Gateway v2
## Canonical Technical Specification and Supervisor Compatibility Contract

**Kernel:** Jack Kernel v0.1.1  
**Subsystem:** Orchestration Gateway v2  
**Status:** current normative orchestration specification  
**Historical accepted Primary-Pi bridge SHA-256 (Windows CRLF representation):** `93A6843CDAAEDA637474B584919ED003930296DE281570E3DDC391F54EF65565`

**Historical canonical repository LF SHA-256:** `8FFD33FD33AE15A785E2BF9015F17FC14F1DE27B09515D5E868EC163D54C15F0`

## 1. Purpose and authority

Orchestration Gateway v2 defines the deterministic supervisor-to-worker control boundary around a privileged local worker such as Primary Pi.

The core rule is:

> **MODEL SOURCE MAY VARY. CONTROL BOUNDARY DOES NOT.**

> **Be strict about truth, identity, authority, and irreversible consequences; be resilient about useful work.**

A supervisor may use cloud-hosted cognition or local-model cognition. Every supervisor-to-worker control action crosses Jack Kernel. When the supervisor itself uses a local model, its own inference also crosses Jack Kernel. A locally modeled supervisor or worker does not connect directly to the local model backend.

This document is normative for orchestration protocol, lifecycle, authority, and compatibility. Operational behavior for a supervising agent is defined in [`ORCHESTRATOR_INSTRUCTIONS.md`](ORCHESTRATOR_INSTRUCTIONS.md).

The original September 12, 2026 live acceptance record is preserved as historical evidence under [`Historical/ORCHESTRATION_GATEWAY_V2_ACCEPTANCE_REPORT_2026-09-12.md`](Historical/ORCHESTRATION_GATEWAY_V2_ACCEPTANCE_REPORT_2026-09-12.md). That acceptance used an earlier bridge identity and must not be read as the identity of the current bridge.

## 2. Supported supervisory topologies

### 2.1 Cloud-model supervisor

```text
Cloud-model supervisor
  <-> native cloud model/provider

Cloud-model supervisor
  -> Jack Kernel :8001/jack/orchestration
  -> private worker bridge
  -> local worker
  -> Jack Kernel :8001/v1
  -> configured local backend
```

The cloud supervisor retains its native cloud cognition. Jack does not replace the cloud supervisor's model provider.

### 2.2 Local-model supervisor

```text
Local-model supervisor
  -> Jack Kernel :8001/v1
  -> configured local backend

Local-model supervisor
  -> Jack Kernel :8001/jack/orchestration
  -> private worker bridge
  -> local worker
  -> Jack Kernel :8001/v1
  -> configured local backend
```

When Jack and the backend are configured for multiple concurrent requests, local supervisor and worker inference may overlap through the same Jack Kernel. Neither may bypass Jack.

## 3. Public and private surfaces

### 3.1 Public Jack orchestration surface

A supervisor uses:

```text
GET  /jack/orchestration/status
GET  /jack/orchestration/events
POST /jack/orchestration/tasks
POST /jack/orchestration/tasks/cancel
POST /jack/orchestration/session/new
```

Task submission body:

```json
{"prompt":"<non-empty task text>"}
```

A local-model supervisor additionally uses Jack's model-facing `/v1` inference surface for its own cognition.

### 3.2 Private worker-control surface

The reference Pi bridge exposes a private control surface to Jack:

```text
GET  /v1/status
GET  /v1/events
POST /v1/tasks
POST /v1/tasks/cancel
POST /v1/session/new
```

The reference bridge is loopback/private and separately authenticated. The supervisor must not call the private bridge directly and must not receive, read, cache, or use the Pi control token.

### 3.3 Multi-endpoint runtime lanes, identity, and observability

The existing public/private surfaces above remain authoritative. In a multi-endpoint deployment, a port is only a transport locator. The default Jack listener at `:8001` and the default Pi control listener at `:8013` are compatibility locations, not permanent runtime or worker identities.

A runtime lane retains its logical `runtime_id`, `lane_id`, mode, and applicable task/run/security ownership when a recoverable preferred-port collision moves it to a validated OS-assigned loopback endpoint.

Runtime manifests provide discovery evidence. Named Pi providers resolve a candidate endpoint from the runtime registry and positively verify live `/health.runtime_id` before use. Stale observational manifest status must not veto a positively verified live runtime; live identity mismatch remains a hard identity failure.

Privileged worker ownership is explicit in both directions: Jack lane -> named Pi bridge/worker plus credential, and Pi provider -> owning Jack runtime. Endpoint movement does not change either binding.

Authenticated `GET /jack/runtime/status` is process-local observability. It is not orchestration task authority, model context, cognition authority, cancellation authority, or commit authority. When telemetry is not trustworthy, Jack reports degraded/unknown state rather than manufacturing a deterministic state.

A lost HTTP/SSE client transport connection is not an implicit cancellation request. Reconnection/replay/reconciliation remains the correct supervisory response unless a separate authorized cancellation exists.



## 4. Deterministic authority boundary

The supervisor may decide:

- what work to delegate;
- how to decompose the user's objective;
- whether more worker work is useful;
- whether a result should be checked or revised;
- whether to request cancellation or session replacement;
- when the user's overall objective has been satisfied.

Jack and the worker-control path remain authoritative for:

- task admission;
- worker readiness;
- `task_id`;
- `run_id` and `run_epoch`;
- event attribution/provenance;
- cancellation state;
- physical settlement;
- session replacement state;
- replay sequencing;
- worker availability;
- private bridge authentication.

The supervisor may interpret these facts. It must not fabricate them.

A supervisor may request cancellation based on its judgment or the user's instruction. The act of requesting cancellation does not allow the supervisor to invent that cancellation succeeded, that the worker failed, or that the run settled. Those facts remain deterministic Jack/worker state.

## 5. Required worker-adapter capabilities

A Pi-like worker adapter must expose enough deterministic state to support:

1. status and readiness;
2. live events;
3. task submission;
4. cancellation;
5. new-session control;
6. physical settlement;
7. stable task/run correlation;
8. explicit readiness during runtime/session replacement.

The bridge is infrastructure, not a reasoning agent. It must not guess task ownership, invent run identity, hide lifecycle transitions, or manufacture success.

## 6. Task identity, run identity, and epochs

Gateway v2 separates:

```text
task_id
run_id
run_epoch
```

- `task_id` is the stable control-request identity created for submitted work.
- `run_id` is the stable correlation identity for the complete controlled operation.
- `run_epoch` is the low-level worker execution generation within that control run.

A controlled operation may contain multiple low-level epochs because the worker may retry or continue after `agent_end` before final settlement.

```text
run_id = R
  epoch 1: agent_start ... agent_end
  epoch 2: retry agent_start ... agent_end
  epoch 3: continuation agent_start ... agent_end
  ...
agent_settled closes R
```

A task ID is not a run ID. Ownership is not inferred merely because a task happens to be current.

## 7. Reference Pi correlation mechanism

The validated Pi bridge creates a private per-dispatch correlation marker alongside a controlled `task_id` and `run_id`. The marker is recognized only at Pi's extension-injected `input` boundary and stripped before model-visible prompt processing.

Binding advances through the worker lifecycle:

```text
POST /tasks
  -> pending dispatch {task_id, run_id}
  -> exact extension-input marker observed
  -> before_agent_start
  -> agent_start
  -> active {task_id, run_id, run_epoch}
```

At `agent_start`, message/tool callbacks may snapshot the positive run binding. At `agent_end`, low-level active-run ownership is cleared immediately. Events arriving after `agent_end` do not inherit stale run ownership merely because the higher-level control task has not yet settled.

`agent_settled` closes the complete control run.

This design was originally validated against Pi 0.84.2 lifecycle semantics. When changing Pi versions, the extension lifecycle assumptions must be revalidated rather than treated as timeless Pi behavior.

## 8. Event attribution and preservation

Run-bound events may carry:

```json
{
  "seq": 123,
  "task_id": "...",
  "run_id": "...",
  "run_epoch": 1,
  "attribution": "pi_run_bound",
  "type": "message",
  "source": "pi",
  "source_at": "...",
  "jack_received_at": "...",
  "data": {},
  "source_event": {}
}
```

Task-state events use task-intrinsic attribution. Events without positive ownership evidence remain unowned with null task/run identity.

Jack normalizes transport identity while preserving the underlying source event. It must not repair missing ownership by guessing.

## 9. Status and SSE answer different questions

`GET /jack/orchestration/status` answers compact authoritative lifecycle/control questions such as readiness, current task/run identity, cancellation state, `runOpen`, and settlement.

`GET /jack/orchestration/events` provides the chronological record of worker activity and lifecycle transitions.

A status snapshot is not a live-progress stream. During active supervision, a supervisor must consume SSE rather than conclude that work is stalled merely because the compact status snapshot did not change.

Absence of visible progress is not proof of failure or settlement.

## 10. Replay and sequence contract

Jack assigns process-local monotonically increasing `seq` values and maintains a bounded in-memory replay window.

Default replay retention:

```text
512 events
```

Reconnect using either:

```text
Last-Event-ID: <last processed seq>
```

or:

```text
GET /jack/orchestration/events?after=<last processed seq>
```

If the requested position has fallen outside retained history, Jack returns HTTP `409` with `orchestration_replay_gap` and the retained range. A replay gap must not be silently treated as complete history.

The replay buffer is transport recovery state, not durable forensic memory.

## 11. Readiness and session replacement

A controlled task may be admitted only when authoritative status reports:

```text
sessionReady == true
sessionTransitioning == false
```

Session replacement uses the public Jack route and requires a new ready `sessionInstanceId` before follow-up work.

A temporary Jack `502` may occur while the private worker bridge is deliberately being replaced. The supervisor continues through Jack; it does not use the private bridge as a fallback.

Elapsed time or a fixed sleep is not readiness proof.

## 12. Completion and physical settlement

These are distinct lifecycle facts:

```text
message_end
agent_end
agent_settled
```

`message_end` is not task completion. `agent_end` closes a low-level worker epoch but does not necessarily establish physical settlement.

The strongest terminal condition is a terminal task state with:

```text
runOpen == false
settledAt present
```

Logical cancellation may be visible while `runOpen == true`. New overlapping controlled work is blocked until the prior control run is physically closed.

## 13. Retry and recoverable-failure semantics

A legitimate retry/continuation keeps the same `run_id` and increments `run_epoch`.

Historical assistant failure from an older epoch may remain visible as prior diagnostic state without poisoning the live retry epoch. A later successful assistant completion may clear that prior assistant failure state.

Structured tool failures remain diagnostic evidence. A tool error does not automatically force the overall controlled task to fail if the worker subsequently recovers and completes successfully.

The bridge must not infer failure from free-form model/tool text. Structured runtime metadata is authoritative.

## 14. Failure behavior

If Jack cannot reach the private worker bridge, Jack returns deterministic gateway failure. The supervisor must not fabricate queued/running/completed state and must not bypass Jack to contact the bridge or backend directly.

Ambiguous task submission must be resolved through Jack state before retrying because blind retry can duplicate work.

Recoverable endpoint collision, endpoint movement, stale observational status, runtime-activity telemetry failure, and client transport disconnect do not by themselves acquire authority to destroy otherwise valid cognition. Hard identity, credential, run/epoch, security, integrity, and irreversible-effect boundaries remain deterministic authority failures.

## 15. Supervisor compatibility contract

A compatible orchestration agent must be able to:

- interpret the user's objective and decide what to delegate;
- query worker readiness through Jack;
- submit tasks through Jack;
- consume Jack's live SSE worker stream;
- retain and interpret `seq`, `task_id`, `run_id`, `run_epoch`, attribution, and source;
- observe worker messages and tool activity;
- distinguish visible answer generation from physical settlement;
- request cancellation through Jack;
- replace the worker session through Jack;
- reconnect and replay SSE safely;
- report replay gaps explicitly;
- interpret results and issue follow-up instructions when needed;
- never contact the private worker bridge directly;
- never bypass Jack for worker control;
- when locally modeled, send supervisor inference through Jack rather than directly to the local model server.

A cloud-model supervisor keeps its own cognition on its native cloud provider and uses Jack for worker control/observation. A local-model supervisor uses Jack for both local cognition and worker control.

## 16. Current implementation identity and historical acceptance

A historical validated Primary-Pi bridge identity is recorded below. The current implementation has changed; measure the installed revision rather than assuming these hashes still apply:

```text
Pi/pi-control-bridge.ts
Windows CRLF SHA-256 93A6843CDAAEDA637474B584919ED003930296DE281570E3DDC391F54EF65565
Canonical repository LF SHA-256 8FFD33FD33AE15A785E2BF9015F17FC14F1DE27B09515D5E868EC163D54C15F0
```

The September 12 Gateway v2 live acceptance was performed against an earlier bridge identity:

```text
D066FA2F9B8A3735A60F57F028087F314F484B28DBD10640FB3D64A4FA29C664
```

That acceptance remains valid as historical evidence for the boundary tested at that time. Subsequent validated bridge revisions improved retry/recovery and settlement semantics without making the old acceptance artifact the identity authority for the current runtime.

The current bridge is `Harness_Launcher/Pi/pi-control-bridge.ts` at the actual checked-out revision. Verify its exact bytes and positive runtime/bridge binding; do not treat historical digests as live identity. See the [Pi guide](../../Harness_Launcher/Pi/README.md).

## 17. Canonical architecture rule

```text
Cloud cognition:
Cloud model <-> Supervisor
Supervisor -> Jack -> Worker
Worker     -> Jack -> Local model

Local cognition:
Supervisor -> Jack -> Local model
Supervisor -> Jack -> Worker
Worker     -> Jack -> Local model
```

> **Probabilistic cognition may propose, but deterministic software must dispose.**

The supervisor and worker models may reason. Jack and deterministic worker-control software own task admission, readiness, run ownership, cancellation state, settlement, replay, and control authority.

## 18. Security-layer interaction clarification

The Phase 0–3 Kernel security layer is orthogonal to orchestration lifecycle state and does not transfer security authority to the supervisor.

- Jack may withhold unreleased model material at the Kernel release boundary under StreamingIRQ/Canary enforcement.
- A confirmed hard-security release event may interrupt the affected release boundary, but the supervisor must not fabricate task cancellation, settlement, worker termination, or run ownership from that fact.
- `StreamingIRQProtocolError` is specifically an ordinary malformed-stream protocol failure, not hard-security authority. Previously proven-safe quarantined cognition may be flushed before the protocol failure propagates.
- Client disconnect remains non-authoritative for cognition cancellation.
- The supervisor must not bypass Jack, the guarded model-facing release path, or the private-worker boundary because a security or protocol gate denied/withheld material.
- Security status, runtime observability, task/run lifecycle, and physical settlement remain distinct facts. Each is authoritative only within its owning deterministic mechanism.

The validated Phase 0–3 security checkpoint is documented at `docs/security/SECURITY_LAYER_PHASE0_3_VALIDATED_2026-09-27.md`. The Phase 0–3 checkpoint did not include later path controls. For current cumulative protections and scoped qualification, see [current security status](../../CURRENT_SECURITY_STATUS.md).

<!-- PHASE4_ORCHESTRATION_SECURITY_INTERACTION_2026-09-30 -->

## 19. Phase-4 Restricted Paths and Workspace Lock interaction

Phase 4 is validated at implementation freeze `0e897b801d5b5da8d604cf21556b40da769c26fe`.

The Phase 0-3 discussion in Section 18 remains preserved as historical checkpoint documentation. Its statement that Restricted Paths and Workspace Lock were future work describes the earlier checkpoint only.

Current rules:

- a positive deterministic NEVER-path match is a Kernel hard-security decision;
- an ordinary deterministic outside-workspace filesystem consequence is normally `DENY_AND_CONTINUE`;
- neither result gives a supervisor authority to fabricate cancellation, settlement, worker termination, run ownership, or runtime activity state;
- independently safe cognition and independently safe sibling consequences remain preservable where protocol truth permits;
- deterministic non-filesystem PowerShell providers and pathless ordinary commands are not converted into workspace violations merely because cwd is elsewhere;
- the supervisor must not bypass Jack to evade a path-policy decision;
- represented-path authorization does not claim final-object filesystem attestation.

Security outcome, runtime observability, task/run ownership, cancellation, physical settlement, and orchestration authority remain separate deterministic domains.

Current Phase-4 validation record:

`docs/security/SECURITY_LAYER_PHASE4_VALIDATED_2026-09-30.md`

Current governing amendment:

`Documentation/Security/GOVERNING_DOCUMENT_SECURITY_AMENDMENT_PHASE_4_2026-09-30.md`
