# Pi Integration for Jack Kernel v0.1.1

This directory contains two separate Pi integrations:

1. `jack-kernel.ts` — Jack provider/context-window synchronization.
2. `pi-control-bridge.ts` — accepted private Primary-Pi control bridge for Orchestration Gateway v2.

They serve different authority boundaries.

For ordinary current use, install stock Pi and select **4 — Harness Launcher → Pi → workspace**, then **1 — Start Kernel**. Jack launches the connected portable harness; the manual extension/bridge instructions below remain useful for explicit installations and supervised workers.

## Provider/context synchronization

Jack exposes the resolved backend context window through its model metadata. Pi custom models can retain stale static context metadata, so `jack-kernel.ts` registers/refreshes the `jack-kernel` provider from Jack's live metadata.

Install:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\install-jack-kernel-extension.ps1"
```

Default Jack root:

`http://127.0.0.1:8001`

The authority chain is:

`loaded backend context -> Jack detection -> Jack model metadata -> Pi contextWindow`

### Legacy numerical verifier compatibility

The Pi provider extension also registers an optional **`python_repl`** tool when connected to an active Jack runtime. This is a restricted numerical Python evaluator, not a general-purpose interpreter: it supports arithmetic, bounded numeric assignments, `print(...)`, and a small set of mathematical functions. Imports, filesystem/network access, unrestricted execution, and arbitrary Python functions are rejected. It uses a 5-second subprocess timeout and a 64 KiB output buffer.

The installation command above copies both `jack-kernel.ts` and `jack-numeric-verifier.py` into `~/.pi/agent/extensions`. **A fresh Git clone does not update already-installed Pi extensions.** Rerun the installer, then restart Pi or use `/reload` to make the tool visible.

The interpreter defaults to `python` on PATH; set `JACK_PI_PYTHON` to the fully qualified Python executable if needed. Jack's existing quantitative Antithesis gate requires the tool only when the caller's authorized schemas include `python_repl`. The model's proposed calculations still require meaningful evidence checks: successful tool execution alone is not proof.

## Accepted Orchestration Gateway v2 control bridge

`pi-control-bridge.ts` runs inside the **privileged Primary Pi worker**. It is private to Jack; Jack Orchestrator does not connect to it directly and does not receive its control token.

