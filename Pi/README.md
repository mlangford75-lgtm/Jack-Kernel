# Pi Integration for Jack Kernel

This directory contains two separate Pi integrations:

1. `jack-kernel.ts` — Jack provider/context-window synchronization.
2. `pi-control-bridge.ts` — accepted private Primary-Pi control bridge for Orchestration Gateway v2.

They serve different authority boundaries.

For ordinary current use, install stock Pi and select **4 — Harness Launcher → Pi → workspace**, then **1 — Start Kernel**. Jack launches the normal configured Pi with its user settings, extensions, MCP and persistent sessions. Only Jack's connection configuration is isolated. The separate `start-pi-portable.ps1` remains available for clean tests and controlled workers.

### Harness-specific skill discovery

Keep Pi-specific skills in the selected Pi profile's `skills/` directory (normally `~/.pi/agent/skills/`) or project `.pi/skills/`. Stock Pi also discovers shared `~/.agents/skills/` and ancestor `.agents/skills/` resources, which can contain instructions intended for another harness. For managed Jack sessions, the provider uses Pi 1.7's structured `before_agent_start` skill options to omit only automatically discovered shared resources from the model-facing default. Native Pi skills, package skills, explicitly configured resources and unknown provenance remain available; an exact `+path` in Pi's native `skills` settings or an explicit skill path opts a shared resource back in. Pi's original skill registry, explicit `/skill:name` commands, files, settings, tool authority and sessions are not changed. Other providers are unchanged. Pi's hook receives an already-rendered prompt. Jack returns a replacement of only the generated skill catalog entries verified one-to-one against the structured inventory, preserving all other prompt content. Older/custom interfaces lacking that inventory or an unambiguous matching rendered catalog retain their normal behavior. This is presentation scope, not a filesystem or execution security restriction.

A matching installed Jack provider is reused to avoid duplicate registration. If the selected Pi profile contains a stale Jack provider, refresh that extension explicitly; the launcher does not overwrite it.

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

### Native tool execution

For the ordinary Pi default selection (`read`, `bash`, `edit`, `write`), the Jack provider activates genuine registered `ls`, `find` and `grep` wherever the authenticated runtime flow contains a tool-enabled stage, regardless of model reasoning. The kernel continues to project the effective catalog per stage and apply existing executor/security checks. No fabricated schemas or mutation authority are added. Pi's explicit tool selection flags (`--tools`, `--exclude-tools`, `--no-tools`, `--no-builtin-tools` and their short forms), resolved `defaultTools` when exposed by Pi, non-default active selections, and subsequent removal of Jack-added inspection tools take precedence. On older Pi versions without the settings API, identical default-looking selections cannot always be distinguished from an explicit SDK choice; use Pi's explicit launch flags for such configurations. This is a session-local extension adaptation; no upstream Pi or saved settings are changed. Existing separately bound managed MCP/recall capabilities retain their contracts.

### Executor-side operational preflight

After ordinary executor security admission, Jack's Pi adapter may return a recoverable tool error for a positively identified operational obstacle. The first qualified implementation target is the Windows App Installer Python redirector: for a literal leading `python` or `python3` in the genuine native Bash tool, the adapter uses Pi's own local shell resolution and a short metadata-only reparse-point query. It does not launch Python, rewrite commands, change PATH or disable valid Microsoft Store Python installations. Only the specific App Installer redirector package, entry point and executable are recognized. The returned Jack Kernel Message identifies that the invocation was not executed and advises discovering a compatible interpreter with a bounded native tool timeout. A custom shell or shell prefix, unknown tool origin, unavailable APIs, ambiguous resolution, unreadable metadata or other unqualified conditions leave native execution unchanged. The short timeouts apply to the internal diagnostics only, not the user's tool invocation. This behavior applies to all Jack tool-enabled profiles using the qualified Pi executor; it is not a security restriction or a promise to detect arbitrary stalls. Other harnesses must use their own observed executor capabilities rather than Jack-host PATH.

The current Pi extension does not ship the historical restricted numerical verifier. The installer copies `jack-kernel.ts` only. Native harness execution remains subject to the applicable harness and Jack authority boundaries. A fresh clone does not update a globally installed extension; rerun the installer and restart Pi or use `/reload` when updating a manual installation.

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

Physical settlement is not itself proof of successful completion. Explicit incomplete assistant terminals, a reported abort, an unfinished final tool continuation, or settlement without an observed assistant result use the existing failed task disposition, preserving the exact available `final` result and permitting the next task after settlement. A successful later assistant result can still recover an earlier transient assistant failure. The optional `finalRunEpoch` field identifies the observed low-level epoch that supplied `final`. A later silent housekeeping or continuation epoch does not, by itself, invalidate the last observed clean result. Explicit aborts, failures and unresolved tool continuations remain distinct. The bridge reports observed answer provenance rather than inventing a new answer for a silent epoch. A bridge completion is a reported run outcome, not independent verification of the user's requested external effects.

### Cancellation

Cancellation is best-effort and becomes visible immediately. Physical settlement is distinct. Until the cancelled control run reaches `agent_settled`, a new controlled task is rejected. A queued cancelled private marker is swallowed at the exact input boundary rather than beginning model cognition.

If the positively correlated `before_agent_start` context reports that startup is busy, the bridge may request an abort at that boundary. Older Pi versions retain the existing `agent_start` abort fallback. A cancelled, armed start with no low-level run is retired only when Pi reports an aborted final settlement and no unrelated run is open. No timeout, idle sample alone, or generic event proves settlement. A preparation failure that produces no authoritative lifecycle event remains unresolved; do not admit overlapping controlled work.

This explicit run-control cancellation is separate from an HTTP client transport disconnect. Client disconnect alone is not cognition-cancellation authority.

## Authority boundary

Jack Orchestrator is a separate cognition-only supervisory client. It should use only Jack's public surfaces:

- cognition: `http://127.0.0.1:8001/v1`
- supervision: `http://127.0.0.1:8001/jack/orchestration`

The private bridge at `127.0.0.1:8013`, its `controlToken`, backend endpoints, and Primary Pi mutable state remain behind Jack.

### Native edit availability and recovery

Pi's registered native edit tool is available by default when already selected by Pi. The legacy environment switch `JACK_PI_NATIVE_EDIT_EXPERIMENT=0` explicitly opts out; unset or `1` enables the normal native edit path. All Kernel stage, credential, path and executor-admission protections remain in force. Third-party editors and independently disabled tools retain their existing behavior.

After two consecutive explicitly reported native exact-text matching failures on the same represented target, Jack directs the model to inspect the current file and switch to another available authorized editing method. The agent chooses and executes the alternative and verifies the result. Jack verifies pending call identity and Pi executor context before using the classification. Unknown or unrelated results interrupt the sequence; unrecognized errors retain normal recovery. This advisory grants no authority, never bypasses a denial and does not remove edit from the tool surface.
