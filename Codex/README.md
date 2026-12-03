# Experimental Codex CLI connection

This is an opt-in inference connection (L0), not a qualified Codex executor
adapter. Existing Pi connections are unchanged. No changes to Kernel stage
semantics, security gates, agent prompts or backend policy are required.

## Launch

Install stock Codex independently. Start a secured Jack runtime. Open a second
Jack launcher, select Agent Connections, select Codex CLI, choose the running
Jack runtime and an existing disposable workspace, then confirm.

The launcher verifies public and authenticated runtime/lane identity before
starting Codex. It pins the selected virtual model and actual local listener
using Codex's documented custom Responses provider configuration and CLI
overrides. It uses HTTP SSE, not WebSockets, and disables unsupported hosted
web search. The reported context window is passed when known at launch; this is
not dynamic context synchronization. No automatic cloud/provider fallback is
configured. Codex receives only the selected Jack API token from Jack, via a
provider environment key, not argv or a settings file. Stock native sandbox
and approval mechanisms are not disabled or bypassed.

A unique temporary CODEX_HOME is removed after normal exit or handled launch
failure. This is a clean test session: existing personal settings, login and
session history are not imported. Project and managed policy may still apply.
Do not use this connector to bypass stricter organizational or personal
requirements. A process crash may leave temporary state. A Windows npm shim
is resolved to the installed Codex JS entrypoint and Node rather than
interpolating model or workspace values into a batch command.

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
