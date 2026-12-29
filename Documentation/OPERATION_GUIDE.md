# Jack Kernel — Operation Guide

Jack Kernel is a host-authoritative inference mediation/control layer between an application or agent and an OpenAI-compatible model backend.

Commands and repository paths are relative to the repository root unless stated otherwise.

Default inference topology:

```text
agent -> Jack Kernel :8001/v1 -> backend
```

With Orchestration Gateway v2 enabled, Jack can also mediate a supervisory control plane:

```text
Supervisor -> Jack :8001/jack/orchestration -> private worker bridge -> worker
```

Primary Pi remains the reference local worker. The current Main runtime is **v0.5.0-dev.1**; the last published package remains **v0.1.1**. See [Release Status](RELEASE_STATUS.md). The development version remains distinct from final Omni release; **Orchestration Gateway v2** is the orchestration subsystem/protocol revision.

> **Read first:** [README](../README.md). The [original plain-English guide](Historical-Build-Record/00_Jack_Kernel_Plain_English_Master_Guide_v0.1.1.docx) is historical.
>
> **Current security truth:** `CURRENT_SECURITY_STATUS.md`

For the current orchestration protocol and compatibility contract, read `Documentation/Orchestration/ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md`.

For historical supervisor operating patterns (not a qualification of the Codex Desktop connector), read `Documentation/Orchestration/ORCHESTRATOR_INSTRUCTIONS.md`.

Historical acceptance/build evidence is indexed under `Documentation/Orchestration/Historical/` and `Documentation/Historical-Build-Record/`. Outdated Agentic test runs and experimental operating guides are available through Git history rather than the current checkout. Historical material is not current runtime identity or security authority merely because it remains available.

## 1. Requirements

- Windows 10/11
- Python 3
- A supported OpenAI-compatible backend with a model loaded

The recommended Windows runtime and pinned qualification baseline is **Python 3.14.11**. The Pi control-bridge validation harnesses use **Node.js 24.16.0**. Other Python 3 and Node versions may work, but they are not the pinned CI baseline. Each secured serving process reports a non-blocking runtime compatibility warning on Windows CPython 3.14 before 3.14.11, where the upstream listener correction is absent. Other Windows interpreters outside the pinned baseline receive an informational qualification notice, not a defect assertion. The notice uses existing runtime logging, does not alter startup admission or model context, and is silent on the pinned Windows interpreter and on non-Windows hosts.

**Recommended fresh-clone setup (PowerShell, from the repository root):**

```powershell
.\setup.bat
.\run-tests.bat
.\start.bat
```

`setup.bat` creates a repository-local `.venv` and installs the pinned runtime and test dependencies. `run-tests.bat` runs the regression suite using that exact interpreter. `start.bat` automatically invokes setup on a truly fresh clone and always runs using the local `.venv`; it never silently switches to a different global Python. A pre-existing but incomplete `.venv` produces an actionable error instead of a partial launch: rerun `setup.bat` to repair it.

**Why this matters:** Security tests intentionally replace `HOME`, `USERPROFILE`, and `APPDATA` inside child processes. Packages installed in a per-user Python directory can disappear under that isolation even when pytest itself starts. The local `.venv` keeps `httpx` and other dependencies available to child processes without weakening the security tests or their isolated environment.

The runtime requirements pin FastAPI, Uvicorn, and HTTPX; `requirements-test.txt` includes pytest. `constraints.txt` pins their validated transitive dependencies. The scripts do not change the caller's environment variables, system Python installation, or external model backend. The Python 3.14.11 maintenance release passed the targeted Windows listener remediation test and the updated-baseline Main CI. Other compatible Python versions are not blocked. Existing virtual environments must be recreated explicitly using the [migration instructions](../GETTING_STARTED.md#update-an-existing-windows-environment). The test environment also installs the existing pinned durable-state encryption dependency for complete regression coverage; requirements.txt remains runtime-only.

## 2. Start Jack

```powershell
.\start.bat
```

Preferred agent-facing endpoint (verify the actual listener if fallback is enabled):

```text
http://127.0.0.1:8001/v1
```

Virtual model ID:

```text
jack-kernel
```

Health check:

```text
http://127.0.0.1:8001/health
```

Port 8000 remains available for a custom OpenAI-compatible/vLLM backend. Do not globally replace backend port 8000 with Jack's listener port 8001.

## 3. Choose an agent and harness

