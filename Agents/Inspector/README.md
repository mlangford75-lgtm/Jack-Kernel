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

Current qualification targets: Pi and Codex. OpenCode, Jan.ai CLI and Jan.ai Desktop are planned integrations; their inspection contracts must be established from actual native tool surfaces before qualification. No harness-specific speculative authority is granted.

The boundary governs calls released by Jack, not independent harness or OS behavior. Existing path, credential, evidence, code and policy integrity controls remain in force. Internal kernel memory and forensic bookkeeping are permitted. A mode change takes effect through a new server startup; pending call authority is runtime/lane-bound.

**Status:** experimental implementation; deterministic, live and performance qualification required before release.
