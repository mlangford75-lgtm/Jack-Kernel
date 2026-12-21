"""Mode-independent normalization of *reported* tool execution outcomes.

Jack does not execute agent tools. These signals originate from the caller/executor
and are not authenticated proof that a task succeeded or a claim is correct.
Do not infer execution failure from natural-language tool-result text. Exact
legacy executor envelopes require the separately admitted call identity.
Every future Jack-mediated mode can use this contract without special cases.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

SUCCESS = "SUCCESS"
FAILED = "FAILED"
UNKNOWN = "UNKNOWN"
PROCESS_LAUNCH_REJECTION = "Executor reported native process creation rejected."


def reported_tool_outcome(message: Any) -> str:
    """Return SUCCESS, FAILED, or UNKNOWN from explicit structured signals.

    A contradictory report is FAILED (conservative precedence). Ordinary text
    including error-looking words must not be interpreted as a status.
    """
    if not isinstance(message, Mapping):
        return UNKNOWN
    reported = str(message.get("tool_outcome") or "").strip().upper()
    status = str(message.get("status") or "").strip().lower()
    failure = (
        message.get("is_error") is True
        or message.get("isError") is True
        or message.get("success") is False
        or reported == FAILED
        or status in {"error", "failed", "failure"}
        or message.get("error") not in (None, False, "", {}, [])
    )
    exit_codes = []
    for item in (message, message.get("details")):
        if isinstance(item, Mapping):
            for key in ("exit_code", "exitCode"):
                value = item.get(key)
                if isinstance(value, int) and not isinstance(value, bool):
                    exit_codes.append(value)
    if any(code != 0 for code in exit_codes):
        failure = True
    if failure:
        return FAILED
    success = (
        message.get("is_error") is False
        or message.get("isError") is False
        or message.get("success") is True
        or reported == SUCCESS
        or status in {"ok", "success", "succeeded", "completed"}
        or any(code == 0 for code in exit_codes)
    )
    return SUCCESS if success else UNKNOWN


# Legacy Codex executor report, not command stdout, a security verdict or
# authenticated proof of an effect. Call only after binding the released call.
def reported_process_launch_rejection(tool_name: Any, content: Any) -> bool:
    if tool_name != "exec_command" or not isinstance(content, str):
        return False
    return re.fullmatch(
        r'exec_command failed: CreateProcess \{ message: "Rejected\((?:[^"\\\r\n]|\\[^\r\n])+\)" \}',
        content.strip(),
    ) is not None


# Exact pre-execution parameter-validation rejection reported by Codex before
# launching a process. Never match arbitrary stdout or fabricate an exit code.
def reported_parameter_rejection(tool_name: Any, content: Any) -> bool:
    if tool_name != "exec_command" or not isinstance(content, str):
        return False
    return re.fullmatch(
        r'`justification` requires an explicit `sandbox_permissions`;\s+'
        r'use `sandbox_permissions: "require_escalated"` for unsandboxed execution,\s+'
        r"or omit `justification`\.",
        content.strip(),
    ) is not None


def _completed_command_header(tool_name: Any, content: Any):
    """Recognize only the observed completed-command executor envelope."""
    if tool_name != "exec_command" or not isinstance(content, str):
        return None
    # A running session or an arbitrary error-looking line in stdout is
    # not a completed process report. Keep the entire output verbatim.
    return re.match(
        r"\AChunk ID: [0-9a-f]{6}\r?\n"
        r"Wall time: [0-9]+(?:\.[0-9]+)? seconds\r?\n"
        r"(?=Process exited with code (?P<exit_code>-?[0-9]+)\r?\n"
        r"Original token count: [0-9]+\r?\nOutput:\r?\n)",
        content,
    )


def reported_completed_command_outcome(tool_name: Any, content: Any) -> str:
    """Reported process exit status or exact pre-execution parameter rejection.

    Call only after binding the actual released tool identity. Structured
    executor outcomes retain precedence; unrecognized returns stay UNKNOWN.
    """
    if reported_parameter_rejection(tool_name, content):
        return FAILED
    header = _completed_command_header(tool_name, content)
    if header is None:
        return UNKNOWN
    try:
        code = int(header.group("exit_code"))
    except ValueError:
        return UNKNOWN
    return SUCCESS if code == 0 else FAILED


def command_observation_content(tool_name: Any, content: Any) -> Any:
    """Project a recognized completed-command envelope for advisory comparison.

    Chunk identity and elapsed time describe the invocation, not its returned
    evidence. Keep exit code, output size, output bytes and all other content.
    This is not a security decision or a rewrite of the accepted result.
    Only call for a bound tool return; unrecognized envelopes and other
    tools retain their exact original evidence.
    """
    header = _completed_command_header(tool_name, content)
    if header is None:
        return content
    return {"envelope": "completed_command", "evidence": content[header.end():]}
