# Inspector

Inspector is an Agentic-derived agent with read-only local file authority. It answers the user directly using existing Agentic cognition and context management. It must not create, modify, overwrite, rename, move or delete local user files. This is not a prohibition on authorized interaction: web navigation, form input, remote MCP operations, goals and session planning retain ordinary Jack security and consent policy. Indirect local file mutation remains prohibited.

| Profile | Stage 1 | Stage 2 |
| --- | --- | --- |
| Flash | Thinking off; inspection tools | Host commit |
| Balanced (default) | Thinking on; inspection tools | Thinking off, tools off |
| Thorough | Thinking on; inspection tools | Thinking on, tools off |

Select **3 — Agents → 9 — Inspector**, then a profile. The server uses `JACK_REASONING_LEVEL=inspector` and `JACK_AGENTIC_PROFILE=flash|balanced|thorough`. Translated and Coder are not Inspector profiles.

Inspector removes known native local mutation and general execution tools from the advertised catalog. The remaining native definitions pass through unchanged. The same restriction is checked before tool release and cooperating executor admission. The universal host-authored Jack Kernel Message begins Inspector's tool-stage system instruction with `Jack Kernel Message: Read-Only Mode Enabled`, identifies the stage and bound filesystem policy, instructs the model to decline local mutations, and lists only tools available in the effective backend request. Concise trusted usage hints supplement native schemas; unfamiliar capabilities require positive host-owned contracts; advertised descriptions do not grant authority. It preserves permitted investigation, web, MCP and session interactions. Existing rejection guidance reinforces the same message.

| Harness | Examples retained | Examples withheld |
| --- | --- | --- |
| Pi | read, ls, find, grep | write, edit, bash |
| Codex | view_image, web and MCP resources | exec_command, write_stdin, apply_patch, execution subagents |
| OpenCode | read, glob, grep, webfetch, websearch | bash, edit, write, execute, task |
| Jan CLI | read, ls, find, grep, web_search, web_fetch, skill_list, skill_read, memory view/search | shell, write, edit, skill_write, memory mutation |
| Jan Desktop | shared native inspection tools and screenshot | shared local mutation and execution tools |

Supported native web/MCP retrieval and goal/clarification tools retain ordinary Jack policy. Custom research/inspection and mixed capabilities require registered host-owned contracts and matching advertised schemas. Jan's mixed memory tool retains its native definition, with view/search permitted and mutation operations withheld. Unknown effects are not released based on a name or namespace. No tool is synthesized.

### Native capability coverage

Inspector should be able to read files, enumerate directories, discover paths and search contents where the installed harness supports these operations. Preserve actual native schemas; the table is not an authority allowlist.

- Pi: the session-local Jack provider activates registered built-in read/ls/find/grep for Inspector, using authenticated runtime identity and positive tool origin. Jack still withholds general execution and mutation. Refresh stale installed provider extensions explicitly.
- OpenCode: native read may enumerate directories; glob and grep provide discovery/search. Verify installed schemas, permissions and execution identity. Do not replace its native read tool with Pi semantics.
- Codex: Inspector must operate independently of the user's native sandbox and approval mode. The managed launcher preserves both settings as well as web/MCP and normal user configuration. In a standalone native sandbox probe on Windows, Codex CLI 0.174.0-alpha.17 with requested readOnly/unelevated allowed deletion of a disposable fixture despite denying create, overwrite and rename. Native sandbox selection is therefore not sufficient authority for Inspector. Native dedicated inspection tools, if present, remain preferred. The current scoped Responses connection is not a qualified executor-side adapter; unrestricted exec_command and write_stdin remain withheld. Provide a genuine registered, Jack-controlled inspection capability with fixed non-mutating operations and existing path, credential and evidence enforcement, independent of native permission mode. Do not infer authority from caller environment text, command spelling, tool names or a requested sandbox setting. The managed local adapter below is an initial implementation, not yet qualified.
- Odysseus: qualify the installed native filesystem inspection catalog and the exact operation contracts of mixed-purpose browser, notes, tasks, and other tools before declaring support. Do not assume that every release has the same tool names or that a read-only label enforces authority.
- Preserve existing goal/planning, clarification, web and MCP capabilities within their applicable host authority. A connector namespace or model-provided annotation is not a grant of local mutation authority.

