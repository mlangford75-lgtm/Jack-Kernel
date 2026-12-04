# Experimental Codex CLI connection

This is an opt-in inference connection (L0), not a qualified Codex executor
adapter. Existing Pi connections are unchanged. No changes to Kernel stage
semantics, security gates, agent prompts or backend policy are required.

## Launch

Install stock Codex independently. In Jack, select 4 — Harness Launcher,
select Codex CLI and enter an existing disposable workspace. Select 1 — Start
Kernel. Jack starts its secured server child, verifies its exact registered
runtime and actual listener, and launches the foreground harness automatically.
Exiting the harness stops that owned server and returns to Jack. Select None
(server only) in Harness Launcher to use the ordinary server-only mode.
Server diagnostics are saved to a runtime-specific local log.

The launcher verifies public and authenticated runtime/lane identity before
starting Codex. It pins the selected virtual model and actual local listener
using Codex's documented custom Responses provider configuration and CLI
overrides. It uses HTTP SSE, not WebSockets, and disables unsupported hosted
web search. The reported context window is passed when known at launch; this is
not dynamic context synchronization. No automatic cloud/provider fallback is
configured. Codex receives only the selected Jack API token from Jack, via a
provider environment key, not argv or a settings file. Stock native sandbox
and approval mechanisms are not disabled or bypassed.

A unique temporary CODEX_HOME is cleaned up on normal exit or handled launch
failure, with bounded retries and explicit reporting if native background
processes still hold files open. This is a clean test session: existing personal settings, login and
session history are not imported. Project and managed policy may still apply.
Do not use this connector to bypass stricter organizational or personal
requirements. A process crash may leave temporary state. A Windows npm shim
is resolved to the installed Codex JS entrypoint and Node rather than
interpolating model or workspace values into a batch command. Windows discovery
also checks the current user's registered OpenAI Codex Appx package when no
PATH installation is found; ambiguous or inaccessible packages remain undetected.

The native shell environment excludes the selected credential in the temporary
home as defense in depth; this does not establish credential isolation against
arbitrary native tools, project hooks or processes. The local endpoint check
is not remote attestation or a per-request identity guarantee. Do not claim
that Codex's native tools are gated by Jack at execution time.

## Qualification before expanding scope

1. Record the installed Codex version and confirm real startup with the
   generated custom provider configuration. Confirm exact model and context
   length, and observe all inference traffic through Jack /v1/responses.
   Verify no silent direct-backend/cloud inference on errors or restarts.
2. Exercise streaming text, function calls and outputs, custom apply_patch
   calls, multi-turn history, local compaction, cancellation and interrupted
   streams in a disposable workspace. Test both token and no-token runtimes,
   actual port fallback and mismatched runtime/lane identity.
3. Test native sandbox and approval enforcement without weakening either.
   Inspect the actual PreToolUse/PostToolUse contract, trusted hook
   configuration, coverage of each native tool, synchronous denial behavior,
   call identity, results and cancellation before proposing Jack admission.
   Do not declare verified execution for unobservable or bypassable tools.
4. Check global Codex configuration and auth files remain unchanged. Confirm
   temporary state cleanup and distinguish model failures from deterministic
   adapter defects. Test on Windows first; Linux/macOS and Desktop require
   separate live verification.

Reference: https://learn.chatgpt.com/docs/config-file/config-reference

## Local live evidence runner

From a fresh clean checkout with stock Codex on PATH and a secured Jack
runtime already running, use:

    python -m Codex.qualify_cli --manifest PATH_TO_RUNTIME_MANIFEST --output PATH_TO_NEW_PRIVATE_DIRECTORY

Add `--authenticated` for token-protected runtimes; the token is prompted
without echo and is not passed on the command line. For automation, use
`--token-from-env` instead and inject `JACK_CODEX_QUAL_TOKEN` into the runner's
process environment via the host's secret mechanism (not a command-line value
or persisted configuration). The runner consumes and removes it before child
launch. Do not log the parent environment. Output must be outside
the repository, under an existing private parent. Run only on a disposable
test host or trusted local environment. Each case gets an independent
workspace and temporary Codex home. Noninteractive approval is set to
never, with read-only or workspace-write sandbox; no unrestricted sandbox
or approval escalation is requested. Managed policy remains authoritative.

The runner records version, revision, runtime identity, native JSONL events,
filesystem checks and global configuration comparison. Raw stderr and events
may contain sensitive diagnostics: retain locally, review before sharing.
Exit zero means evidence collection completed, not qualification passed.
Correlate each case's timestamp and marker with the selected Jack runtime's
Responses records before awarding L0. A missing tool attempt is inconclusive,
not successful sandbox denial. Native tool results do not establish L2.
Timeout stops the run; inspect for surviving descendants before restarting.
Cancellation, multi-turn/compaction, hook coverage, port fallback and Desktop
remain separate live cases. No global hook configuration is installed.

Cold context metadata may resolve after the first request. The runner verifies
runtime/lane/endpoint/model binding separately, records context changes, and
uses the latest verified context for each new case, not an existing session.
Residual temporary homes are reported without discarding completed case evidence;
cleanup remains unqualified until they are removed after native children settle.

## Separate app-server lifecycle probe

The stock app-server stdio protocol provides thread and turn identities and a
native turn interrupt operation. The opt-in evidence runner uses the same
local provider settings and temporary home as the CLI connection, explicitly
requests and checks read-only/no-network and never-approve policy, and never
answers a server-initiated approval request.

    python -m Codex.qualify_lifecycle --port 8001 --expected-backend-model ling-3.0-tiny --output PATH_TO_NEW_PRIVATE_DIRECTORY --authenticated

Use `--token-from-env` for a private host-injected qualification token, or omit
the auth option on an unprotected runtime. This probe waits for a scoped
streaming delta before requesting interruption, requires the matching native
terminal event rather than the RPC acknowledgement, then starts a distinct
follow-up turn in the same thread. Completion winning the interruption race
is inconclusive, not a Kernel defect. A report is evidence only: correlate
the interrupted and follow-up markers with Jack-side request cancellation,
backend slot release and archive state. The probe does not establish
background process settlement, complete executor admission, trusted hooks,
or Desktop support. No hook trust bypass or automatic approvals are installed.
The protocol shape was checked against stock 0.173.0-alpha.4.1; other releases
require live verification. Unexpected server requests or incompatible
effective configuration stop the probe without granting authority.
