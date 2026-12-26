from __future__ import annotations

import asyncio
import contextlib
import contextvars
import json
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Any, AsyncIterator, Dict, List, Optional, Tuple

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse
from jack_tool_outcomes import reported_tool_outcome, UNKNOWN as TOOL_UNKNOWN, FAILED as TOOL_FAILED
from jack_evidence_guard import (
    public_security_failure, resolve_tool_fragment_index, native_reasoning_delta,
    merge_tool_argument_fragment, tool_argument_text,
    nonstream_client_lifetime,
)


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts: List[str] = []
        for item in value:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("type") in {"input_text", "output_text", "text"}:
                parts.append(str(item.get("text") or ""))
        return "\n".join(p for p in parts if p)
    if isinstance(value, dict):
        if "body" in value:
            return _text(value["body"])
        if "content" in value:
            return _text(value["content"])
        if "text" in value:
            return str(value.get("text") or "")
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def _message_content(value: Any) -> Any:
    if not isinstance(value, list):
        return _text(value)
    blocks: List[Dict[str, Any]] = []
    text_buf: List[str] = []
    for item in value:
        if not isinstance(item, dict):
            text_buf.append(_text(item))
            continue
        typ = str(item.get("type") or "")
        if typ in {"input_text", "output_text", "text"}:
            text_buf.append(str(item.get("text") or ""))
        elif typ in {"input_image", "image_url"}:
            image = item.get("image_url") or item.get("url")
            url = image.get("url") if isinstance(image, dict) else image
            if isinstance(url, str) and url:
                if text_buf:
                    blocks.append({"type": "text", "text": "".join(text_buf)})
                    text_buf = []
                image_url = {"url": url}
                detail = image.get("detail") if isinstance(image, dict) else item.get("detail")
                if isinstance(detail, str):
                    image_url["detail"] = detail
                blocks.append({"type": "image_url", "image_url": image_url})
    if text_buf:
        blocks.append({"type": "text", "text": "".join(text_buf)})
    if blocks and all(x.get("type") == "text" for x in blocks):
        return "".join(str(x.get("text") or "") for x in blocks)
    return blocks or ""


def _tool_output_content(value: Any) -> Any:
    """Keep supported image evidence and preserve text-only output semantics."""
    if isinstance(value, dict):
        for key in ("body", "content"):
            if key in value:
                return _tool_output_content(value[key])
    if isinstance(value, list):
        # Preserve safe siblings without guessing at opaque content or
        # reflecting its payload. Keep the established text-only join.
        parts = []
        for item in value:
            if isinstance(item, str):
                parts.append(item)
                continue
            if isinstance(item, dict):
                typ = item.get("type")
                if typ in ("input_text", "output_text", "text") and isinstance(item.get("text"), str):
                    parts.append(item)
                    continue
                if typ in ("input_image", "image_url"):
                    image = item.get("image_url") or item.get("url")
                    url = image.get("url") if isinstance(image, dict) else image
                    if isinstance(url, str) and url:
                        parts.append(item)
                        continue
            parts.append({"type": "text", "text":
                          "[Unsupported tool output part; source not interpreted.]"})
        projected = _message_content(parts)
        if isinstance(projected, list):
            return projected
        return _text(parts)
    return _text(value)


# Keep the managed Inspector identities unchanged. Other directly advertised
# function namespaces use reversible adapter identities, never implicit grants.
_INSPECTOR_NAMESPACES = frozenset({"mcp__jack_inspector", "jack_inspector"})
_INSPECTOR_OPERATIONS = frozenset({"list_directory", "find_files", "read_file", "search_file", "file_metadata"})
_INSPECTOR_PREFIX = "mcp__jack_inspector__"


def _inspector_namespace_alias(namespace: Any, name: Any) -> Optional[str]:
    if (isinstance(namespace, str) and namespace in _INSPECTOR_NAMESPACES
            and isinstance(name, str) and name in _INSPECTOR_OPERATIONS):
        return _INSPECTOR_PREFIX + name
    return None


# The same adapter identity travels with the kernel-owned tool catalog and
# is sealed by its existing continuation checkpoints. Never send the private
# field to the backend or accept it from public Chat Completions input.
_TOOL_IDENTITY_FIELD = "_jack_responses_tool_identity"
_SEARCH_RESTRICTIONS_FIELD = "_jack_responses_search_restrictions"
_PRIVATE_TOOL_FIELDS = frozenset({_TOOL_IDENTITY_FIELD, _SEARCH_RESTRICTIONS_FIELD})
_RESPONSE_TOOL_KINDS = contextvars.ContextVar("jack_responses_tool_kinds", default=None)
_NAMESPACE_KIND = "namespace_function:"
_CLIENT_SEARCH_KIND = "client_tool_search"
_CLIENT_SEARCH_NAME = "tool_search"


class _ResponseToolKinds(dict):
    """Request-local adapter identities and explicit direct-call restrictions."""

    def __init__(self, kinds, restricted=()):
        super().__init__(kinds)
        self.restricted = tuple(sorted(restricted))


def _bound_search_restrictions(tools: Any) -> set[str]:
    # Only a host-bound client-search schema carries the original restriction
    # snapshot. The authenticated continuation owns this catalog, not replay.
    return {
        name for tool in tools or [] if isinstance(tool, dict)
        and tool.get(_TOOL_IDENTITY_FIELD) == _CLIENT_SEARCH_KIND
        and isinstance(tool.get(_SEARCH_RESTRICTIONS_FIELD), (list, tuple))
        for name in tool[_SEARCH_RESTRICTIONS_FIELD] if isinstance(name, str)
    }


def _generic_namespace_identity(namespace: Any, name: Any) -> Optional[Tuple[str, str]]:
    from jack_path_policy import responses_namespace_tool_identity
    projected = responses_namespace_tool_identity(namespace, name)
    if projected is None:
        return None
    alias, identity = projected
    return alias, _NAMESPACE_KIND + identity


def _namespace_identity(namespace: Any, name: Any, *, managed_inspector: bool,
                        allow_generic_namespaces: bool = True) -> Optional[Tuple[str, str]]:
    if isinstance(namespace, str) and namespace in _INSPECTOR_NAMESPACES:
        alias = _inspector_namespace_alias(namespace, name) if managed_inspector else None
        return (alias, "namespace:" + namespace) if alias is not None else None
    return _generic_namespace_identity(namespace, name) if allow_generic_namespaces else None


def _is_namespace_kind(kind: Any) -> bool:
    return isinstance(kind, str) and kind.startswith(("namespace:", _NAMESPACE_KIND))


def bind_tool_catalog(tools: Any) -> Any:
    """Attach only adapter-owned identity; strip caller-supplied private data."""
    if not isinstance(tools, list):
        return tools
    kinds = _RESPONSE_TOOL_KINDS.get()
    if kinds is None and not any(isinstance(tool, dict) and _PRIVATE_TOOL_FIELDS.intersection(tool) for tool in tools):
        return tools
    out = []
    for tool in tools:
        if not isinstance(tool, dict):
            out.append(tool)
            continue
        clean = {key: value for key, value in tool.items() if key not in _PRIVATE_TOOL_FIELDS}
        fn = clean.get("function")
        name = fn.get("name") if isinstance(fn, dict) else None
        if kinds is not None and isinstance(name, str) and name in kinds:
            clean[_TOOL_IDENTITY_FIELD] = kinds[name]
            if kinds[name] == _CLIENT_SEARCH_KIND and getattr(kinds, "restricted", ()):
                clean[_SEARCH_RESTRICTIONS_FIELD] = list(kinds.restricted)
        out.append(clean)
    return out


def backend_tool_catalog(tools: Any) -> Any:
    """Remove adapter metadata before inference; schemas remain unchanged."""
    if not isinstance(tools, list):
        return tools
    if not any(isinstance(tool, dict) and _PRIVATE_TOOL_FIELDS.intersection(tool) for tool in tools):
        return tools
    return [{key: value for key, value in tool.items() if key not in _PRIVATE_TOOL_FIELDS}
            if isinstance(tool, dict) else tool for tool in tools]


