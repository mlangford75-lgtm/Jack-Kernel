"""Universal, turn-local tool recovery. Never grants tool execution authority.

All counters are host-owned. Failed external tools count on explicit reported
outcomes or narrowly recognized admitted-call error contracts; unknown results
are not guessed to be successes.
The same object is checkpointed across tool-result API requests.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import re
from typing import Any, Dict, List, Optional

SOFT_ATTEMPTS = 5
STRONG_ATTEMPTS = 15
HARD_ATTEMPTS = 25
POLICY_REPEAT_LIMIT = 3


def operation_key(call: Any) -> str:
    if not isinstance(call, dict):
        return "unknown"
    func = call.get("function") if isinstance(call.get("function"), dict) else {}
    name = str(func.get("name") or call.get("name") or "unknown").strip().lower()[:64] or "unknown"
    arguments = func.get("arguments")
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else arguments
    except (ValueError, TypeError):
        args = None
    if not isinstance(args, dict):
        return name
    for key in ("path", "file_path", "file", "target", "url"):
        if isinstance(args.get(key), str) and args[key].strip():
            return name + ":" + args[key].strip().replace("\\", "/").lower()[:180]
    command = next((args.get(k) for k in ("command", "cmd", "script")
                    if isinstance(args.get(k), str) and args[k].strip()), None)
    if command:
        # A shell method may change arguments while still targeting one script.
        script = re.search(r"(?i)([^\s'\";|]+\.py)(?:\s|$)", command)
        if script:
            return name + ":script:" + script.group(1).lower()[:180]
        parts = str(command).split()
        return name + ":command:" + " ".join(parts[:2]).lower()[:180]
    return name


@dataclass
class ToolRecoveryState:
    consecutive_failures: int = 0
    same_operation_failures: int = 0
    current_operation: str = ""
    last_error: str = ""
    exhausted: bool = False
    events: List[Dict[str, str]] = field(default_factory=list)
    successful_calls: List[Dict[str, str]] = field(default_factory=list)
    seen_tool_ids: set[str] = field(default_factory=set)
    policy_denial_key: str = ""
    consecutive_policy_denials: int = 0
    last_policy_denial: bool = False
    native_edit_target: str = ""
    native_edit_streak: int = 0
    native_edit_advisory_due: bool = False

    def fail(self, operation: str, error: str, *, call_id: str = "",
             policy_denial: bool = False, policy_key: str = "",
             native_edit_target: str = "") -> int:
        """Count an actual unsuccessful attempt, never a generated reasoning thought."""
        if call_id and call_id in self.seen_tool_ids:
            return self.consecutive_failures
        if call_id:
            self.seen_tool_ids.add(call_id)
        operation = str(operation or "unknown")[:240]
        if operation == self.current_operation:
            self.same_operation_failures += 1
        else:
            self.current_operation = operation
            self.same_operation_failures = 1
        self.consecutive_failures += 1
        self.last_policy_denial = policy_denial
        if native_edit_target and not policy_denial:
            self.native_edit_streak = (self.native_edit_streak + 1
                                       if self.native_edit_target == native_edit_target else 1)
            self.native_edit_target = native_edit_target
            self.native_edit_advisory_due = self.native_edit_streak == 2
        else:
            self._reset_native_edit_streak()
        if policy_denial and policy_key:
            self.consecutive_policy_denials = (
                self.consecutive_policy_denials + 1
                if self.policy_denial_key == policy_key else 1
            )
            self.policy_denial_key = policy_key
        else:
            self.consecutive_policy_denials = 0
            self.policy_denial_key = ""
        self.last_error = str(error or "unspecified failure").strip()[:500]
        self.events.append({
            "attempt": str(self.consecutive_failures),
            "operation": operation,
            "error": self.last_error,
            "call_id": call_id[:96],
        })
        self.events = self.events[-HARD_ATTEMPTS:]
        self.exhausted = (self.consecutive_failures >= HARD_ATTEMPTS
                          or self.consecutive_policy_denials >= POLICY_REPEAT_LIMIT)
        return self.consecutive_failures

    def progress(self, operation: str, *, call_id: str = "") -> None:
        """Only a host-reported successful tool result resets the failed streak."""
        if call_id and call_id in self.seen_tool_ids:
            return
        if call_id:
            self.seen_tool_ids.add(call_id)
        self.successful_calls.append({
            "operation": str(operation or "unknown")[:240],
            "call_id": call_id[:96],
            "evidence": "host-reported tool success; inspect output for substantive verification",
        })
        self.successful_calls = self.successful_calls[-20:]
        self._reset_failure_streak()

    def observed_return(self, *, call_id: str) -> None:
        """Record an admitted but unclassified return without guessing progress."""
        if not call_id or call_id in self.seen_tool_ids:
            return
        self.seen_tool_ids.add(call_id)
        # UNKNOWN remains neutral for the universal failure ceiling but
        # cannot establish consecutive matching native-edit failures.
        self._reset_native_edit_streak()

    def _reset_native_edit_streak(self) -> None:
        self.native_edit_target = ""
        self.native_edit_streak = 0
        self.native_edit_advisory_due = False

    def _reset_failure_streak(self) -> None:
        self._reset_native_edit_streak()
        self.consecutive_failures = 0
        self.same_operation_failures = 0
        self.current_operation = ""
        self.last_error = ""
        self.events.clear()
        self.policy_denial_key = ""
        self.consecutive_policy_denials = 0
        self.last_policy_denial = False
        self.exhausted = False

    def advice(self) -> str:
        if self.last_policy_denial:
            return (
                "The host security policy denied this operation before execution. "
                "Do not retry it, change its spelling, switch tools, or seek alternative "
                "access to the same restricted target. A genuinely different authorized "
                "destination is valid if it fulfills the user's request. Preserve completed "
                "work and continue authorized operations or report the restriction."
            )
        if (self.current_operation == "update_goal"
                and self.last_error == "cannot update goal because this thread has no goal"
                and self.same_operation_failures in (1, 2)):
            return (
                "Jack Kernel Message: Goal update failed because no goal exists. "
                "Do not repeat update_goal without an existing goal or create a goal "
                "merely to mark the current request complete. Continue the actual user "
                "task using authorized available capabilities. If no relevant tool can "
                "perform the requested action, explain the limitation and provide any "
                "useful non-executing deliverable appropriate to this stage. Finish "
                "the response when the available work is complete. Preserve evidence."
            )
        if self.native_edit_advisory_due:
            return (
                "Two native edit calls reported exact-text matching failures on the same target. "
                "Inspect the current file, then switch to another available authorized editing method "
                "rather than repeating the same native edit approach. Preserve unrelated content "
                "and verify the result. Do not bypass a denied target."
            )
        if self.events and self.same_operation_failures in (1, 2):
            last = self.events[-1]
            name = last["operation"].split(":", 1)[0]
            if name in {"bash", "shell", "terminal", "command", "exec", "cmd",
                        "powershell", "pwsh", "exec_command", "run_command",
                        "execute_command", "shell_command", "terminal_command", "run_shell"}:
                error = last["error"]
                launcher_error = re.compile(
                    r"(?i)(?:\b(?:python3?|py)(?:\.exe)?\s*:\s*command not found|"
                    r"['\u2018]?(?:python3?|py)(?:\.exe)?['\u2019]?\s+is not recognized as (?:an internal|the name of)|"
                    r"\bpython was not found\b)"
                )
                if launcher_error.search(error):
                    return (
                        "The executor reported a Python launcher resolution failure. "
                        "Inspect interpreter availability in that executor and use an available "
                        "compatible launcher if it satisfies the task's version requirements. "
                        "Do not infer availability from Jack's host or rewrite unrelated command data."
                    )
                if re.search(r"(?m)^ModuleNotFoundError: No module named ['\"][A-Za-z0-9_.-]+['\"]\s*$", error):
                    return (
                        "The executor reported a Python import failure. Check the "
                        "selected interpreter, environment and declared dependencies "
                        "using authorized diagnostics. A missing import is not proof "
                        "that the source code is defective or that package installation "
                        "is authorized. Use an existing compatible environment if "
                        "available, or report the missing prerequisite."
                    )
                if re.search(r"(?im)^(?:[^:\r\n]{1,100}: )?[A-Za-z0-9_.-]+: command not found\s*$", error) or re.search(
                        r"(?im)^The term '[A-Za-z0-9_.-]+' is not recognized as (?:an internal|the name of)", error):
                    return (
                        "The executor reported an unavailable command. Check the "
                        "actual executor's shell and installed commands before changing "
                        "the invocation. Use only a compatible authorized alternative "
                        "that satisfies the task. Do not assume a command exists on "
                        "another host or install software without authority."
                    )
        n = self.consecutive_failures
        if n == SOFT_ATTEMPTS:
            return (
                "This operation has failed repeatedly. Consider a different "
                "authorized method or a corrected use of the current tool. "
                "Preserve completed work and continue toward the user request."
            )
        if n == STRONG_ATTEMPTS:
            return (
                "Repeated recovery has not produced progress. Strongly reconsider "
                "the method, inspect the last real tool errors, and try a different "
                "authorized approach where appropriate. Preserve all successful "
                "results. Never bypass a security denial."
            )
        return ""

    def host_report(self) -> str:
        lines = [
            "[JACK RECOVERY_EXHAUSTED_WITH_HANDOFF — TASK INCOMPLETE]",
            ("Repeated immutable security denial: "
             f"{self.consecutive_policy_denials} identical rejected proposals. "
             "The blocked operation was never executed."
             if self.consecutive_policy_denials >= POLICY_REPEAT_LIMIT else
             "The tool recovery hard ceiling was reached after "
             f"{self.consecutive_failures} consecutive unsuccessful attempts."),
            "No more tool execution is authorized for this turn.",
            "Most recent failed operation: " + (self.current_operation or "unknown"),
            "Last error: " + (self.last_error or "unknown"),
            "The following records come from host-observed tool outcomes. "
            "A reported success is not proof that a requested deliverable is correct.",
            "Last failed attempts:",
        ]
        for event in self.events[-10:]:
            lines.append(
                "  - #" + event["attempt"] + " " + event["operation"]
                + ": " + event["error"]
                + (" [call " + event["call_id"] + "]" if event["call_id"] else "")
            )
        lines.append("Reported successful tool calls:")
        if self.successful_calls:
            for event in self.successful_calls[-12:]:
                lines.append("  - " + event["operation"] + " [call "
                             + (event["call_id"] or "unknown") + "]")
        else:
            lines.append("  - None recorded by this recovery tracker.")
        return "\n".join(lines) + "\n\n"

    def handoff_instruction(self) -> str:
        return (
            "[JACK INTERNAL RECOVERY HANDOFF — NOT A NEW USER REQUEST]\n"
            "The kernel has exhausted its authorized tool-recovery attempts. "
            "Do not issue ANY tool calls. Produce a concise, usable handoff "
            "based on the user request, successful tool evidence, and the "
            "recorded failures. Clearly separate completed and verified work, "
            "attempted but unverified work, the exact blocker and failed "
            "approaches, files/artifacts still present, remaining work, and "
            "a practical next action for the next turn, without suggesting bypass, "
            "elevation, alternate access or retry of a security-denied target. Never claim success "
            "without tool evidence, and never invent results. Report the task "
            "as INCOMPLETE.\n"
            + self.host_report()
        )


class ToolRecoveryExhausted(Exception):
    """Internal control outcome: a terminal, useful handoff rather than HTTP 502."""

    def __init__(
        self, *, state: ToolRecoveryState,
        history: List[Dict[str, Any]], stage_key: str,
        secondary_system: str, usage: Dict[str, int],
        pending_state: Any = None,
    ) -> None:
        super().__init__("tool recovery exhausted; produce incomplete-turn handoff")
        self.state = state
        self.history = list(history)
        self.stage_key = stage_key
        self.secondary_system = secondary_system
        self.usage = dict(usage)
        self.pending_state = pending_state
