# Inspector

Inspector is an Agentic-derived read-only agent. It answers the user directly, using existing Agentic cognition and context management without granting model-initiated mutation or execution authority.

| Profile | Stage 1 | Stage 2 |
| --- | --- | --- |
| Flash | Thinking off; inspection tools | Host commit |
| Balanced (default) | Thinking on; inspection tools | Thinking off, tools off |
| Thorough | Thinking on; inspection tools | Thinking on, tools off |

Select **3 — Agents → 9 — Inspector**, then a profile. The server uses `JACK_REASONING_LEVEL=inspector` and `JACK_AGENTIC_PROFILE=flash|balanced|thorough`. Translated and Coder are not Inspector profiles.

Inspector projects the advertised tool catalog through existing native structured inspection contracts and exact startup-owned registered inspection capabilities. General shells, mutation tools, delegation and unknown capabilities are unavailable. Native Pi `read`, `ls`, `find`, and `grep` and Codex `view_image` must match their bounded argument surfaces. The native image path must be authorized under the existing path gate; explicit alternate executor environments are not supported. Other inspection capabilities require compatible startup-owned registered contracts. A shell-only harness is answer-only. A proposed forbidden call is withheld; eligible siblings remain subject to existing security checks.

## Capability boundary

Eligible capabilities are positively recognized structured inspection, such as file and directory reading, search, metadata retrieval, and image inspection. Merely naming a tool read-only does not grant authority. The catalog itself tells the model which native tool schemas are available.

Withhold all file or directory creation, modification, deletion, movement and copying; general shell, code, process and terminal control; software installation and configuration changes; database, repository and remote-resource mutation; external actions and delegation; mixed-purpose and unknown capabilities. Read-only operations through a general shell are not an exception. Generic MCP resource names do not establish the actual server's capability or scope.

## Supported native contracts and planned harness qualification

The registry recognizes source-reviewed capability schemas across all five target harnesses. It does not require harness source changes, does not synthesize missing tools, and does not authorize unrecognized names merely because a description says read-only.

| Harness | Native inspection candidates recognized by Inspector | Withheld or conditional |
| --- | --- | --- |
| Pi | read, ls, find, grep (camelCase flags) | write, edit, bash, execution/delegation |
| Codex | view_image with a local authorized path | shell, process control, patch, delegation, opaque MCP resources |
| OpenCode | read, glob, grep (include/caseSensitive), webfetch | shell, edit/write, execute, task, browser, websearch provider selection |
| Jan Agent CLI | read, ls, find, grep (ignore_case), web_search, web_fetch | shell, write/edit, mixed memory, skill writes, delegation; opaque skill-store scope |
| Jan Desktop agent | same shared native contracts where advertised | additionally screenshot rendering of HTML/SVG, which can execute page content |

These are source-reviewed contracts, not live qualification of the installed harnesses. The OpenCode glob directory contract is attached to Inspector's existing immutable path policy; the model sees the original native schema, not a renamed tool. All existing path and credential/Canary checks remain applicable. Native web retrieval accepts only the bounded advertised query or HTTP(S) URL arguments (no arbitrary methods, headers, body or embedded credentials). Network retrieval is not a guarantee of remote endpoint immutability or universal network containment. OpenCode websearch may select/change the user's provider when none is configured; Jan skill_list/skill_read resolve an opaque configured store rather than a represented path. They remain unavailable until their execution scope can be established. Jan's combined memory tool is withheld even for read operations; a mixed-purpose tool is not a read-only contract.

Jan's normal agent catalog may omit ls/find/grep in favor of shell. Inspector never substitutes a shell for an unavailable structured tool. Jan's separately advertised read-only search schemas are recognized when actually supplied.

Source contracts reviewed:
- [OpenCode read](https://github.com/anomalyco/opencode/blob/dev/packages/core/src/tool/plugin/read.ts), [grep](https://github.com/anomalyco/opencode/blob/dev/packages/core/src/tool/plugin/grep.ts), [glob](https://github.com/anomalyco/opencode/blob/dev/packages/core/src/tool/plugin/glob.ts), [webfetch](https://github.com/anomalyco/opencode/blob/dev/packages/core/src/tool/plugin/webfetch.ts), [websearch](https://github.com/anomalyco/opencode/blob/dev/packages/core/src/tool/plugin/websearch.ts).
- [Jan shared built-in tool schemas](https://github.com/janhq/jan/blob/main/src-tauri/plugins/tauri-plugin-agent-tools/src/tools/schema.rs) (blob 9d991aebabee8ad201050a1cdd08d4c4765be848), [native handlers](https://github.com/janhq/jan/blob/main/src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs), [web retrieval](https://github.com/janhq/jan/blob/main/src-tauri/plugins/tauri-plugin-agent-tools/src/tools/web.rs).

Live qualification remains required per connected harness and version; OpenCode and Jan do not need complete launcher integrations merely to establish these contracts.

The boundary governs calls released by Jack, not independent harness or OS behavior. Existing path, credential, evidence, code and policy integrity controls remain in force. Internal kernel memory and forensic bookkeeping are permitted. A mode change takes effect through a new server startup; pending call authority is runtime/lane-bound.

**Status:** experimental implementation; deterministic, live and performance qualification required before release.