A reported EISDIR during Inspector file-read recovery now triggers immediate guidance based on the current projected catalog. This is an operational error, not a security denial. No tools are synthesized, no new execution permission is granted, and existing recovery ceilings remain unchanged. Exhausted handoffs receive the same capability guidance when applicable.

A prohibited proposal is rejected before execution, with corrective read-only guidance in the existing same-stage recovery mechanism. Authorized siblings and completed work are preserved. Existing bounded recovery and hard security interruption remain unchanged.

These are source-reviewed capability examples, not live qualification of every installed harness. OpenCode integration and installed Jan Desktop qualification remain outstanding. Unqualified capabilities are withheld by the shared selector; independent external executor behavior remains outside a represented call filter. Inspector is not a universal OS sandbox.

The boundary governs calls released by Jack, not independent harness or OS behavior. Existing path, credential, evidence, code and policy integrity controls remain in force. Internal kernel memory and forensic bookkeeping are permitted. A mode change takes effect through a new server startup; pending call authority is runtime/lane-bound.

**Status:** available on Main v0.5.0-dev.1. [Deterministic qualification](https://github.com/mlangford75-lgtm/Jack-Kernel/actions/runs/49667789245) passed on the exact versioned checkpoint, including [Inspector authority tests](https://github.com/mlangford75-lgtm/Jack-Kernel/blob/a0408d5af32524ea3ef1d85089563b69e54f3ee9/tests/test_inspector_authority.py). Installed-harness actual executor authority, negative mutations, web/MCP, lifecycle and performance qualification remain outstanding where applicable. The native sandbox investigation below is an operator report, not a reproducible published result. Dedicated Inspector roles exclude caller system/developer/Responses instructions; users specify tasks through user requests.

### Codex native sandbox evidence

Run from the Jack repository in the configured Python environment:

```powershell
python -m Codex.qualify_inspector_sandbox --output "$env:USERPROFILE\Desktop\InspectorSandboxEvidence"
```

Choose a new directory under an existing private parent the sandbox can traverse. This does not need a running Jack server or model. It runs fixed host-authored read/list/search and create/overwrite/rename/delete operations only on disposable fixtures through stock app-server command/exec, requesting readOnly and no shell networking. Windows uses an isolated unelevated sandbox configuration. A positive read marker and explicit permission-denied markers plus independent unchanged fixture checks are required. RPC failure or inaccessible fixtures are inconclusive, not successful denial. The result is specific to that installed Codex build and standalone sandbox path, not proof of interactive TUI confinement or Jack executor authority. Existing Inspector tool restrictions remain in force.

Inspector must never require the operator to select a particular native permission mode. Qualify the same Jack local-file restrictions and positive inspection capabilities under each supported native mode. The native sandbox evidence runner is diagnostic only; it neither grants execution authority nor changes interactive permissions. Retain all unrelated authorized interactive capabilities.

### Managed local inspection candidate (Codex and Pi)

A secured managed Inspector runtime registers a real session-local MCP server with Codex: list_directory, find_files (immediate directory glob), read_file (UTF-8 byte pages), search_file (literal text within a byte page), and file_metadata (object type, size, attributes and UTC timestamps, including creation time when available). These are fixed operations, not a command interpreter. Native permission and approval settings remain unchanged. The service accepts loopback requests under existing Kernel authentication and requires a unique outstanding released call and the existing guarded admission decision. Exact contracts are bound at startup into the measured path policy; opened-object identity is checked, aliases and hardlinked files are rejected, and directory enumeration uses an opened directory handle. The existing credential/Canary evidence release gate protects returned data. No standalone read authority is exposed. This initial candidate does not attest arbitrary native or third-party MCP effects; live Windows, installed Codex discovery, pending-call integration and portability qualification remain required. Other authorized web/MCP tools are unchanged; unrestricted exec_command and write_stdin remain withheld.

The Codex 0.174.0-alpha.17 live connection exposed four MCP tools in /mcp, but the backend catalog contained none. This candidate adds reversible Responses namespace translation only for directly advertised functions of the secured managed jack_inspector service (legacy prefixed and unprefixed namespace spelling). It keeps exact native namespace/name and call ID on egress and restores the canonical Jack tool identity on replay. Unsupported/deferred namespaces are not promoted into new authority. Fixed category/count diagnostics identify missing managed catalogs. Broader native namespace compatibility and native tool-search transport are separate work. Live wire qualification is still required.

Managed Pi keeps its genuine native read/ls/find/grep and registers only the missing `mcp__jack_inspector__file_metadata` through Jack's existing session-local provider extension. The launcher binds the same guarded service to the selected workspace for both managed harnesses. Pi discovers the exact path-only schema from the authenticated local service, activates it only for a verified managed Inspector runtime and routes calls through the same pending-call, path and evidence guards. This does not change upstream Pi or expose general shell execution. Live installed Pi qualification remains required. Metadata uses the same authenticated pending-call and path/evidence checks. It is collected from an opened read-only handle, with creation time reported as null when unsupported (never substitute POSIX change time). No general-purpose execution authority is added. The original four-tool live listing/reading qualification does not qualify this new operation; repeat live qualification on Windows and portable hosts.

### Flat-name MCP clients (Jan Desktop candidate)

Jan's published desktop MCP implementation preserves server-provided tool names. For such clients, use the qualified-name view of the same guarded inspection service at `/jack/inspector/qualified/mcp`. The original `/jack/inspector/mcp` endpoint remains unchanged for Codex and Pi. Both views use the same five operations, startup-bound contracts, pending-call authority, path admission, read-only handles, and evidence guards. Only the wire names differ. The qualified view lists the exact `mcp__jack_inspector__` identifiers; it rejects unqualified, double-prefixed, unknown and mutating names. It supplies the configured workspace as a directory-listing hint, not a grant of access. No additional local execution authority is available.

For an independent desktop client, set an explicit existing absolute workspace before starting the secured Jack server (server-only, Inspector mode). On Windows PowerShell:

```powershell
$env:JACK_INSPECTOR_LOCAL_WORKSPACE = (Resolve-Path "$env:USERPROFILE\Desktop\Workspace" -ErrorAction Stop).Path
.\start.bat
```

In Jan Settings > MCP Servers, add an HTTP (Streamable HTTP) server named `jack_inspector`, URL `http://127.0.0.1:8001/jack/inspector/qualified/mcp` (use Jack's actual bound port), and configure `Authorization: Bearer <existing Jack API key>` if Jack authentication is configured. Enter credentials only in Jan's header settings, not in a prompt or tool argument. Keep existing permission settings and other MCP servers. Enable the server and select the Jack model with tool calling enabled. If selective MCP routing omits the server, disable smart routing for the qualification run, then retest routing separately. Start a fresh conversation and inspect the explicitly selected workspace. No desktop settings are modified by Jack. Remove or disable this MCP connection when not using Inspector. A standalone server without an explicit workspace does not enable the local inspection service; other agent modes do not gain this capability.

The qualified endpoint is an implementation candidate, not installed-Jan evidence. Verify the real backend catalog contains exactly the five canonical local names alongside authorized native tools, successful local inspection, metadata retrieval, preserved tool results, and explicit mutation refusal; test the existing local access and credential boundaries independently. If the installed client rewrites tool names, inspect its actual wire before introducing any translation. Do not relax authorization to accommodate an incompatible client.
