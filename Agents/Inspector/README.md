# Inspector

Inspector is an Agentic-derived agent with read-only local file authority. It answers the user directly using existing Agentic cognition and context management. It must not create, modify, overwrite, rename, move or delete local user files. This is not a prohibition on authorized interaction: web navigation, form input, remote MCP operations, goals and session planning retain ordinary Jack security and consent policy. Indirect local file mutation remains prohibited.

| Profile | Stage 1 | Stage 2 |
| --- | --- | --- |
| Flash | Thinking off; inspection tools | Host commit |
| Balanced (default) | Thinking on; inspection tools | Thinking off, tools off |
| Thorough | Thinking on; inspection tools | Thinking on, tools off |

Select **3 — Agents → 9 — Inspector**, then a profile. The server uses `JACK_REASONING_LEVEL=inspector` and `JACK_AGENTIC_PROFILE=flash|balanced|thorough`. Translated and Coder are not Inspector profiles.

Inspector removes known native local mutation and general execution tools from the advertised catalog. The remaining native definitions pass through unchanged. The same restriction is checked before tool release and cooperating executor admission. The model is directed to use tools for read-only actions and not change the local machine.

| Harness | Examples retained | Examples withheld |
| --- | --- | --- |
| Pi | read, ls, find, grep | write, edit, bash |
| Codex | view_image, web and MCP resources | exec_command, write_stdin, apply_patch, execution subagents |
| OpenCode | read, glob, grep, webfetch, websearch | bash, edit, write, execute, task |
| Jan CLI | read, ls, find, grep, web_search, web_fetch, skill_list, skill_read, memory view/search | shell, write, edit, skill_write, memory mutation |
| Jan Desktop | shared native inspection tools and screenshot | shared local mutation and execution tools |

Web, MCP and unfamiliar capabilities retain ordinary Jack policy. Jan's mixed memory tool retains its native definition, with view/search permitted and mutation operations withheld. No tool is synthesized. The restriction applies to known local mutation and execution capabilities, including registered local mutation contracts, not an exhaustive allowlist of inspection schemas.

### Native capability coverage

Inspector should be able to read files, enumerate directories, discover paths and search contents where the installed harness supports these operations. Preserve actual native schemas; the table is not an authority allowlist.

- Pi: the session-local Jack provider activates registered built-in read/ls/find/grep for Inspector, using authenticated runtime identity and positive tool origin. Jack still withholds general execution and mutation. Refresh stale installed provider extensions explicitly.
- OpenCode: native read may enumerate directories; glob and grep provide discovery/search. Verify installed schemas, permissions and execution identity. Do not replace its native read tool with Pi semantics.
- Codex: the managed Inspector launcher now requests the native read-only sandbox and approval policy never using session-local overrides, preserving web/MCP and normal user configuration. This is requested configuration, not verified effective confinement. Native dedicated inspection tools, if present, remain preferred. The current scoped Responses connection is not a qualified executor-side adapter, so exec_command remains withheld pending positive installed-version qualification of confinement, escalation rejection and existing Jack path/credential protections. Do not infer authority from caller environment text, command spelling, or a requested sandbox setting. A genuine registered inspection adapter remains a fallback if native confinement cannot meet the contract.
- Odysseus: qualify the installed native filesystem inspection catalog and the exact operation contracts of mixed-purpose browser, notes, tasks, and other tools before declaring support. Do not assume that every release has the same tool names or that a read-only label enforces authority.
- Preserve existing goal/planning, clarification, web and MCP capabilities within their applicable host authority. A connector namespace or model-provided annotation is not a grant of local mutation authority.

A reported EISDIR during Inspector file-read recovery now triggers immediate guidance based on the current projected catalog. This is an operational error, not a security denial. No tools are synthesized, no new execution permission is granted, and existing recovery ceilings remain unchanged. Exhausted handoffs receive the same capability guidance when applicable.

A prohibited proposal is rejected before execution, with corrective read-only guidance in the existing same-stage recovery mechanism. Authorized siblings and completed work are preserved. Existing bounded recovery and hard security interruption remain unchanged.

These are source-reviewed capability examples, not live qualification of every installed harness. OpenCode and Jan connection integration remains outstanding. Unknown and external tools can have effects outside the native tool filter; Inspector is not a universal OS sandbox.

The boundary governs calls released by Jack, not independent harness or OS behavior. Existing path, credential, evidence, code and policy integrity controls remain in force. Internal kernel memory and forensic bookkeeping are permitted. A mode change takes effect through a new server startup; pending call authority is runtime/lane-bound.

**Status:** experimental implementation; deterministic, live and performance qualification required before release.

### Codex native sandbox evidence

Run from the Jack repository in the configured Python environment:

```powershell
python -m Codex.qualify_inspector_sandbox --output "$env:USERPROFILE\Desktop\InspectorSandboxEvidence"
```

Choose a new directory under an existing private parent the sandbox can traverse. This does not need a running Jack server or model. It runs fixed host-authored read/list/search and create/overwrite/rename/delete operations only on disposable fixtures through stock app-server command/exec, requesting readOnly and no shell networking. Windows uses an isolated unelevated sandbox configuration. A positive read marker and explicit permission-denied markers plus independent unchanged fixture checks are required. RPC failure or inaccessible fixtures are inconclusive, not successful denial. The result is specific to that installed Codex build and standalone sandbox path, not proof of interactive TUI confinement or Jack executor authority. Existing Inspector tool restrictions remain in force.