Select **3 — Agents** in the launcher. Select Native Reasoning for `off`, `on`, `none`, `minimal`, `low`, `medium`, `high`, `xhigh` (existing default), or `max`. Jack resolves supported equivalents from loaded-model metadata when available. Agentic offers Flash, Balanced and Thorough. Flash uses one thinking-off model stage; Balanced uses Stage 1 ON / Stage 2 OFF; Thorough uses both ON. Translated is retired. Tools-off Stage 2 retains source-only working knowledge, not a new answer. The host preserves exact canonical request and completed answer separately and does not replay them into the memory pass.

**Native ownership.** Native selections keep one model stage and the calling agent's task, system/developer instructions, tool schemas and authorized workflow. Jack retains inference settings, budgets, security, provenance, ACG and recovery. Jack's existing sampling configuration and defaults remain unchanged. The Preserve Thinking setting applies to Native tool continuations. Standard-wire custom backends do not receive unqualified thinking controls; runtime status distinguishes requested controls from verified behavior. Native Chat Completions forwards a valid caller stop value for the current request, subject to actual backend support.

**Thinking-off budget:** Every effective thinking-off stage (including Flash and thinking-off memory passes) requests a separate one-token reasoning budget on the explicitly selected template or top-level native-control adapter. llama.cpp also receives `thinking_budget_tokens=1`; LM Studio retains the template budget even with top-level controls selected, and requests its independent top-level `reasoning_tokens=1` control for every effective thinking-off stage, including models with missing capability metadata or templates that ignore native OFF. Declared native OFF retains the existing `reasoning_effort="none"` path alongside the numeric backstop. When the loaded model does not advertise OFF (including missing metadata), omit the categorical effort instead of asking LM Studio to convert unsupported OFF into a custom template field; retain the template flags and independent numeric budget. This avoids the unsupported conversion observed with GPT-OSS Vision v3. Actual numeric-budget enforcement on that loaded model remains unqualified until a live check demonstrates the transition to answer generation. The LM Studio request parameter was introduced in [0.4.8](https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.4.8); acceptance is not proof of enforcement. Do not send an unsupported categorical OFF effort when discovery declares only positive levels. Answer allowances and thinking-on stages remain unchanged, including the deliberately thinking-on Coder executor. Ollama's native OFF request and standard-wire custom endpoints do not have an established independent budget control; Jack logs that limitation rather than inventing a parameter or limiting answer length. The presence of a budget on the wire does not establish backend enforcement. For llama.cpp, use a build that supports the request-local budget and avoid conflicting server-wide budget overrides; a recognizable native thinking transition is required. Live model/backend qualification remains necessary.

Coder has Flash, Balanced and Thorough Architect profiles. Architect specifies and may inspect read-only; Coder independently implements, verifies and answers. Coder Flash and Balanced use a thinking-off Stage-2 memory inference; Thorough permits thinking there. Debugger is one launcher selection with Medium (default) and X-High effort profiles, preserving both existing report-only implementations and their remaining qualification obligations. Legacy TAS/Deep Reasoning and Ultra are not current launcher selections.

Select **4 — Harness Launcher**, choose Pi or Codex CLI, then an existing workspace. Select **1 — Start Kernel**. Windows launches the harness in a separate PowerShell console. Choose None for server-only mode. Pi and Codex must be installed independently. On the experimental candidate, interactive launching preserves normal harness configuration, extensions/plugins, MCP and session history; only the selected Jack connection is session-local. Isolated test/worker profiles remain separate. For Codex, read the [integration guide](../Codex/README.md): native execution remains harness-owned; mandatory Jack native admission and Desktop are unqualified.

**Agent scratch files.** Managed Pi and Codex sessions use the workspace-relative convention `.jack-tmp/<session-id>`. Execution-capable stages are told to create it only when authorized temporary work requires it. Use the same workspace-relative or native absolute path for writing and checking files; do not mix shell-global `/tmp` with Windows-native runtimes. Jack does not pre-create the folder, redirect OS/harness temporary directories, automatically delete scratch data, or grant new filesystem authority. Read-only and tools-off stages retain their existing restrictions. Direct API clients without a managed workspace retain their existing behavior.

On the experimental candidate, Inspector and One-Shot Max are additional cognitive programs. See [Inspector](../Agents/Inspector/README.md) and [Dynamic Reasoning](DYNAMIC_REASONING.md); these are not qualified Main features.