Install with Primary Pi stopped:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\install-pi-control-bridge-v2.ps1"
```

The installer is idempotent with respect to bridge configuration. If `~/.pi/agent/jack-kernel.json` is missing the orchestration fields, it provisions only the missing `controlPort` and `controlToken`; the default provisioned control port is `8013`. Existing provider settings, custom control ports, and existing control tokens are preserved.

Restart Primary Pi after installation.

Historical accepted Windows CRLF bridge SHA-256 (not the current installed identity):

`93A6843CDAAEDA637474B584919ED003930296DE281570E3DDC391F54EF65565`

Historical canonical repository LF SHA-256:

`8FFD33FD33AE15A785E2BF9015F17FC14F1DE27B09515D5E868EC163D54C15F0`

Measure the actual checked-out/installed bridge and confirm its live binding; these older accepted hashes are preserved only as evidence.

## Multi-endpoint worker bridges

The default private bridge remains `127.0.0.1:8013` for compatibility. Multi-endpoint operation adds per-process environment overrides without changing the existing single-worker configuration file.

For an effect-capable Jack lane, start a dedicated named Pi worker:

```powershell
.\start-pi-worker.ps1 -BridgeId debug-worker-01 -ControlPort 8014 -ControlToken "<worker-specific-secret>" -JackRuntimeId jack-debug-01
```

The bridge supports:

- `JACK_PI_CONTROL_PORT` — preferred loopback control port; `0` requests an OS-assigned port.
- `JACK_PI_CONTROL_PORT_FALLBACK` — when enabled, an occupied preferred port falls back to an OS-assigned loopback port.
- `JACK_PI_CONTROL_BRIDGE_ID` — stable worker/bridge identity.
- `JACK_PI_CONTROL_TOKEN` — explicit private control credential.
- `JACK_PI_CONTROL_REGISTRY_DIR` — optional bridge-manifest directory override.
- `JACK_PI_JACK_RUNTIME_ID` — owning Jack runtime identity used by the Pi provider.
- `JACK_PI_JACK_RUNTIME_REGISTRY_DIR` — optional Jack runtime-registry override.
- `JACK_PI_JACK_TOKEN` — optional Jack API credential for the owning runtime.

A running bridge publishes a local manifest containing its bridge ID, session instance ID, PID, preferred port, actual port, and fallback state. Named Jack worker bindings require an explicit `JACK_PI_CONTROL_TOKEN`; they do not inherit the ambient persisted token as worker-scoped authority. Jack also sends `X-Jack-Bridge-Id` on named control requests, and a mismatched named bridge rejects the request.

A named worker also requires an explicit owning Jack runtime ID. The Pi provider resolves that runtime's current actual endpoint from Jack's runtime registry and verifies `/health` reports the expected `runtime_id` before registering the provider. Thus a worker-control fallback or Jack-port fallback changes transport location without changing the logical worker-to-runtime binding.

Multiple Jack lanes must not implicitly share one privileged Pi worker in the first multi-endpoint release. A future shared multi-tenant worker requires its own independently validated worker-side isolation contract.

### Identity and transport clarification

The existing worker-bridge configuration above remains unchanged. The default `127.0.0.1:8013` control location and the default Jack `:8001` listener are compatibility/preferred transport locations, not worker/runtime identity.

Registry state locates candidate endpoints but does not outrank positive live identity. A named worker's Pi provider must verify that live `/health.runtime_id` matches its expected owning Jack runtime before registration. A stale manifest status does not invalidate a positively verified runtime; a live runtime-ID mismatch does.

The bridge binding and runtime binding remain distinct and explicit:

1. Jack lane -> named Pi worker/bridge identity plus credential.
2. Pi worker provider -> owning Jack `runtime_id`.

Endpoint fallback on either side changes transport location without changing these logical bindings.

### Run-bound identity

For an accepted controlled task, the bridge:

1. creates a task UUID and independent `runId`;
2. inserts a private per-dispatch correlation marker;
3. accepts/strips that marker only at the Pi `input` boundary for extension-injected input;
4. binds the pending identity through `before_agent_start`;
5. freezes `{taskId, runId, runEpoch}` at `agent_start`;
6. snapshots that positive binding for message/tool callbacks;
7. clears low-level attribution at `agent_end` so delayed events do not inherit stale ownership;
8. reuses the same `runId` and advances `runEpoch` on automatic retry/continuation;
9. closes the complete controlled run at `agent_settled`.

Unowned events remain unowned rather than borrowing the current task identity.

### Settlement ordering correction

The final accepted bridge clears `controlRun` and `activeRun` **before** emitting the terminal task snapshot from `agent_settled`. This ensures the public settled task event reports:

- the same task/run identity;
- `settledAt` populated;
- `runOpen:false`.

This is a correctness repair discovered during live cancellation acceptance; it does not change the architecture or narrow valid behavior.

### Cancellation

Cancellation is best-effort and becomes visible immediately. Physical settlement is distinct. Until the cancelled control run reaches `agent_settled`, a new controlled task is rejected. A queued cancelled private marker is swallowed at the exact input boundary rather than beginning model cognition.

If the positively correlated `before_agent_start` context reports that startup is busy, the bridge may request an abort at that boundary. Older Pi versions retain the existing `agent_start` abort fallback. A cancelled, armed start with no low-level run is retired only when Pi reports an aborted final settlement and no unrelated run is open. No timeout, idle sample alone, or generic event proves settlement. A preparation failure that produces no authoritative lifecycle event remains unresolved; do not admit overlapping controlled work.

This explicit run-control cancellation is separate from an HTTP client transport disconnect. Client disconnect alone is not cognition-cancellation authority.

## Authority boundary

Jack Orchestrator is a separate cognition-only supervisory client. It should use only Jack's public surfaces:

- cognition: `http://127.0.0.1:8001/v1`
- supervision: `http://127.0.0.1:8001/jack/orchestration`

The private bridge at `127.0.0.1:8013`, its `controlToken`, backend endpoints, and Primary Pi mutable state remain behind Jack.

### Native edit comparative experiment

Set `JACK_PI_NATIVE_EDIT_EXPERIMENT=1` in the local Pi worker environment to allow the registered native edit tool when already selected. The experiment retains the normal Kernel stage, credential, path and executor-admission protections; a denied or stale call remains blocked. Unset the variable (or set it to `0`) to restore the current native-only restriction. Third-party editors and independently disabled tools retain their existing behavior. Do not promote this experiment to a default without representative targeted-edit versus rewrite measurements.

The experiment issues one non-blocking correction advisory after two consecutive explicitly reported native exact-text failures for the same represented target. Jack verifies the pending call identity and Pi executor context before using the classification. Unknown or unrelated results interrupt this advisory sequence. The classification depends on the installed Pi version's recognizable error format; unrecognized errors retain normal tool recovery. It grants no authority and does not remove edit from the tool surface.