def bound_client_search_available(tools: Any, *, projected: Any = None, choice: Any = None) -> bool:
    """Recognize the actual adapter-bound discovery contract, not a tool name.

    A same-named ordinary function is not the native search operation.  When
    the backend projection is supplied, require the exact schema to survive it.
    Do not suggest a different call under forced or tools-off selection.
    """
    if choice not in (None, "auto") or not isinstance(tools, list):
        return False
    matches = [tool for tool in tools if isinstance(tool, dict)
               and isinstance(tool.get("function"), dict)
               and tool["function"].get("name") == _CLIENT_SEARCH_NAME]
    if len(matches) != 1 or matches[0].get(_TOOL_IDENTITY_FIELD) != _CLIENT_SEARCH_KIND:
        return False
    if projected is None:
        return True
    if not isinstance(projected, list):
        return False
    visible = [tool for tool in projected if isinstance(tool, dict)
               and isinstance(tool.get("function"), dict)
               and tool["function"].get("name") == _CLIENT_SEARCH_NAME]
    return len(visible) == 1 and visible[0] == backend_tool_catalog(matches)[0]


def restore_tool_catalog(tools: Any) -> None:
    """Restore exact response identities only from an authenticated checkpoint."""
    kinds = _RESPONSE_TOOL_KINDS.get()
    if kinds is None:
        return
    restored = {}
    for tool in tools or []:
        if not isinstance(tool, dict) or not isinstance(tool.get("function"), dict):
            continue
        name = tool["function"].get("name")
        if not isinstance(name, str):
            continue
        kind = tool.get(_TOOL_IDENTITY_FIELD)
        if isinstance(kind, str):
            restored[name] = kind
        elif name in kinds and not kinds[name].startswith(_NAMESPACE_KIND):
            # Existing pre-upgrade checkpoints retain their prior mapping.
            restored[name] = kinds[name]
        else:
            restored[name] = "function"
    kinds.clear()
    kinds.update(restored)
    if isinstance(kinds, _ResponseToolKinds):
        kinds.restricted = tuple(sorted(_bound_search_restrictions(tools)))


def _direct_caller_allowed(tool: Dict[str, Any]) -> bool:
    """The Responses adapter can dispatch only direct calls, not hosted programs."""
    callers = tool.get("allowed_callers")
    return callers is None or (isinstance(callers, list) and "direct" in callers)


def _restricted_direct_names(value: Any, *, managed_inspector: bool,
                             allow_generic_namespaces: bool) -> set[str]:
    """Current explicit restrictions outrank replayed discovery definitions."""
    restricted: set[str] = set()
    if not isinstance(value, list):
        return restricted
    for tool in value:
        if not isinstance(tool, dict):
            continue
        typ, name = tool.get("type"), tool.get("name")
        if typ in ("function", "custom") and isinstance(name, str):
            if not _direct_caller_allowed(tool):
                restricted.add(name)
        elif typ == "namespace" and isinstance(tool.get("tools"), list):
            for member in tool["tools"]:
                if (not isinstance(member, dict) or member.get("type") != "function"
                        or (_direct_caller_allowed(tool) and _direct_caller_allowed(member))):
                    continue
                identity = _namespace_identity(name, member.get("name"),
                    managed_inspector=managed_inspector,
                    allow_generic_namespaces=allow_generic_namespaces)
                if identity is not None:
                    restricted.add(identity[0])
    return restricted


def _tools(
    value: Any, *, workspace_locked: bool = False,
    managed_inspector: bool = False, diagnostics: Optional[Dict[str, int]] = None,
    allow_generic_namespaces: bool = True,
    allow_client_tool_search: bool = True,
) -> Tuple[List[Dict[str, Any]], Dict[str, str]]:
    if not isinstance(value, list):
        return [], {}
    out: List[Dict[str, Any]] = []
    kinds: Dict[str, str] = {}
    restricted = _restricted_direct_names(value, managed_inspector=managed_inspector,
                                          allow_generic_namespaces=allow_generic_namespaces)
    native_search = allow_client_tool_search and any(
        isinstance(tool, dict) and tool.get("type") == "tool_search"
        and tool.get("execution") == "client" and isinstance(tool.get("parameters"), dict)
        and _direct_caller_allowed(tool)
        for tool in value)
    for tool in value:
        if not isinstance(tool, dict):
            continue
        typ, name = str(tool.get("type") or ""), str(tool.get("name") or "")
        if typ == "tool_search":
            if (native_search and tool.get("execution") == "client"
                    and isinstance(tool.get("parameters"), dict) and _direct_caller_allowed(tool)):
                if _CLIENT_SEARCH_NAME in kinds:
                    raise HTTPException(status_code=400, detail="Ambiguous Responses tool search identity")
                out.append({"type": "function", "function": {
                    "name": _CLIENT_SEARCH_NAME,
                    "description": str(tool.get("description") or
                                       "Search the client's deferred tools; use returned tools when needed."),
                    "parameters": tool["parameters"],
                }})
                kinds[_CLIENT_SEARCH_NAME] = _CLIENT_SEARCH_KIND
            elif diagnostics is not None:
                diagnostics["tool_search_unsupported"] = diagnostics.get("tool_search_unsupported", 0) + 1
            continue
        if typ in ("function", "custom") and (name in restricted or not _direct_caller_allowed(tool)):
            if diagnostics is not None:
                diagnostics["direct_caller_restricted"] = diagnostics.get("direct_caller_restricted", 0) + 1
            continue
        if native_search and typ in ("function", "custom") and tool.get("defer_loading") is True:
            continue
        if native_search and name == _CLIENT_SEARCH_NAME:
            raise HTTPException(status_code=400, detail="Ambiguous Responses tool search identity")
        if typ == "namespace":
            members = tool.get("tools")
            omitted = not isinstance(members, list) or not members or tool.get("defer_loading") is True
            if isinstance(members, list) and tool.get("defer_loading") is not True:
                for member in members:
                    if not isinstance(member, dict) or member.get("type") != "function":
                        omitted = True
                        continue
                    identity = _namespace_identity(
                        name, member.get("name"), managed_inspector=managed_inspector,
                        allow_generic_namespaces=allow_generic_namespaces)
                    params = member.get("parameters")
                    if identity is None or not isinstance(params, dict) or member.get("defer_loading") is True:
                        omitted = True
                        continue
                    alias, kind = identity
                    if alias in restricted:
                        if diagnostics is not None:
                            diagnostics["direct_caller_restricted"] = diagnostics.get("direct_caller_restricted", 0) + 1
                        continue
                    if alias in kinds:
                        detail = ("Ambiguous Inspector tool identity" if alias.startswith(_INSPECTOR_PREFIX)
                                  else "Ambiguous Responses namespace tool identity")
                        raise HTTPException(status_code=400, detail=detail)
                    out.append({"type": "function", "function": {
                        "name": alias, "description": str(member.get("description") or ""),
                        "parameters": params,
                    }})
                    kinds[alias] = kind
            if omitted and diagnostics is not None:
                diagnostics["namespace_definitions"] = diagnostics.get("namespace_definitions", 0) + 1
            continue
        if name in kinds and _is_namespace_kind(kinds[name]):
            detail = ("Ambiguous Inspector tool identity" if name.startswith(_INSPECTOR_PREFIX)
                      else "Ambiguous Responses namespace tool identity")
            raise HTTPException(status_code=400, detail=detail)
        description = str(tool.get("description") or "")
        # Operational assistance is descriptive only, never execution authority.
        # Do not infer a shell from Jack's host or invent native tools.
        parameters = tool.get("parameters")
        properties = parameters.get("properties") if isinstance(parameters, dict) else None
        native_shell = (
            typ == "function" and name == "exec_command"
            and isinstance(properties, dict)
            and all(isinstance(properties.get(field), dict)
                    and properties[field].get("type") == "string"
                    for field in ("cmd", "shell", "workdir"))
        )
        native_patch = typ == "custom" and name == "apply_patch"
        if native_shell:
            description += (
                "\nJack operational assistance: Prefer advertised structured Read, Write "
                "and Edit tools for ordinary file operations when they actually satisfy "
                "the task. Use command execution for builds, tests and other operations "
                "that need it. Use the actual executor's supported shell syntax; "
                "do not assume Bash or PowerShell is available."
            )
        elif native_patch:
            description += (
                "\nJack operational assistance: for new text files, prefer the native Add File "
                "operation when its patch semantics fit, rather than shell redirection. "
                "If the native patch reports a context mismatch, "
                "inspect the current target region and correct the context without regenerating "
                "unrelated content. After two consecutive similar failures, reconsider the "
                "method; use a corrected patch or another advertised authorized editing method "
                "for the same intended change. Check existing effects before retrying, "
                "preserve completed edits, and never bypass a denied target."
            )
        # Workspace Lock guidance remains conditional on the bound host policy.
        # No changes to schemas, tool availability, payloads or admission.
        if workspace_locked:
            if native_shell:
                description += (
                    "\nJack Workspace Lock compatibility: for filesystem commands, "
                    "provide the actual intended supported shell explicitly when known "
                    "(for example powershell or bash). For relative filesystem operands, "
                    "provide a known authorized absolute workdir; never guess either value. "
                    "A known authorized absolute file operand may avoid dependence on cwd. "
                    "Preserve the intended command. Do not seek alternate access to denied targets."
                )
            elif native_patch:
                description += (
                    "\nJack Workspace Lock compatibility: relative file directives require "
                    "a verified executor base. When the native tool supports absolute paths, "
                    "use known authorized absolute paths in Add File, Update File, Delete File "
                    "and Move to directives, not in source/context lines. Preserve patch text "
                    "apart from the intended path correction. If the native patch contract cannot "
                    "establish the destination, use another advertised authorized editing method "
                    "for the same intended in-workspace file, or report the blocker. "
                    "Never retry or bypass a positively denied target."
                )
        if typ == "function" and name:
            out.append({"type": "function", "function": {
                "name": name,
                "description": description,
                "parameters": tool.get("parameters") if isinstance(tool.get("parameters"), dict) else {"type": "object", "properties": {}},
            }})
            kinds[name] = "function"
        elif typ == "custom" and name:
            # Chat Completions has no freeform tool. Use a one-string surrogate and
            # convert the resulting call back to Responses custom_tool_call.
            out.append({"type": "function", "function": {
                "name": name,
                "description": description,
                "parameters": {"type": "object", "properties": {"input": {"type": "string"}}, "required": ["input"], "additionalProperties": False},
            }})
            kinds[name] = "custom"
        # Provider-hosted tools (web_search/file_search/etc.) are intentionally not
        # invented at this compatibility boundary. Codex client tools are function/custom.
    return out, kinds


