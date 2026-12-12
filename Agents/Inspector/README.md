# Inspector

Inspector is an Agentic-derived read-only agent. It answers the user directly, using existing Agentic cognition and context management without granting model-initiated mutation or execution authority.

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
- Codex: native dedicated inspection tools, if present, are preferred. The current scoped Responses connection is not a qualified executor-side adapter. If the installed catalog only offers general execution for filesystem inspection, qualification of a genuine read-only inspection adapter is required; do not expose unrestricted exec_command or rely on command spelling. A session-local registered MCP inspection adapter is one possible route, not implemented or qualified here.
- Odysseus: qualify the installed native filesystem inspection catalog and the exact operation contracts of mixed-purpose browser, notes, tasks, and other tools before declaring support. Do not assume that every release has the same tool names or that a read-only label enforces authority.
- Preserve existing goal/planning, clarification, web and MCP capabilities within their applicable host authority. A connector namespace or model-provided annotation is not a grant of local mutation authority.

A reported EISDIR during Inspector file-read recovery now triggers immediate guidance based on the current projected catalog. This is an operational error, not a security denial. No tools are synthesized, no new execution permission is granted, and existing recovery ceilings remain unchanged. Exhausted handoffs receive the same capability guidance when applicable.

A prohibited proposal is rejected before execution, with corrective read-only guidance in the existing same-stage recovery mechanism. Authorized siblings and completed work are preserved. Existing bounded recovery and hard security interruption remain unchanged.

These are source-reviewed capability examples, not live qualification of every installed harness. OpenCode and Jan connection integration remains outstanding. Unknown and external tools can have effects outside the native tool filter; Inspector is not a universal OS sandbox.

The boundary governs calls released by Jack, not independent harness or OS behavior. Existing path, credential, evidence, code and policy integrity controls remain in force. Internal kernel memory and forensic bookkeeping are permitted. A mode change takes effect through a new server startup; pending call authority is runtime/lane-bound.

**Status:** experimental implementation; deterministic, live and performance qualification required before release.