## 4. Optional Pi provider/context synchronization

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\Pi\install-jack-kernel-extension.ps1"
```

Restart Pi or reload its extensions. The provider extension obtains the effective context window from Jack rather than relying on a stale Pi-side static guess.

## 5. Optional Orchestration Gateway v2 worker bridge

Stop Primary Pi, then install the run-bound control bridge from your checked-out revision:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\Pi\install-pi-control-bridge-v2.ps1"
```

Restart Primary Pi afterward. The installer backs up the previously installed bridge and preserves Pi's Jack configuration.

The bridge identity must be verified against the actual installed revision and its owning runtime; historical digest values are not current installation checks.

The bridge creates separate task/run identities, strips its private correlation marker before model-visible prompt processing, binds ownership only from positive run evidence, clears low-level ownership at `agent_end`, and physically closes the control run at `agent_settled`.

Retry/continuation epochs retain one stable `run_id` while incrementing `run_epoch`. Historical assistant failure from an older epoch can remain diagnostic without poisoning a live retry epoch. Structured tool failures remain visible as diagnostics but do not automatically force the overall task to fail if the worker recovers successfully.

## 6. Concurrent supervisor and worker inference

Jack's inference semaphore is configurable.

Use Jack's launcher:

1. Open **Advanced** settings.
2. Set **Maximum concurrent Kernel requests** to `2`.
3. Save.
4. Start Jack.

The saved launcher configuration is authoritative for the child server process. Setting only a parent-shell `JACK_MAX_CONCURRENT` variable is not sufficient when the launcher configuration still says `1`.

Validated evidence establishes request-level coexistence through shared Jack/backend infrastructure. It does not by itself prove physically simultaneous GPU generation when the backend exposes fewer physical generation slots.

## 7. Public orchestration routes

```text
GET  /jack/orchestration/status
GET  /jack/orchestration/events
POST /jack/orchestration/tasks
POST /jack/orchestration/tasks/cancel
POST /jack/orchestration/session/new
```

Normal task body:

```json
{"prompt":"..."}
```

The private Primary-Pi bridge remains separately authenticated. Supervisory clients must not bypass Jack or use the bridge control token.

## 8. Replay, cancellation, recovery, and failure behavior

- Public SSE events receive monotonic process-local `seq` values.
- Default replay retention is 512 events.
- Reconnect with `Last-Event-ID` or `?after=<seq>`.
- A request older than the retained window returns HTTP `409` with `orchestration_replay_gap`.
- Cancellation and physical settlement are separate facts.
- A new controlled task is not admitted while the prior control run remains physically open.
- Terminal settlement reports `runOpen:false` with settlement metadata.
- A retry/continuation keeps the controlled `run_id` and advances `run_epoch`.
- Structured tool failures remain diagnostic and can be recovered from by later successful worker execution.
- If Primary Pi is unavailable while Jack remains alive, Pi-dependent gateway operations fail deterministically. There is no direct-Pi or backend-control fallback.
- A lost HTTP/SSE client transport connection is not implicit cognition-cancellation authority.

## 9. Regression checks

Use the repository-local environment:

```powershell
.\run-tests.bat
.\.venv\Scripts\python.exe -m py_compile jack_kernel.py
node tests\pi_control_bridge_v2_harness.mjs
```

Node is required for the independent Pi bridge harnesses. A successful compile is not runtime qualification.