def canonical_client_search_arguments(name: Any, raw: Any) -> Any:
    """The native search wire uses a JSON object, not argument source text.

    Canonicalize only this explicitly bound non-executing discovery contract
    before checkpointing so a client replay can corroborate the same query
    across interruption/restart. Ordinary executable arguments stay verbatim.
    """
    kinds = _RESPONSE_TOOL_KINDS.get()
    if name != _CLIENT_SEARCH_NAME or not kinds or kinds.get(name) != _CLIENT_SEARCH_KIND:
        return raw
    try:
        parsed = json.loads(raw) if isinstance(raw, str) else raw
        if isinstance(parsed, dict):
            return json.dumps(parsed, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    except (ValueError, TypeError, RecursionError):
        pass
    return raw


def _reported_response_tool_outcome(item: Dict[str, Any]) -> str:
    """Transport completion is not a report of executor success."""
    fields = ("is_error", "isError", "success", "tool_outcome",
              "error", "exit_code", "exitCode", "details")
    return reported_tool_outcome({key: item[key] for key in fields if key in item})


def _search_result_content(item: Dict[str, Any]) -> str:
    # Preserve the client's exact returned definitions in accepted tool evidence.
    return json.dumps({key: item.get(key) for key in ("type", "execution", "status", "tools")},
                      ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _search_result_definitions(content: Any) -> list:
    if not isinstance(content, str):
        return []
    try:
        item = json.loads(content)
    except (ValueError, TypeError, RecursionError):
        return []
    if (not isinstance(item, dict) or item.get("type") != "tool_search_output"
            or item.get("execution") != "client" or item.get("status") != "completed"
            or not isinstance(item.get("tools"), list)):
        return []
    return item["tools"]


def _discovered_tool_projections(definitions: list, *, managed_inspector: bool = False,
                                 allow_generic_namespaces: bool = True,
                                 include_custom: bool = False):
    """Normalize explicit callable definitions using the same discovery contract."""
    def direct_function(tool):
        return (tool.get("type") == "function"
                and isinstance(tool.get("name"), str) and bool(tool["name"])
                and isinstance(tool.get("parameters"), dict)
                and _direct_caller_allowed(tool))

    for raw in definitions:
        if not isinstance(raw, dict) or not _direct_caller_allowed(raw):
            continue
        if raw.get("type") == "namespace":
            members = raw.get("tools")
            if not isinstance(members, list):
                continue
            # Project independently so one malformed or ambiguous member does
            # not discard the valid siblings in the same search output.
            candidates = [{**raw, "defer_loading": False,
                           "tools": [{**member, "defer_loading": False}]}
                          for member in members if isinstance(member, dict) and direct_function(member)]
        elif direct_function(raw) or (include_custom and raw.get("type") == "custom"
                                     and isinstance(raw.get("name"), str) and raw["name"]):
            candidates = [{**raw, "defer_loading": False}]
        else:
            continue
        for candidate in candidates:
            projected, identities = _tools(
                [candidate], managed_inspector=managed_inspector,
                allow_generic_namespaces=allow_generic_namespaces, allow_client_tool_search=False)
            for tool in projected:
                yield tool, identities[tool["function"]["name"]]


def _load_discovered_tools(tools: list, kinds: Dict[str, str], definitions: list,
                           *, managed_inspector: bool = False,
                           allow_generic_namespaces: bool = True,
                           restricted: Optional[set[str]] = None,
                           current_definitions: Optional[Dict[str, list]] = None,
                           diagnostics: Optional[Dict[str, int]] = None) -> None:
    """Load only explicit client-returned callable definitions, never a new grant.

    A returned defer_loading flag marks the origin, not a request to defer again.
    Keep already owned identities and schemas immutable, including collisions.
    Current explicit definitions on a fresh request outrank stale replay.
    The ordinary stage and path authority checks still govern every invocation.
    """
    _admit_discovered_projections(
        tools, kinds, _discovered_tool_projections(
            definitions, managed_inspector=managed_inspector,
            allow_generic_namespaces=allow_generic_namespaces),
        restricted=restricted, current_definitions=current_definitions, diagnostics=diagnostics)


def _admit_discovered_projections(tools, kinds, projections, *, restricted=None,
                                 current_definitions=None, diagnostics=None):
    for tool, identity in projections:
        name = tool["function"]["name"]
        if name in kinds or name == _CLIENT_SEARCH_NAME or (restricted and name in restricted):
            continue
        current = (current_definitions or {}).get(name, [])
        if current and any((tool, identity) != definition for definition in current):
            # Do not activate a historical version against a changed or
            # ambiguous current declaration. Native search stays available;
            # never substitute a never-discovered schema or rewrite evidence.
            if diagnostics is not None:
                diagnostics["stale_discovery_definition"] = diagnostics.get("stale_discovery_definition", 0) + 1
            continue
        tools.append(tool)
        kinds[name] = identity


def project_search_results_for_backend(messages: list, tools: Any, surface: dict) -> list:
    """Describe actual callable aliases and avoid duplicating their wire schemas.

    This is a model-facing view only. Accepted evidence, checkpoints and the
    caller transcript retain the full result. Unavailable, changed, ambiguous
    or unsupported definitions keep their original representation.
    """
    visible = surface.get("tools")
    if (not isinstance(visible, list)
            or not bound_client_search_available(tools, projected=visible, choice=surface.get("tool_choice"))):
        return messages
    exposed = {}
    for tool in visible:
        fn = tool.get("function") if isinstance(tool, dict) else None
        if isinstance(fn, dict) and isinstance(fn.get("name"), str):
            exposed.setdefault(fn["name"], []).append(tool)
    owned = {}
    for tool in tools:
        fn = tool.get("function") if isinstance(tool, dict) else None
        if isinstance(fn, dict) and isinstance(fn.get("name"), str):
            owned.setdefault(fn["name"], []).append(tool)

    def compact(raw, definition):
        if "jack_callable_name" in raw or "jack_schema" in raw:
            return raw
        candidates, kinds = [], {}
        _load_discovered_tools(candidates, kinds, [definition])
        if len(candidates) != 1:
            return raw
        candidate = candidates[0]
        fn = candidate["function"]
        name = fn["name"]
        bound = owned.get(name, [])
        if (len(bound) != 1 or bound[0].get(_TOOL_IDENTITY_FIELD) != kinds[name]
                or backend_tool_catalog(bound) != [candidate]
                or exposed.get(name) != [candidate]):
            return raw
        view = {**raw, "jack_callable_name": name, "jack_schema": "Use the advertised callable schema."}
        if raw.get("parameters") == fn.get("parameters"):
            view.pop("parameters", None)
        if raw.get("description") == fn.get("description"):
            view.pop("description", None)
        return view

    # A search-shaped result from an ordinary tool is not discovery evidence.
    pending = set()
    out = []
    for message in messages:
        if not isinstance(message, dict):
            out.append(message)
            continue
        if message.get("role") == "assistant":
            for call in message.get("tool_calls") or []:
                fn = call.get("function") if isinstance(call, dict) else None
                if (isinstance(fn, dict) and fn.get("name") == _CLIENT_SEARCH_NAME
                        and isinstance(call.get("id"), str) and call["id"]):
                    pending.add(call["id"])
        call_id = message.get("tool_call_id")
        if (message.get("role") == "tool" and isinstance(call_id, str)
                and call_id in pending):
            pending.remove(call_id)
            original = _search_result_definitions(message.get("content"))
            if original:
                definitions = []
                for raw in original:
                    if not isinstance(raw, dict):
                        definitions.append(raw)
                    elif raw.get("type") == "namespace" and isinstance(raw.get("tools"), list):
                        members = [compact(member, {**raw, "tools": [member]})
                                   if isinstance(member, dict) else member for member in raw["tools"]]
                        definitions.append({**raw, "tools": members})
                    else:
                        definitions.append(compact(raw, raw))
                if definitions != original:
                    result = json.loads(message["content"])
                    result["tools"] = definitions
                    message = {**message, "content": json.dumps(
                        result, ensure_ascii=False, sort_keys=True, separators=(",", ":"))}
        out.append(message)
    return out


def _replayed_search_batches(body: Dict[str, Any]):
    """Correlate client search evidence, grouping overlapping searches.

    The order of overlapping responses does not establish schema freshness.
    Only a later independent search can supersede an earlier observation.
    """
    definitions = []
    pending = set()
    for item in body.get("input") if isinstance(body.get("input"), list) else []:
        if not isinstance(item, dict):
            continue
        call_id = item.get("call_id")
        if not isinstance(call_id, str) or not call_id:
            continue
        if (item.get("type") == "tool_search_call" and item.get("execution") == "client"
                and isinstance(item.get("arguments"), dict)):
            pending.add(call_id)
        elif item.get("type") == "tool_search_output" and call_id in pending:
            pending.remove(call_id)
            # A completed transport may carry an explicit executor failure.
            # Such evidence cannot activate or supersede discovered tools.
            if _reported_response_tool_outcome(item) != TOOL_FAILED:
                definitions.extend(_search_result_definitions(_search_result_content(item)))
            if not pending:
                if definitions:
                    yield definitions
                definitions = []
    if definitions:
        # Completed siblings remain evidence even if another search is pending.
        yield definitions


def _reconcile_search_projections(batches, *, managed_inspector=False,
                                 allow_generic_namespaces=True, diagnostics=None,
                                 current_definitions=None):
    """Reconcile search observations, without modifying an owned catalog.

    Keep the first insertion order of aliases for cache stability. Later
    successful discovery may refresh the same identity; conflicting versions
    observed together, explicit denial, and unsupported kinds are not callable.
    An empty search or failed search does not revoke other discoveries.
    """
    latest = {}
    identities = {}
    for definitions in batches:
        observed = {}
        for tool, identity in _discovered_tool_projections(
                definitions, managed_inspector=managed_inspector,
                allow_generic_namespaces=allow_generic_namespaces, include_custom=True):
            name = tool["function"]["name"]
            observed.setdefault(name, []).append((tool, identity))
        for name, entries in observed.items():
            candidate = entries[0]
            identities.setdefault(name, set()).update(entry[1] for entry in entries)
            current = (current_definitions or {}).get(name, [])
            if (any(entry != candidate for entry in entries)
                    or (len(identities[name]) > 1
                        and not (current and all(entry == candidate for entry in current)))):
                latest[name] = None
                if diagnostics is not None:
                    diagnostics["ambiguous_discovery_definition"] = diagnostics.get("ambiguous_discovery_definition", 0) + 1
            elif candidate[1] == "custom":
                # Custom definitions are not currently supported by discovery.
                latest[name] = None
            else:
                latest[name] = candidate
        for name in _restricted_direct_names(
                definitions, managed_inspector=managed_inspector,
                allow_generic_namespaces=allow_generic_namespaces):
            latest[name] = None
    return (entry for entry in latest.values() if entry is not None)


def resumed_tool_catalog(state: Any, *, managed_inspector: bool = False) -> Any:
    """Derive a successor catalog solely from the sealed admitted search result.

    No pending checkpoint is mutated. A fresh catalog becomes owned only via
    the ordinary successor publication path. A retry derives the same catalog
    from immutable accepted evidence, never from replacement caller schemas.
    """
    original = getattr(state, "tools", None)
    if (not isinstance(original, list) or getattr(state, "tool_choice", None) not in (None, "auto")
            or not any(isinstance(tool, dict) and tool.get(_TOOL_IDENTITY_FIELD) == _CLIENT_SEARCH_KIND
                       for tool in original)):
        return original
    accepted = getattr(state, "accepted_tool_results", None)
    if not accepted:
        return original
    search_ids = {
        call.get("id") for item in state.history if isinstance(item, dict)
        for call in item.get("tool_calls") or [] if isinstance(call, dict)
        and isinstance(call.get("function"), dict)
        and call["function"].get("name") == _CLIENT_SEARCH_NAME
        and call.get("id") in state.expected_tool_call_ids
    }
    kinds = {tool["function"]["name"]: tool.get(_TOOL_IDENTITY_FIELD, "function")
             for tool in original if isinstance(tool, dict)
             and isinstance(tool.get("function"), dict)
             and isinstance(tool["function"].get("name"), str)}
    tools = list(original)
    definitions = []
    for result in accepted:
        if (not isinstance(result, dict) or result.get("tool_call_id") not in search_ids
                or result.get("_jack_internal_tool_failed") is True
                or result.get("_jack_tool_outcome") == TOOL_FAILED):
            continue
        definitions.extend(_search_result_definitions(result.get("content")))
    # Search siblings belong to one admitted inference. Do not pick a new
    # callable version based on their transport arrival order. The predecessor
    # retains its exact bindings and previously admitted effects.
    _admit_discovered_projections(
        tools, kinds, _reconcile_search_projections(
            [definitions], managed_inspector=managed_inspector),
        restricted=_bound_search_restrictions(original))
    for index in range(len(original), len(tools)):
        tool = tools[index]
        tools[index] = {**tool, _TOOL_IDENTITY_FIELD: kinds[tool["function"]["name"]]}
    if len(tools) == len(original):
        return original
    restore_tool_catalog(tools)
    return tools


def _messages(
    body: Dict[str, Any], *, diagnostics: Optional[Dict[str, int]] = None,
    managed_inspector: bool = False,
) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    if body.get("instructions"):
        # Explicit top-level instructions are the caller-owned leading
        # cognitive contract, not historical developer/model prose. Route them
        # through Jack's existing leading-system contract and stage isolation.
        out.append({"role": "system", "content": str(body["instructions"])})
    inp = body.get("input")
    if isinstance(inp, str):
        return out + [{"role": "user", "content": inp}]
    if inp is None:
        return out
    if not isinstance(inp, list):
        raise HTTPException(status_code=400, detail="Responses input must be a string or array")
    pending: List[Dict[str, Any]] = []

    def note(category: str) -> None:
        if diagnostics is not None:
            diagnostics[category] = diagnostics.get(category, 0) + 1

    def flush() -> None:
        if pending:
            out.append({"role": "assistant", "content": "", "tool_calls": list(pending)})
            pending.clear()

    for item in inp:
        if isinstance(item, str):
            flush(); out.append({"role": "user", "content": item}); continue
        if not isinstance(item, dict):
            continue
        typ = str(item.get("type") or "message")
        if typ == "message":
            flush()
            role = str(item.get("role") or "user")
            if role not in {"user", "assistant", "system", "developer", "tool"}:
                role = "user"
            out.append({"role": role, "content": _message_content(item.get("content"))})
        elif typ == "tool_search_call" and item.get("execution") == "client":
            call_id = item.get("call_id")
            args = item.get("arguments")
            if isinstance(call_id, str) and call_id and isinstance(args, dict):
                pending.append({"id": call_id, "type": "function", "function": {
                    "name": _CLIENT_SEARCH_NAME,
                    "arguments": json.dumps(args, ensure_ascii=False, sort_keys=True, separators=(",", ":"))}})
            else:
                note("unsupported_history_item")
        elif typ == "tool_search_output" and item.get("execution") == "client":
            flush()
            call_id = item.get("call_id")
            result = {"role": "tool", "content": _search_result_content(item)}
            if isinstance(call_id, str) and call_id.strip():
                result["tool_call_id"] = call_id
            else:
                note("unlinked_tool_output")
            outcome = _reported_response_tool_outcome(item)
            if outcome != TOOL_UNKNOWN:
                result["tool_outcome"] = outcome
            out.append(result)
        elif typ in {"function_call", "custom_tool_call"}:
            call_id = str(item.get("call_id") or item.get("id") or f"call_{uuid.uuid4().hex}")
            name = str(item.get("name") or "")
            namespace = item.get("namespace")
            if typ == "function_call" and isinstance(namespace, str) and namespace:
                # Historical namespaced calls cannot become bare native calls
                # even if their current catalog is unavailable or withheld.
                identity = (_namespace_identity(namespace, name, managed_inspector=True)
                            or _generic_namespace_identity(namespace, name))
                if identity is not None:
                    name = identity[0]
            args = item.get("arguments", "{}") if typ == "function_call" else json.dumps({"input": str(item.get("input") or "")}, separators=(",", ":"))
            if not isinstance(args, str):
                args = json.dumps(args, separators=(",", ":"))
            pending.append({"id": call_id, "type": "function", "function": {"name": name, "arguments": args}})
        elif typ in {"function_call_output", "custom_tool_call_output"}:
            flush()
            # A Responses item ID is not a tool call ID. Preserve the
            # reported result role even if identity is unavailable. Only the
            # Kernel may distinguish a trailing unbound continuation (which
            # must not restart an old task) from inert historical data before
            # a genuinely new user request. No fabricated ID or authority.
            call_id = item.get("call_id")
            result = {"role": "tool", "content": _tool_output_content(item.get("output"))}
            if isinstance(call_id, str) and call_id.strip():
                result["tool_call_id"] = call_id
            else:
                note("unlinked_tool_output")
            # Transport status is not executor success, including for
            # unlinked historical results.
            outcome = _reported_response_tool_outcome(item)
            if outcome != TOOL_UNKNOWN:
                result["tool_outcome"] = outcome
            out.append(result)
        elif typ == "reasoning":
            # External/opaque reasoning is not re-injected; Jack owns reasoning state.
            continue
        else:
            # Opaque compaction and unresolved references cannot be decoded
            # without supported state retrieval. Report the limitation without
            # exposing record IDs, ciphertext, payloads or caller-defined labels.
            note(typ if typ in {"compaction", "item_reference"} else "unsupported_history_item")
            continue
    flush()
    return out


def _choice(value: Any) -> Any:
    if value in (None, "auto", "none"):
        return value or "auto"
    if value == "required":
        return "required"
    raise HTTPException(status_code=400, detail="unsupported Responses tool_choice")


def _chat_body(
    body: Dict[str, Any], *, diagnostics: Optional[Dict[str, int]] = None,
    workspace_locked: bool = False,
    managed_inspector: bool = False,
    allow_generic_namespaces: bool = True,
    allow_client_tool_search: bool = True,
    caller_reasoning_effort: bool = False,
) -> Tuple[Dict[str, Any], Dict[str, str]]:
    tools, kinds = _tools(body.get("tools"), workspace_locked=workspace_locked,
                          managed_inspector=managed_inspector, diagnostics=diagnostics,
                          allow_generic_namespaces=allow_generic_namespaces,
                          allow_client_tool_search=allow_client_tool_search)
    kinds = _ResponseToolKinds(kinds)
    if kinds.get(_CLIENT_SEARCH_NAME) == _CLIENT_SEARCH_KIND:
        restricted = _restricted_direct_names(body.get("tools"),
            managed_inspector=managed_inspector,
            allow_generic_namespaces=allow_generic_namespaces)
        kinds.restricted = tuple(sorted(restricted))
        replayed = list(_replayed_search_batches(body))
        if replayed:
            # Only compare complete, explicitly advertised callable definitions.
            # A client-owned opaque deferred index does not establish removal.
            current_definitions = {}
            for tool, identity in _discovered_tool_projections(
                    body.get("tools") or [], managed_inspector=managed_inspector,
                    allow_generic_namespaces=allow_generic_namespaces, include_custom=True):
                current_definitions.setdefault(tool["function"]["name"], []).append((tool, identity))
            projections = _reconcile_search_projections(
                replayed, managed_inspector=managed_inspector,
                allow_generic_namespaces=allow_generic_namespaces, diagnostics=diagnostics,
                current_definitions=current_definitions)
            _admit_discovered_projections(
                tools, kinds, projections,
                restricted=restricted,
                current_definitions=current_definitions, diagnostics=diagnostics)
    if managed_inspector and diagnostics is not None:
        if not any(name.startswith(_INSPECTOR_PREFIX) for name in kinds):
            diagnostics["inspector_catalog_missing"] = 1
    chat: Dict[str, Any] = {
        "messages": _messages(body, diagnostics=diagnostics, managed_inspector=managed_inspector),
        "stream": bool(body.get("stream", False)),
    }
    if diagnostics is not None and body.get("previous_response_id"):
        diagnostics["previous_response_id_unresolved"] = 1
    if body.get("model") is not None:
        chat["model"] = body["model"]  # virtual only; sanitize_agent_request removes authority.
    # Preserve caller presentation and scheduling constraints across APIs.
    # Kernel admission owns supported-format decisions and executable release.
    if "parallel_tool_calls" in body:
        chat["parallel_tool_calls"] = body["parallel_tool_calls"]
    # Only a host-selected Native (Harness) session may lower the caller's
    # effort. Summary/display requests do not acquire inference authority.
    if caller_reasoning_effort:
        reasoning = body.get("reasoning")
        if isinstance(reasoning, dict) and "effort" in reasoning:
            chat["reasoning_effort"] = reasoning["effort"]
    text_options = body.get("text")
    if isinstance(text_options, dict) and "format" in text_options:
        fmt = text_options["format"]
        if isinstance(fmt, dict) and fmt.get("type") == "json_schema":
            chat["response_format"] = {
                "type": "json_schema",
                "json_schema": {key: value for key, value in fmt.items() if key != "type"},
            }
        else:
            chat["response_format"] = fmt
    requested_choice = body.get("tool_choice", "auto")
    # A caller's restricted catalog is an additional constraint, not an
    # authority grant. Resolve identities only against the already translated
    # request-local catalog; the kernel still applies its own admission policy.
    if isinstance(requested_choice, dict) and requested_choice.get("type") == "allowed_tools":
        mode = requested_choice.get("mode")
        selectors = requested_choice.get("tools")
        if mode not in ("auto", "required") or not isinstance(selectors, list):
            raise HTTPException(status_code=400, detail="Invalid Responses allowed_tools restriction")
        names = set()
        for selector in selectors:
            if not isinstance(selector, dict):
                raise HTTPException(status_code=400, detail="Invalid Responses allowed_tools selector")
            kind, name = selector.get("type"), selector.get("name")
            if kind not in ("function", "custom") or not isinstance(name, str) or not name:
                raise HTTPException(status_code=400, detail="Unsupported Responses allowed_tools selector")
            if "namespace" in selector:
                identity = (_namespace_identity(selector["namespace"], name,
                    managed_inspector=managed_inspector, allow_generic_namespaces=allow_generic_namespaces)
                    if kind == "function" else None)
                if identity is None:
                    raise HTTPException(status_code=400, detail="Unsupported Responses allowed_tools namespace")
                name, kind = identity
            if kinds.get(name) != kind or sum(
                (tool.get("function") or {}).get("name") == name for tool in tools
            ) != 1:
                raise HTTPException(status_code=400, detail="Responses allowed_tools selector is ambiguous or unavailable")
            names.add(name)
        selected = [tool for tool in tools if (tool.get("function") or {}).get("name") in names]
        if mode == "required" and not selected:
            raise HTTPException(status_code=400, detail="Responses required allowed_tools needs an available tool")
        chat["tools"] = selected
        chat["tool_choice"] = mode if selected else "none"
        return chat, kinds
    if not tools and requested_choice not in (None, "auto", "none"):
        raise HTTPException(
            status_code=400,
            detail="Responses forced tool_choice requires at least one supported tool.",
        )
    if tools:
        if (
            isinstance(requested_choice, dict)
            and requested_choice.get("type") in {"function", "custom"}
            and requested_choice.get("name")
        ):
            requested_type = str(requested_choice["type"])
            requested_name = str(requested_choice["name"])
            expected_kind = requested_type
            if "namespace" in requested_choice:
                identity = (_namespace_identity(requested_choice["namespace"], requested_name,
                    managed_inspector=managed_inspector, allow_generic_namespaces=allow_generic_namespaces)
                    if requested_type == "function" else None)
                if identity is None:
                    raise HTTPException(status_code=400, detail="Unsupported Responses named tool namespace")
                requested_name, expected_kind = identity
            if kinds.get(requested_name) != expected_kind:
                raise HTTPException(status_code=400, detail="Responses named tool_choice does not match an available tool")
            selected = [
                tool for tool in tools
                if str((tool.get("function") or {}).get("name") or "") == requested_name
            ]
            if len(selected) != 1:
                raise HTTPException(status_code=400, detail="Responses named tool_choice is ambiguous or unavailable")
            # Some OpenAI-compatible local backends accept only the string
            # tool_choice forms. Restricting the visible tool surface to the named
            # tool and requiring a tool call preserves exact named-tool semantics.
            chat["tools"] = selected
            chat["tool_choice"] = "required"
        else:
            chat["tools"] = tools
            chat["tool_choice"] = _choice(requested_choice)
    return chat, kinds


def _usage(value: Any) -> Dict[str, Any]:
    value = value if isinstance(value, dict) else {}
    i, o = int(value.get("prompt_tokens") or 0), int(value.get("completion_tokens") or 0)
    return {"input_tokens": i, "input_tokens_details": {"cached_tokens": 0}, "output_tokens": o,
            "output_tokens_details": {"reasoning_tokens": 0}, "total_tokens": int(value.get("total_tokens") or i + o)}


def _tool_item(call: Dict[str, Any], kinds: Dict[str, str]) -> Dict[str, Any]:
    fn = call.get("function") if isinstance(call.get("function"), dict) else {}
    name, args = str(fn.get("name") or ""), fn.get("arguments", "{}")
    args = tool_argument_text(args)
    call_id = str(call.get("id") or f"call_{uuid.uuid4().hex}")
    if kinds.get(name) == _CLIENT_SEARCH_KIND:
        try:
            parsed = json.loads(args)
        except (ValueError, TypeError, RecursionError):
            parsed = None
        if not isinstance(parsed, dict):
            raise HTTPException(status_code=502, detail="Invalid Responses tool search arguments")
        return {"id": f"ts_{uuid.uuid4().hex}", "type": "tool_search_call",
                "call_id": call_id, "execution": "client", "arguments": parsed, "status": "completed"}
    if kinds.get(name) == "custom":
        raw = args
        try:
            parsed = json.loads(args)
            if isinstance(parsed, dict) and "input" in parsed:
                raw = str(parsed.get("input") or "")
        except Exception:
            pass
        return {"id": f"ctc_{uuid.uuid4().hex}", "type": "custom_tool_call", "call_id": call_id, "name": name, "input": raw, "status": "completed"}
    item = {"id": f"fc_{uuid.uuid4().hex}", "type": "function_call", "call_id": call_id, "name": name, "arguments": args, "status": "completed"}
    kind = kinds.get(name, "")
    if kind.startswith("namespace:"):
        namespace = kind.removeprefix("namespace:")
        operation = name.removeprefix(_INSPECTOR_PREFIX)
        if _inspector_namespace_alias(namespace, operation) != name:
            raise HTTPException(status_code=502, detail="Invalid Inspector namespace projection")
        item["namespace"] = namespace
        item["name"] = operation
    elif kind.startswith(_NAMESPACE_KIND):
        namespace, operation = json.loads(kind[len(_NAMESPACE_KIND):])
        if _generic_namespace_identity(namespace, operation) != (name, kind):
            raise HTTPException(status_code=502, detail="Invalid Responses namespace projection")
        item["namespace"] = namespace
        item["name"] = operation
    return item


def _sse(kind: str, data: Dict[str, Any]) -> bytes:
    if "type" not in data:
        data = {"type": kind, **data}
    return f"event: {kind}\ndata: {json.dumps(data, ensure_ascii=False, separators=(',', ':'))}\n\n".encode()


def _chat_events(chunk: Any) -> List[Any]:
    text = chunk.decode("utf-8", "replace") if isinstance(chunk, bytes) else str(chunk)
    out: List[Any] = []
    for line in text.replace("\r\n", "\n").splitlines():
        if not line.startswith("data:"):
            continue
        raw = line[5:].strip()
        if raw == "[DONE]": out.append(raw)
        elif raw:
            try: out.append(json.loads(raw))
            except Exception: pass
    return out


def _terminal_loop_notice(jk: Any, exc: Exception) -> Optional[str]:
    # Match only host-owned exception types, never message strings or tool
    # output. Security outcomes are classified before this helper is used.
    for name, message in (
        ("RepeatedToolCycleInterrupt",
         "Jack Kernel interrupt - Repeated Tool Cycle Failure. No new executable call was released."),
        ("RepeatedLoopInterrupt", "Jack Kernel interrupt - Repeated Loop Failure."),
        ("PartialOutputLoopInterrupt",
         "Jack Kernel interrupt - Loop Detected After Partial Output."),
    ):
        cls = getattr(jk, name, None)
        if isinstance(cls, type) and isinstance(exc, cls):
            return message + " Task incomplete; preceding partial output is not a completed result."
    return None


def _response_terminal(reason: Any, has_calls: bool) -> tuple[str, Any, Any]:
    """Map the kernel's terminal disposition, not the presence of text."""
    if (reason == "stop" and not has_calls) or (reason == "tool_calls" and has_calls):
        return "completed", None, None
    if reason in ("length", "max_tokens", "max_output_tokens"):
        return "incomplete", {"reason": "max_output_tokens"}, None
    if reason == "content_filter":
        return "incomplete", {"reason": "content_filter"}, None
    if reason == "operational_incomplete":
        return "failed", None, {"code": "jack_incomplete_task", "message": "Jack task incomplete"}
    return "failed", None, {
        "code": "jack_response_terminal_unavailable",
        "message": "Jack response did not reach a valid terminal state",
    }


async def _stream(
    jk: Any,
    chat: Dict[str, Any],
    kinds: Dict[str, str],
    *,
    executor_context: Any = None,
) -> AsyncIterator[bytes]:
    catalog_token = _RESPONSE_TOOL_KINDS.set(kinds)
    try:
        sequence_number = 0

        def emit(kind: str, data: Dict[str, Any]) -> bytes:
            nonlocal sequence_number
            frame = _sse(kind, {**data, "sequence_number": sequence_number})
            sequence_number += 1
            return frame

        rid, created = f"resp_jack_{uuid.uuid4().hex}", int(time.time())
        stub = {"id": rid, "object": "response", "created_at": created, "status": "in_progress", "model": jk.CFG.virtual_model, "output": []}
        yield emit("response.created", {"response": stub})
        yield emit("response.in_progress", {"response": stub})
        msg_id, rs_id = f"msg_{uuid.uuid4().hex}", f"rs_{uuid.uuid4().hex}"
        visible: List[str] = []; reasoning: List[str] = []; tool_acc: Dict[int, Dict[str, Any]] = {}; usage = None
        msg_index = rs_index = None
        terminal_reason = None
        conflicting_terminal = False
        operational_error = None
        tool_identities: Dict[int, Optional[str]] = {}
        try:
            if executor_context is None:
                source_stream = jk.KERNEL.stream(chat)
            else:
                source_stream = jk.KERNEL.stream(
                    chat,
                    executor_context=executor_context,
                )
            async with contextlib.aclosing(source_stream) as owned_stream:
                async for chunk in owned_stream:
                    # Preserve Jack's liveness signal without forwarding arbitrary
                    # comment text or dropping coalesced data events.
                    text = chunk.decode("utf-8", "replace") if isinstance(chunk, (bytes, bytearray)) else str(chunk)
                    if any(line.startswith(": jack-keepalive") for line in text.splitlines()):
                        yield b": jack-keepalive\n\n"
                    for obj in _chat_events(chunk):
                        if not isinstance(obj, dict): continue
                        if isinstance(obj.get("usage"), dict): usage = obj["usage"]
                        choices = obj.get("choices")
                        if not isinstance(choices, list) or not choices: continue
                        choice = choices[0]
                        if not isinstance(choice, dict): continue
                        reason = choice.get("finish_reason")
                        if reason is not None:
                            if terminal_reason is not None and terminal_reason != reason:
                                conflicting_terminal = True
                            terminal_reason = reason
                        delta = choice.get("delta")
                        if not isinstance(delta, dict): continue
                        _, r = native_reasoning_delta(delta)
                        if r:
                            if rs_index is None:
                                rs_index = int(msg_index is not None)
                                yield emit("response.output_item.added", {"output_index": rs_index, "item": {"id": rs_id, "type": "reasoning", "summary": [], "content": [], "status": "in_progress"}})
                                yield emit("response.content_part.added", {"item_id": rs_id, "output_index": rs_index, "content_index": 0, "part": {"type": "reasoning_text", "text": ""}})
                            r = str(r); reasoning.append(r)
                            # Native reasoning already cleared for release by
                            # Jack is raw content, not an authored summary.
                            # Project it once, preserving Jack's A1/M ownership.
                            yield emit("response.reasoning_text.delta", {"item_id": rs_id, "output_index": rs_index, "content_index": 0, "delta": r})
                        c = delta.get("content")
                        if c:
                            if msg_index is None:
                                msg_index = int(rs_index is not None)
                                yield emit("response.output_item.added", {"output_index": msg_index, "item": {"id": msg_id, "type": "message", "role": "assistant", "status": "in_progress", "content": []}})
                                yield emit("response.content_part.added", {"item_id": msg_id, "output_index": msg_index, "content_index": 0, "part": {"type": "output_text", "text": "", "annotations": [], "logprobs": []}})
                            c = str(c); visible.append(c)
                            yield emit("response.output_text.delta", {"item_id": msg_id, "output_index": msg_index, "content_index": 0, "delta": c, "logprobs": []})
                        tool_fragments = delta.get("tool_calls") or []
                        for tc in tool_fragments:
                            if not isinstance(tc, dict): continue
                            idx = resolve_tool_fragment_index(tool_identities, tc, fragment_count=len(tool_fragments))
                            acc = tool_acc.setdefault(idx, {"id": "", "function": {"name": "", "arguments": ""}})
                            if isinstance(tc.get("id"), str) and tc["id"].strip(): acc["id"] = tc["id"]
                            fn = tc.get("function") if isinstance(tc.get("function"), dict) else {}
                            if fn.get("name"): acc["function"]["name"] += str(fn["name"])
                            merge_tool_argument_fragment(acc["function"], fn.get("arguments"))
        except Exception as exc:
            if getattr(jk, "AGENTIC_MODE", False):
                jk._agentic_mark_stage1_failure(type(exc).__name__)
            # Preserve Phase-7's canonical, already-sanitized credential interrupt
            # markers. Never forward arbitrary exception text or dictionary values.
            security = public_security_failure(exc)
            # Class-only diagnostics are useful locally without exposing
            # provider bodies, command arguments, paths or credentials.
            log = getattr(getattr(jk, "LOG", None), "warning", None)
            if callable(log):
                log("Jack Responses stream outcome: %s",
                    security[1] if security is not None else type(exc).__name__)
            notice = _terminal_loop_notice(jk, exc) if security is None else None
            if notice is not None:
                # Preserve the explicit incomplete-task notice and safe text,
                # without certifying completion or releasing pending proposals.
                terminal_reason = "operational_incomplete"
                tool_acc.clear()
                # A strict document's content must remain byte-exact. Carry
                # operational guidance in the terminal error instead of prose.
                if chat.get("response_format") or getattr(exc, "structured", False):
                    operational_error = {"code": "jack_incomplete_task", "message": notice}
                else:
                    if msg_index is None:
                        msg_index = int(rs_index is not None)
                        yield emit("response.output_item.added", {"output_index": msg_index, "item": {"id": msg_id, "type": "message", "role": "assistant", "status": "in_progress", "content": []}})
                        yield emit("response.content_part.added", {"item_id": msg_id, "output_index": msg_index, "content_index": 0, "part": {"type": "output_text", "text": "", "annotations": [], "logprobs": []}})
                    notice = "\n\n" + notice
                    visible.append(notice)
                    yield emit("response.output_text.delta", {"item_id": msg_id, "output_index": msg_index, "content_index": 0, "delta": notice, "logprobs": []})
            elif security is None and any(
                    isinstance(cls, type) and isinstance(exc, cls)
                    for cls in (getattr(jk, "StructuredOutputIncomplete", None),
                                getattr(jk, "BackendStreamInterrupted", None))):
                # These are host-classified operational failures. Retain only
                # already emitted content, not exception payloads or proposals.
                terminal_reason = "operational_incomplete"
                tool_acc.clear()
                operational_error = {
                    "code": "jack_incomplete_task",
                    "message": "Jack response incomplete; no successful output contract was established",
                }
            else:
                code = security[1] if security is not None else "jack_responses_stream_error"
                message = security[2] if security is not None else "Jack Responses stream failed"
                continuation_error = getattr(jk, "TaskContinuationUnavailable", None)
                if (security is None and isinstance(continuation_error, type)
                        and isinstance(exc, continuation_error)):
                    code, message = "jack_task_continuation", exc.public_notice()
                budget_error = getattr(jk, "GenerationBudgetExceeded", None)
                if (security is None and isinstance(budget_error, type)
                        and isinstance(exc, budget_error) and exc.admission_blocked):
                    code, message = "jack_context_admission", exc.message
                if isinstance(exc, HTTPException):
                    detail = exc.detail
                    if (
                        isinstance(detail, dict)
                        and detail.get("error") == "protected_credential_diagnostic_withheld"
                        and detail.get("security_outcome") == "HARD_INTERRUPT"
                        and detail.get("release_boundary") == "diagnostic_stream_exception_release"
                        and set(detail) == {"error", "security_outcome", "release_boundary"}
                    ):
                        message = (
                            "protected_credential_diagnostic_withheld "
                            "(diagnostic_stream_exception_release)"
                        )
                failed = {"id": rid, "object": "response", "created_at": created, "completed_at": int(time.time()), "status": "failed",
                          "error": {"code": code, "message": message}, "model": jk.CFG.virtual_model, "output": []}
                yield emit("response.failed", {"response": failed, "error": failed["error"]}); return

        status, incomplete, error = _response_terminal(
            None if conflicting_terminal else terminal_reason, bool(tool_acc))
        if operational_error is not None:
            status, incomplete, error = "failed", None, operational_error
        if status != "completed":
            tool_acc.clear()
        item_status = "completed" if status == "completed" else "incomplete"
        output: List[Dict[str, Any]] = []; oi = 0
        completed_items = {}
        if rs_index is not None:
            text = "".join(reasoning)
            item = {"id": rs_id, "type": "reasoning", "summary": [], "content": [{"type": "reasoning_text", "text": text}], "status": item_status}
            completed_items[rs_index] = item
            yield emit("response.reasoning_text.done", {"item_id": rs_id, "output_index": rs_index, "content_index": 0, "text": text})
            yield emit("response.content_part.done", {"item_id": rs_id, "output_index": rs_index, "content_index": 0, "part": {"type": "reasoning_text", "text": text}})
        if msg_index is not None:
            text = "".join(visible)
            item = {"id": msg_id, "type": "message", "role": "assistant", "status": item_status, "content": [{"type": "output_text", "text": text, "annotations": []}]}
            completed_items[msg_index] = item
            # SDK stream consumers need a closed text part before the item
            # and successful response terminal. Do not invite structured
            # parsing of an incomplete/failed document as a finished answer.
            if status == "completed":
                yield emit("response.output_text.done", {"item_id": msg_id, "output_index": msg_index, "content_index": 0, "text": text, "logprobs": []})
            yield emit("response.content_part.done", {"item_id": msg_id, "output_index": msg_index, "content_index": 0, "part": item["content"][0]})
        for oi, item in sorted(completed_items.items()):
            output.append(item)
            yield emit("response.output_item.done", {"output_index": oi, "item": item})
        oi = len(output)
        for idx in sorted(tool_acc):
            item = _tool_item(tool_acc[idx], kinds); output.append(item)
            yield emit("response.output_item.done", {"output_index": oi, "item": item}); oi += 1
        final = {"id": rid, "object": "response", "created_at": created, "completed_at": int(time.time()), "status": status,
                 "error": error, "incomplete_details": incomplete, "model": jk.CFG.virtual_model, "output": output,
                 "output_text": "".join(visible), "usage": _usage(usage), "metadata": {}}
        payload = {"response": final}
        if error is not None:
            payload["error"] = error
        yield emit("response." + status, payload)
    finally:
        _RESPONSE_TOOL_KINDS.reset(catalog_token)
        if getattr(jk, "AGENTIC_MODE", False):
            jk._AGENTIC_ACTIVE_TURN.set(None)


def _nonstream(jk: Any, result: Any, kinds: Dict[str, str]) -> Dict[str, Any]:
    output: List[Dict[str, Any]] = []; now = int(time.time())
    reasoning = str(getattr(result, "reasoning_content", "") or "")
    content = str(getattr(result, "content", "") or "")
    calls = getattr(result, "tool_calls", None) or []
    status, incomplete, error = _response_terminal(
        getattr(result, "finish_reason", None), bool(calls))
    item_status = "completed" if status == "completed" else "incomplete"
    if reasoning:
        output.append({"id": f"rs_{uuid.uuid4().hex}", "type": "reasoning", "summary": [], "content": [{"type": "reasoning_text", "text": reasoning}], "status": item_status})
    if content:
        output.append({"id": f"msg_{uuid.uuid4().hex}", "type": "message", "role": "assistant", "status": item_status, "content": [{"type": "output_text", "text": content, "annotations": []}]})
    for call in calls if status == "completed" else []:
        if isinstance(call, dict): output.append(_tool_item(call, kinds))
    return {"id": f"resp_jack_{uuid.uuid4().hex}", "object": "response", "created_at": now, "completed_at": now, "status": status,
            "error": error, "incomplete_details": incomplete, "model": jk.CFG.virtual_model, "output": output, "output_text": content,
            "usage": _usage(getattr(result, "usage", None)), "metadata": {}}


_CALLER_SYSTEM_STAGE_DELIMITER = "\n\n--- JACK RUNTIME STAGE CONTRACT ---\n"
_CALLER_SYSTEM_COMPAT_MARKER = "_JACK_CALLER_SYSTEM_CONTRACT_COMPAT_INSTALLED"


def _install_caller_system_contract_compat(jk: Any) -> None:
    """Install the narrow caller-system compatibility correction once.

    The caller system contract is model-visible cognitive context only. It never
    changes Jack-owned stage topology, tool authority, security, retention, or
    consequence authority. Existing stage contracts are obtained byte-for-byte
    from Jack's original builder and are appended only after the stable caller
    prefix.
    """
    if getattr(jk, _CALLER_SYSTEM_COMPAT_MARKER, False):
        return

    original_build_stage_system_prompt = jk.build_stage_system_prompt

    def build_stage_system_prompt(
        caller_system: str,
        profile: Any,
        messages: Optional[List[Dict[str, Any]]] = None,
    ) -> str:
        stage_contract = original_build_stage_system_prompt("", profile, messages)
        caller_contract = caller_system if isinstance(caller_system, str) else str(caller_system or "")
        # Reuse the same actual-stage policy as native backend dispatch.
        # Dedicated roles never receive outside system/developer instructions.
        caller_contract = jk._agentic_caller_system_for_actual_stage(caller_contract, profile)
        if not caller_contract:
            return stage_contract
        if not stage_contract:
            return caller_contract
        return caller_contract + _CALLER_SYSTEM_STAGE_DELIMITER + stage_contract

    jk.build_stage_system_prompt = build_stage_system_prompt
    setattr(jk, _CALLER_SYSTEM_COMPAT_MARKER, True)


def register(jk: Any) -> None:
    _install_caller_system_contract_compat(jk)
    if any(getattr(route, "path", None) == "/v1/responses" for route in jk.APP.routes):
        return

    @jk.APP.post("/v1/responses")
    async def responses(request: Request):
        await jk.enforce_kernel_auth(request)
        try: body = await request.json()
        except Exception as exc: raise HTTPException(status_code=400, detail="invalid JSON request body") from exc
        if not isinstance(body, dict): raise HTTPException(status_code=400, detail="Responses request body must be an object")
        diagnostics: Dict[str, int] = {}
        # Only the already-bound host policy enables this advisory. Caller
        # metadata and instructions cannot enable it or change the policy.
        active_policy = getattr(jk, "_RUNTIME_PATH_POLICY", None)
        chat, kinds = _chat_body(
            body, diagnostics=diagnostics,
            workspace_locked=bool(getattr(active_policy, "workspace_enabled", False)),
            managed_inspector=bool(getattr(jk, "_inspector_local_mcp_enabled", lambda: False)()),
            # The report-only Debugger's existing tool exposure is unchanged.
            allow_generic_namespaces=not bool(getattr(jk, "CODE_DEBUGGING_MODE", False)),
            allow_client_tool_search=bool(getattr(jk, "_responses_client_tool_search_supported", lambda: False)()),
            caller_reasoning_effort=bool(getattr(jk, "NATIVE_HARNESS_REASONING", False)),
        )
        # Fixed category/count metadata only; no raw request data. Headers
        # are advisory, not evidence of execution or a security denial.
        compatibility_headers = {}
        if diagnostics:
            compatibility_headers["X-Jack-Responses-Limitations"] = ",".join(
                f"{key}={count}" for key, count in sorted(diagnostics.items())
            )
            log = getattr(getattr(jk, "LOG", None), "warning", None)
            if callable(log):
                log("Responses history projection limitations: %s",
                    compatibility_headers["X-Jack-Responses-Limitations"])
        # Reuse the existing public authority filter; Responses parameters cannot
        # override Jack's model, sampling, limits or stage topology; only the
        # host-selected Native (Harness) mode delegates request-local effort.
        chat = jk.sanitize_agent_request(chat)
        executor_context = jk._phase4_executor_context_from_request(request)
        tas_owner_enforced = (
            getattr(jk, "DEEP_REASONING_MODE", False)
            and os.environ.get("JACK_TAS_R3_OWNER_ENFORCEMENT", "0") == "1"
        )
        tas_owner_key = None
        if tas_owner_enforced:
            from jack_tas_r3_owner import parse_session_capability, set_current_owner, reset_current_owner
            try:
                tas_owner_key = parse_session_capability(request.headers)
                if tas_owner_key is None:
                    raise ValueError("Missing TAS session capability")
            except ValueError as exc:
                raise HTTPException(status_code=400, detail="Invalid TAS session capability") from exc
        if body.get("stream"):
            response_stream = (
                _stream(jk, chat, kinds)
                if executor_context is None
                else _stream(
                    jk,
                    chat,
                    kinds,
                    executor_context=executor_context,
                )
            )
            if tas_owner_enforced:
                async def _with_tas_owner(source_stream=response_stream, owner=tas_owner_key):
                    token = set_current_owner(owner)
                    try:
                        async with contextlib.aclosing(source_stream) as owned:
                            async for chunk in owned:
                                yield chunk
                    finally:
                        reset_current_owner(token)
                response_stream = _with_tas_owner()
            return StreamingResponse(
                response_stream,
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "Connection": "keep-alive",
                         **compatibility_headers},
            )
        tas_token = set_current_owner(tas_owner_key) if tas_owner_enforced else None
        catalog_token = _RESPONSE_TOOL_KINDS.set(kinds)
        try:
            async with nonstream_client_lifetime(request):
                if executor_context is None:
                    result = await jk.KERNEL.run(chat)
                else:
                    result = await jk.KERNEL.run(
                        chat,
                        executor_context=executor_context,
                    )
        except asyncio.CancelledError:
            if getattr(jk, "AGENTIC_MODE", False):
                jk._agentic_mark_stage1_failure("CancelledError")
            raise
        except Exception as exc:
            if getattr(jk, "AGENTIC_MODE", False):
                jk._agentic_mark_stage1_failure(type(exc).__name__)
            if isinstance(exc, HTTPException):
                raise
            security = public_security_failure(exc)
            if security is not None:
                status, code, message = security
                if any(cls in jk.APP.exception_handlers for cls in type(exc).__mro__):
                    raise
                raise HTTPException(status_code=status, detail={
                    "error": code, "security_outcome": "HARD_INTERRUPT", "message": message,
                }) from None
            jk.LOG.exception("Responses compatibility request failed")
            raise HTTPException(status_code=500, detail="Jack Responses compatibility failure") from exc
        finally:
            _RESPONSE_TOOL_KINDS.reset(catalog_token)
            if tas_token is not None:
                reset_current_owner(tas_token)
            if getattr(jk, "AGENTIC_MODE", False):
                jk._AGENTIC_ACTIVE_TURN.set(None)
        return JSONResponse(_nonstream(jk, result, kinds), headers=compatibility_headers)


def main() -> None:
    # Responses compatibility is already registered by the secured entrypoint.
    # There is no separate operational server with weaker authority.
    from jack_secure_entrypoint import main as secured_main
    secured_main()


if __name__ == "__main__":
    main()