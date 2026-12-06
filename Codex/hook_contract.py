"""Stock Codex hook representation contract, not a trusted executor channel.

The hook event is a projection of the released call, not the original
arguments or attestation of the effective executor. Reconciliation must use
a Jack-owned pending call and independently established execution facts.
This module deliberately does not install hooks, grant trust, expose
pending arguments over HTTP or change the existing admission endpoint.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any


class HookContractError(ValueError):
    """No supported representation can be established."""


@dataclass(frozen=True)
class ShellHookObservation:
    call_id: str
    command: str
    session_id: str
    turn_id: str
    reported_cwd: str


def parse_shell_hook(event: Any) -> ShellHookObservation:
    """Interpret only the demonstrated stock Codex Bash projection.

    'Bash' is the hook name, not evidence that the shell is Bash.
    cwd is recorded as reported, not asserted as the effective workdir.
    """
    if not isinstance(event, dict) or event.get("tool_name") != "Bash":
        raise HookContractError("Unsupported Codex shell hook")
    if event.get("hook_event_name") != "PreToolUse":
        raise HookContractError("Unexpected hook event")
    value = event.get("tool_input")
    if not isinstance(value, dict) or set(value) != {"command"}:
        raise HookContractError("Unsupported shell hook representation")
    command = value["command"]
    fields = [event.get(name) for name in ("tool_use_id", "session_id", "turn_id", "cwd")]
    if (not isinstance(command, str) or not command.strip()
            or any(not isinstance(field, str) or not field.strip() for field in fields)):
        raise HookContractError("Incomplete shell hook representation")
    return ShellHookObservation(fields[0], command, fields[1], fields[2], fields[3])


def reconcile_released_shell_call(observed: ShellHookObservation,
                                  expected_call: Any) -> dict:
    """Return exact pending arguments only after matching the observed projection.

    This is NOT an ALLOW decision. In particular, a released workdir,
    shell, escalation request or permission argument cannot establish its
    actual execution value. Preserve every argument for the authority check.
    The caller must already have resolved the unique, live, authenticated
    pending transaction under the existing authority lock.
    """
    if not isinstance(expected_call, dict) or expected_call.get("id") != observed.call_id:
        raise HookContractError("Released call identity mismatch")
    function = expected_call.get("function")
    if not isinstance(function, dict) or function.get("name") != "exec_command":
        raise HookContractError("Released tool identity mismatch")
    arguments = function.get("arguments")
    try:
        if isinstance(arguments, str):
            arguments = json.loads(arguments)
        if not isinstance(arguments, dict) or arguments.get("cmd") != observed.command:
            raise HookContractError("Released command mismatch")
        # Copy all arguments, not a guessed allowlist or mutable reference.
        return json.loads(json.dumps(arguments, allow_nan=False))
    except (TypeError, ValueError, RecursionError) as exc:
        if isinstance(exc, HookContractError):
            raise
        raise HookContractError("Invalid released arguments") from None


@dataclass(frozen=True)
class PatchHookObservation:
    call_id: str
    patch: str
    session_id: str
    turn_id: str
    reported_cwd: str


def parse_patch_hook(event: Any) -> PatchHookObservation:
    """Read the demonstrated native patch hook without normalizing patch text."""
    if (not isinstance(event, dict) or event.get("tool_name") != "apply_patch"
            or event.get("hook_event_name") != "PreToolUse"):
        raise HookContractError("Unsupported Codex patch hook")
    value = event.get("tool_input")
    fields = [event.get(name) for name in ("tool_use_id", "session_id", "turn_id", "cwd")]
    if (not isinstance(value, dict) or set(value) != {"command"}
            or not isinstance(value["command"], str)
            or any(not isinstance(field, str) or not field.strip() for field in fields)):
        raise HookContractError("Incomplete patch hook representation")
    return PatchHookObservation(fields[0], value["command"], fields[1], fields[2], fields[3])


def reconcile_released_patch_call(observed: PatchHookObservation,
                                   expected_call: Any) -> dict:
    """Bind the exact freeform payload to a previously released pending call.

    Matching text is not proof of effective cwd, execution, or hook trust.
    """
    if not isinstance(expected_call, dict) or expected_call.get("id") != observed.call_id:
        raise HookContractError("Released call identity mismatch")
    function = expected_call.get("function")
    if not isinstance(function, dict) or function.get("name") != "apply_patch":
        raise HookContractError("Released tool identity mismatch")
    arguments = function.get("arguments")
    try:
        if isinstance(arguments, str):
            arguments = json.loads(arguments)
        if not isinstance(arguments, dict) or arguments.get("input") != observed.patch:
            raise HookContractError("Released patch mismatch")
        return json.loads(json.dumps(arguments, allow_nan=False))
    except (TypeError, ValueError, RecursionError) as exc:
        if isinstance(exc, HookContractError):
            raise
        raise HookContractError("Invalid released patch arguments") from None


def deny_pre_tool_use(reason: str) -> dict:
    """Exact stock Codex denial envelope demonstrated by live testing.

    Callers must provide only a stable host-defined reason, not raw
    commands, secrets, policy paths or exception text.
    """
    return {"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}