The merged [PR #187](https://github.com/mlangford75-lgtm/Jack-Kernel/pull/187) candidate passed all 1,089 retained Windows cases and six specialized workflows. The older PR #184 results are historical; reduced coverage does not establish that all historical failures were fixed. See [Current Security Status](../CURRENT_SECURITY_STATUS.md) for the exact qualification scope. Earlier clean Phase-6 and post-PR #46 counts remain historical evidence, not today's full-suite expectations.

## 10. Multi-endpoint runtime lanes

Multiple simultaneous Jack instances are supported, including separate
`start.bat` launcher windows. Use a distinct listening endpoint and runtime
identity per instance; the normal launcher generates a unique runtime identity
and can allocate a free loopback port when fallback is enabled. Read the
actual bound endpoint from the serving runtime log, not the preferred port
shown before startup. Closing one instance does not authorize closing another.

Launcher settings are shared durable defaults (last successful save wins);
each running server has its own startup configuration snapshot. For explicit
independent hot runtime lanes, use `start-lane.ps1` from the repository root.
If separate durable Agentic journal histories are required, set
`JACK_AGENTIC_FORENSIC_DB` to a different file for each lane before startup.
The existing default journal is shared and retained for restart recovery.
Use separate named Pi bridges for privileged worker lanes.

Example:

```powershell
.\start-lane.ps1 -RuntimeId jack-agentic-01 -Mode "Local Agentic (Preserve Thinking)" -Port 8101
.\start-lane.ps1 -RuntimeId jack-debug-01 -Mode code-debugging -Port 8102
.\start-lane.ps1 -RuntimeId jack-native-01 -Mode x-high -Port 8103
```

Each lane is a separate Jack process. All may point to the same backend and loaded model. The local `JACK_MAX_CONCURRENT` semaphore limits only one Jack process; it is not a cross-process GPU scheduler.

If a preferred loopback port is occupied and fallback is enabled, Jack attempts the next consecutive port (for example, 8001 -> 8002 -> 8003), skipping unavailable ports. It tries up to 32 adjacent ports, without exceeding 65535, before asking the OS for a free loopback port. Each successful bind reserves the socket immediately; no existing listener is displaced. Explicit port 0 still requests dynamic allocation directly, and disabled fallback retains exact-port behavior. Discover runtime addresses with:

```powershell
Invoke-RestMethod http://127.0.0.1:8101/jack/runtimes | ConvertTo-Json -Depth 8
```

A lane that needs a privileged Pi worker should be paired with its own named bridge. Start the worker in a separate PowerShell window with a unique bridge ID and explicit token:

```powershell
.\Pi\start-pi-worker.ps1 -BridgeId agentic-worker-01 -ControlPort 8013 -ControlToken "<lane-specific-secret>" -JackRuntimeId jack-agentic-01
```

Then launch the owning Jack lane with the same worker identity/token:

```powershell
.\start-lane.ps1 -RuntimeId jack-agentic-01 -Mode "Local Agentic (Preserve Thinking)" -Port 8101 -WorkerBridgeId agentic-worker-01 -WorkerControlToken "<lane-specific-secret>"
```

Named workers publish their actual control endpoint after binding. Endpoint movement does not change worker identity. Jack resolves the named worker from the local bridge registry and rejects bridge-identity mismatches. The worker's Pi provider separately resolves its owning Jack runtime by `JackRuntimeId` and verifies live runtime identity before provider registration.

Do not treat available lane count as inference-slot count. Before declaring a shared backend qualified for many concurrent lanes, verify backend-side admission/queueing behavior under N>K load.

### Multi-endpoint governance clarification

- ports/sockets/URLs are transport locators, not runtime identity;
- runtime manifests provide discovery evidence;
- positive live `/health.runtime_id` verification establishes the identity actually reached;
- a stale manifest status must not veto positively verified live identity;
- live identity mismatch remains an identity failure;
- named privileged workers remain two-sided bindings: Jack lane -> named Pi worker/bridge and Pi provider -> owning Jack `runtime_id`;
- `JACK_MAX_CONCURRENT` remains process-local;
- authenticated `GET /jack/runtime/status` is best-effort observability, not cognition, stage, cancellation, or commit authority;
- degraded telemetry reports unknown rather than inventing state;
- client transport disconnect does not authorize cognition cancellation.

### Standalone Windows Context Monitor (experimental)

When **Start Kernel** launches on Windows, Jack opens a separate **Jack — LLM Context Monitor** window by default. The window connects only to Jack's authenticated loopback `/jack/runtime/status` endpoint, using the actual runtime-bound port (including dynamic fallback ports) and exact runtime ID. It polls approximately every 1.5 seconds. It never sends a generation request, modifies model context, controls tools, or blocks Jack if its GUI/telemetry fails. Closing the monitor leaves the kernel running.

In the launcher, select **C — Context monitor** to toggle the next startup ON/OFF; select **S** to save the preference. Defaults to ON for a Windows interactive launch. Headless/non-Windows servers do not launch a GUI. The monitor requires Python's standard-library Tkinter installation; if unavailable it exits independently without impacting Jack. Multiple Jack lanes can have their own windows and runtime identities.

The monitor consumes one **backend-neutral per-dispatch measurement contract** from Jack. It distinguishes the reported receiving capacity (observed loaded allocation versus configuration or unknown), current rendered input or backend-reported input, cumulative generated tokens and request total, and actual retained sequence occupancy. The accent-colored physical occupancy gauge and remaining physical capacity require independently qualified native occupancy or verified no-eviction accounting for the matching request. The distinctly colored logical bar can instead show observed input or request-total tokens relative to that dispatch's verified capacity; it is explicitly not retained occupancy or available space. Historical readings use their own recorded capacity, and the last completed runtime inference is labeled distinctly when no prior reading belongs to the selected request. Select concurrent request IDs independently. Each dispatch, retry, stage transition or receiving endpoint change starts a fresh observation; prior readings are historical, and an auxiliary endpoint does not inherit primary capacity. Offline or unavailable telemetry stays unknown.

Request retirement displays the existing counts of native reasoning characters and historical tool-exchange messages removed by Jack's active history projection, including Coder Architect reasoning retirement. These are request-local operation counts supplied at dispatch, not unique saved tokens, byte savings, or physical KV changes. Stage isolation does not count as retirement. Streaming activity uses the existing numeric stream-byte counters; when a backend reports usage only at completion, no live token estimates are invented. The launcher supports IPv4 and IPv6 loopback and skips auto-launch for a non-loopback listener.

The shared backend boundary passively captures standard usage, native prompt-progress/timing counters where returned, and reuses an already-qualified exact rendered-input measurement if the existing Dynamic Reasoning path produced one for that exact dispatch. No new inference, tokenizer request, forced prefill, cache invalidation, polling of the model server, credentials or model-visible text are introduced. On monitor-enabled, observed primary llama.cpp streaming requests, Jack requests optional `return_progress: true` and `timings_per_token: true` counters. An explicit HTTP 400 rejection of either named field removes only the rejected option and remembers that rejection for the backend instance; unrelated failures remain failures. This negotiation is not used for qualified Dynamic Reasoning payloads, auxiliary routes, non-streaming requests, other backend profiles, or when the monitor is disabled. Intermediate progress/timing sample publication is limited to approximately one update every 350 ms, with the first observations and terminal usage retained. Reported prefill progress, cached input and generated-token counts are logical counters, not retained KV occupancy. Jack does not poll `/slots`. Live qualification of this integration on llama.cpp remains pending. The generic OpenAI-compatible interface does not provide a universal live retained-occupancy counter. The native occupancy adapter seam is present, but no production server-specific retained-occupancy adapter has yet been qualified in this revision. Servers that supply usage only at completion will continue to show current measurements as unavailable until reported. The GUI's Windows auto-launch remains unchanged; the authenticated status contract is available on all supported operating systems.

## 11. Current security configuration

The last formally frozen security-phase checkpoint is **Phase 8**. The current secured runtime additionally implements mandatory selected Runtime Code Integrity, Policy Integrity and Diagnostic Privacy. Phase 9A was research only. For present controls and qualification limits see `CURRENT_SECURITY_STATUS.md`.

For exact current claims, checkpoint identities, validation results, and nonclaims, read:

`CURRENT_SECURITY_STATUS.md`

### 11.1 Canary protection — Phases 0–3

Static Canary policy is optional and is supplied at startup through `JACK_CANARY_POLICY_JSON`. An absent or blank policy preserves empty-policy behavior. Static startup policy accepts Tier A and Tier B patterns. Security Center session Canaries are configured before secured startup; see the current [operator guide](../docs/security/SECURITY_CENTER_GUIDE.md).

Example:

```powershell
$env:JACK_CANARY_POLICY_JSON='{"version":1,"patterns":[{"id":"operator.marker","tier":"B","value":"LONG_SECRET_MARKER"}]}'
```

Current static-policy constraints include schema version 1, a maximum of 128 patterns, a minimum static Canary value length of 8 characters and maximum of 16,385 characters. Quarantine is derived from the actual effective match thresholds unless an explicit administrator JSON resource ceiling is supplied; see [StreamingIRQ sensitivity](../docs/security/STREAMING_IRQ_SENSITIVITY.md). Explicit malformed policy is a startup configuration error rather than something Jack silently weakens.

A malformed non-DONE SSE `data:` frame is withheld and raises `StreamingIRQProtocolError`. This is ordinary protocol failure, not `HARD_INTERRUPT`; previously proven-safe held cognition is preserved.

### 11.2 Restricted Paths / Workspace Lock

Path policy is supplied at startup through `JACK_PATH_POLICY_JSON`. Jack snapshots that configuration into immutable runtime/lane policy. Model output, caller content, tool results, retries, and later environment changes do not redefine the active policy.

The JSON object uses exactly these three keys:

```json
{
  "version": 1,
  "workspace_root": "D:\\Projects\\Jack",
  "never_paths": [
    "D:\\Sensitive"
  ]
}
```

- `version` must be integer `1`.
- `workspace_root` must be an absolute Windows path string or `null`.
- `never_paths` must be a list of path strings.
- user-supplied `never_paths` are cumulative with Jack's host-derived default NEVER roots;
- `workspace_root: null` disables Workspace Lock but does not disable NEVER protection;
- if `JACK_PATH_POLICY_JSON` is absent or blank, Jack creates no Workspace Lock and adds no user NEVER paths; host-derived defaults remain active;
- malformed JSON, unsupported schema versions, missing/extra keys, and invalid field types are startup errors.

Workspace Lock example:

```powershell
$env:JACK_PATH_POLICY_JSON='{"version":1,"workspace_root":"D:\\Projects\\Jack","never_paths":["D:\\Sensitive"]}'
.\start.bat
```

No Workspace Lock plus one additional NEVER path:

```powershell
$env:JACK_PATH_POLICY_JSON='{"version":1,"workspace_root":null,"never_paths":["D:\\Sensitive"]}'
.\start.bat
```

Set the environment value before starting the Jack runtime or lane. Restart the runtime to change active path policy.

Restricted Paths / Workspace Lock authorizes represented filesystem targets Jack can deterministically observe. It does not claim final-object or descriptor-level confinement across symlinks, junctions, reparse points, mounts, or hard-link relationships.

### 11.3 Deterministic Consequence Gate

Consequence Gate is automatic Kernel-owned runtime behavior. It does not require a separate user configuration variable.

The Gate consumes typed facts produced by the subsystems that actually own them and selects a deterministic `SecurityOutcome` plus containment scope. It does not infer arbitrary shell/filesystem semantics and does not turn observability into authority.

Its governing rule is minimum justified containment: deny or interrupt only the boundary required to preserve the violated invariant while preserving independently valid cognition and state.

### 11.4 Authority & Security Ledger

Authority & Security Ledger is also Kernel-owned runtime behavior. It adds a process-local Authority & Security Ledger for a deliberately closed set of established decisions/events:

- represented-path decisions;
- executor runtime/lane admission decisions;
- exact Canary matches;
- exact reserved-evidence-namespace blocks.

The ledger does not become the source of those facts. It does not record Pi lifecycle in Phase 6, does not promote persisted historical state into new process authority, and does not turn durable forensic projection into active authority.

For full Authority & Security Ledger semantics and validation evidence, read:

- `docs/security/SECURITY_LAYER_PHASE6_VALIDATED_2026-10-02.md`
- `Documentation/Security/GOVERNING_DOCUMENT_SECURITY_AMENDMENT_PHASE_6_2026-10-02.md`

## 12. Documentation authority

Current user-facing documentation:

- `README.md` — project front door and architecture map.
- `GETTING_STARTED.md` — installation and operation.
- [Current Security Status](../CURRENT_SECURITY_STATUS.md) — current implemented controls and scoped qualification evidence.
- [Original plain-English guide](Historical-Build-Record/00_Jack_Kernel_Plain_English_Master_Guide_v0.1.1.docx) — historical reference, not current operating instructions.

Active orchestration documentation:

- `Documentation/Orchestration/ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md` — canonical protocol, lifecycle, authority, and supervisor compatibility contract.
- `Documentation/Orchestration/ORCHESTRATOR_INSTRUCTIONS.md` — canonical supervisory-agent operating instructions.

Historical evidence:

- `Documentation/Historical-Build-Record/` — dated demonstrations, superseded root checkpoint summaries, and build evidence.
- `Documentation/Orchestration/Historical/` — orchestration acceptance history.
- `docs/security/` — detailed immutable security phase checkpoint records.

Historical statements remain preserved as evidence of what was true at their checkpoint. They must not be substituted for current-state documentation when determining present behavior.

## POSIX source entrypoint (scoped portability qualification)

Use a repository-local virtual environment from the repository root, rather
than invoking the unsecured test server:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -c constraints.txt
.venv/bin/python -m pip install -r requirements-test.txt -c constraints.txt
.venv/bin/python -m pytest -q tests/test_native_path_portability.py
.venv/bin/python jack_secure_entrypoint.py
```

Headless source launch uses `.venv/bin/python jack_secure_entrypoint.py --serve`
with the intended startup environment configured explicitly. The same mandatory
security initializer is used. Native-path CI covers Linux, macOS and Windows;
that result does not establish complete live POSIX serving qualification.
Packaged/frozen executable support is not claimed: the secured source entrypoint
requires measurable source and the supported interpreter-based child launch.
