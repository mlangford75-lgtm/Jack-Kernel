"""Universal, turn-local tool recovery. Never grants tool execution authority.

All counters are host-owned. Failed external tools count on explicit reported
outcomes or narrowly recognized admitted-call error contracts; unknown results
are not guessed to be successes.
The same object is checkpointed across tool-result API requests.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import os
import re
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

SOFT_ATTEMPTS = 5
STRONG_ATTEMPTS = 15
HARD_ATTEMPTS = 25
POLICY_REPEAT_LIMIT = 3
_OPERATION_OBSERVATION_LIMIT = 64
_COMMAND_TOOLS = frozenset({
    "bash", "shell", "terminal", "command", "exec", "cmd",
    "powershell", "pwsh", "exec_command", "run_command",
    "execute_command", "shell_command", "terminal_command", "run_shell",
})
_UNSUPPORTED_SEPARATOR = "Executor reported an unsupported command separator (&&)."
_UNTERMINATED_QUOTE = "Executor reported an unterminated command string."
_UNSUPPORTED_HEREDOC = "Executor reported unsupported shell input-redirection syntax."
_INCOMPATIBLE_PARAMETER = "Executor reported an unsupported named command parameter."
_NULL_DEVICE_PATH = "Executor reported an incompatible null-device output path."
_SUBSYSTEM_LAUNCH_DENIED = "Executor reported access denied during subsystem instance creation."
_PYTHON_INSTALL_ALIAS = "Executor reported a Python installation alias instead of an interpreter."
_JUSTIFICATION_REQUIRES_PERMISSIONS = (
    "Executor rejected `justification` without explicit `sandbox_permissions`."
)


@lru_cache(maxsize=1)
def _core_tool_mappings():
    """Installed harness mappings are descriptive; never a grant or filter.

    Read only packaged mapping files, not a model-provided path. A missing or
    incompatible mapping simply leaves that candidate unrecognized. No raw
    mapping text or arbitrary descriptions enter model guidance.
    """
    out = []
    for harness in ("Pi", "Codex"):
        try:
            mapping = json.loads((Path(__file__).resolve().parent / harness /
                                  "core_tools.json").read_text(encoding="utf-8"))
        except (OSError, ValueError, UnicodeError):
            continue
        if not isinstance(mapping, dict):
            continue
        for capability in ("read", "write", "edit", "bash"):
            entries = mapping.get(capability)
            if not isinstance(entries, list):
                continue
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                name, properties = entry.get("name"), entry.get("properties")
                if (not isinstance(name, str)
                        or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", name)
                        or not isinstance(properties, dict) or not properties
                        or any(not isinstance(key, str)
                               or value not in ("string", "array")
                               for key, value in properties.items())):
                    continue
                out.append((capability, name, tuple(properties.items())))
    return tuple(out)


def core_tool_candidates(tools: Any) -> Dict[str, List[str]]:
    """Recognize matching actually projected native schemas for advice.

    Names/signatures identify candidates only, not proven semantics,
    executor binding, read-only authority, or permission to invoke.
    """
    result: Dict[str, List[str]] = {}
    if not isinstance(tools, list):
        return result
    from jack_responses_compat import (
        _TOOL_IDENTITY_FIELD, _NAMESPACE_KIND, _generic_namespace_identity,
    )
    for tool in tools:
        if not isinstance(tool, dict) or tool.get("type") != "function":
            continue
        fn = tool.get("function")
        if not isinstance(fn, dict):
            continue
        callable_name = fn.get("name")
        native_name = callable_name
        identity = tool.get(_TOOL_IDENTITY_FIELD)
        if isinstance(identity, str) and identity.startswith(_NAMESPACE_KIND):
            # Bound namespaced tools use a transport alias. Match a known
            # native member only after revalidating the exact reversible pair;
            # recommend its real callable alias, not a guessed bare name.
            try:
                namespace, member = json.loads(identity[len(_NAMESPACE_KIND):])
            except (TypeError, ValueError, RecursionError):
                continue
            if _generic_namespace_identity(namespace, member) != (callable_name, identity):
                continue
            native_name = member
        params = fn.get("parameters")
        props = params.get("properties") if isinstance(params, dict) else None
        if not isinstance(props, dict):
            continue
        for capability, name, fields in _core_tool_mappings():
            if native_name != name or not all(
                isinstance(props.get(key), dict) and props[key].get("type") == kind
                for key, kind in fields
            ):
                continue
            names = result.setdefault(capability, [])
            if callable_name not in names:
                names.append(callable_name)
    return result


def structured_recovery_advice(error: str, tools: Any, *, choice: Any = None) -> str:
    """Catalog-aware addition to shared recovery, never a new failure gate."""
    if error not in (_UNSUPPORTED_HEREDOC, _UNTERMINATED_QUOTE,
                     _INCOMPATIBLE_PARAMETER, _UNSUPPORTED_SEPARATOR):
        return ""
    from jack_responses_compat import _TOOL_IDENTITY_FIELD, bound_client_search_available
    candidates = core_tool_candidates(tools)
    parts = [capability.capitalize() + ": " + ", ".join(candidates[capability])
             for capability in ("read", "write", "edit") if candidates.get(capability)]
    advice = ""
    if parts:
        advice = (
            " If the intended operation is ordinary file work, the current projected "
            "catalog contains structured candidates (" + "; ".join(parts) + "). "
            "Prefer an appropriate one only if its actual schema and existing authority "
            "satisfy the task. Do not repeat a completed write or bypass a denied target."
        )
    if (not candidates.get("write") and "apply_patch" in candidates.get("edit", [])
            and any(isinstance(tool, dict) and tool.get(_TOOL_IDENTITY_FIELD) == "custom"
                    and isinstance(tool.get("function"), dict)
                    and tool["function"].get("name") == "apply_patch"
                    for tool in tools)):
        advice += (
            " For a new text file, the advertised native apply_patch Add File operation "
            "may avoid shell quoting or redirection when its patch semantics fit."
        )
    if (any(not candidates.get(capability) for capability in ("read", "write", "edit"))
            and bound_client_search_available(tools, choice=choice)):
        advice += (
            " If a needed structured file capability is not exposed, use the available "
            "client tool_search to look for it before attempting another incompatible "
            "shell operation. A match is not guaranteed and does not change permissions."
        )
    return advice


class ProjectedToolInventory:
    """Optional compact, request-owned description of the actual tool projection.

    The caller supplies Jack's already validated private storage root. No
    schema, permission, dispatch, or recovery decision consults this file.
    A missing inventory never prevents ordinary inference or native discovery.
    """

    def __init__(self, root: Path, *, runtime: str, lane: str, request: str,
                 harness: str, permits):
        self.scope = {"runtime": runtime, "lane": lane, "request": request, "harness": harness}
        scope_bytes = json.dumps(self.scope, sort_keys=True).encode("utf-8")
        self.path = root / ("tool-catalog-" + hashlib.sha256(scope_bytes).hexdigest() + ".json")
        self._permits = permits
        self._last: Optional[bytes] = None

    def clear(self) -> None:
        # Do not read or trust the existing file, even to compare its contents.
        self._last = None
        self.path.unlink(missing_ok=True)

    def publish(self, *, stage: str, tools: Any, surface: Dict[str, Any]) -> bool:
        """Publish only observed backend schemas, and preserve bound identities.

        A deferred client index is not asserted to be locally available. The
        existing adapter/checkpoint remains the exact source of callable schemas.
        """
        from jack_responses_compat import (
            _TOOL_IDENTITY_FIELD, backend_tool_catalog, bound_client_search_available,
        )
        projected = surface.get("tools")
        projected = projected if isinstance(projected, list) else []
        choice = surface.get("tool_choice")
        source = {}
        for tool in tools if isinstance(tools, list) else []:
            fn = tool.get("function") if isinstance(tool, dict) else None
            name = fn.get("name") if isinstance(fn, dict) else None
            if isinstance(name, str):
                source.setdefault(name, []).append(tool)
        forced = (choice.get("function") or {}).get("name") if (
            isinstance(choice, dict) and isinstance(choice.get("function"), dict)) else None
        discovery = bound_client_search_available(tools, projected=projected, choice=choice)
        entries = []
        for tool in projected:
            fn = tool.get("function") if isinstance(tool, dict) else None
            name = fn.get("name") if isinstance(fn, dict) else None
            if not isinstance(name, str) or not name:
                continue
            matching = source.get(name, [])
            verified = len(matching) == 1 and backend_tool_catalog(matching)[0] == tool
            bound = matching[0] if verified else backend_tool_catalog([tool])[0]
            identity = bound.get(_TOOL_IDENTITY_FIELD) if verified else None
            candidates = core_tool_candidates([bound])
            # Fingerprint the actual parameters, never publish defaults/schema
            # bodies or secret values embedded in an arbitrary schema.
            schema = json.dumps(fn.get("parameters"), ensure_ascii=True,
                                sort_keys=True, separators=(",", ":"), allow_nan=False)
            entry = {
                "name": name,
                "schema_sha256": hashlib.sha256(schema.encode("ascii")).hexdigest(),
                "state": ("restricted" if choice == "none" or (forced is not None and forced != name)
                          else "projected"),
                "core_candidates": [key for key, names in candidates.items() if name in names],
            }
            if isinstance(identity, str):
                entry["adapter_identity"] = identity
            description = fn.get("description")
            if isinstance(description, str) and description and self._permits(description):
                # Compact descriptive data only. Screen the full original first;
                # clipping a protected value must not bypass the privacy check.
                entry["description"] = " ".join(description.split())[:240]
            entries.append(entry)
        record = {"scope": self.scope, "stage": stage, "tool_choice": choice,
                  "native_discovery": "tool_search" if discovery else None,
                  "client_deferred_index": "client_owned_not_enumerated" if discovery else None,
                  "projected_schema_count": len(projected), "tools": entries,
                  "authoritative": False}
        if not self._permits(record):
            self.clear()
            return False
        data = (json.dumps(record, ensure_ascii=True, sort_keys=True,
                           separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
        if data == self._last:
            return True
        temporary = None
        try:
            # NamedTemporaryFile creates private files; atomic replace never
            # follows a previous catalog symlink to read or overwrite its target.
            with tempfile.NamedTemporaryFile(dir=self.path.parent, prefix=".tool-catalog-",
                                             delete=False) as handle:
                temporary = Path(handle.name)
                handle.write(data)
            os.replace(temporary, self.path)
            self._last = data
            return True
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)


def _reported_command_syntax_diagnostic(name: str, error: str) -> str:
    """Narrow reported parser diagnostics; never infer failure or authority."""
    if name not in _COMMAND_TOOLS:
        return ""
    if re.search(r"(?m)^The token '&&' is not a valid statement separator in this version\.\r?$", error):
        return _UNSUPPORTED_SEPARATOR
    if re.search(r"""(?m)^The string is missing the terminator: ['"]\.\r?$""", error):
        return _UNTERMINATED_QUOTE
    # Require the concrete executor diagnostics, not arbitrary source text
    # containing a redirection token or the word "error".
    if (re.search(r"(?m)^Missing file specification after redirection operator\.\r?$", error)
            and re.search(r"(?m)^The '<' operator is reserved for future use\.\r?$", error)
            and re.search(r"(?m)^\s*\+ FullyQualifiedErrorId : MissingFileSpecification\r?$", error)):
        return _UNSUPPORTED_HEREDOC
    if (re.search(r"(?m)^[^\r\n:]+ : A parameter cannot be found that matches parameter name '[^'\r\n]+'\.\r?$", error)
            and re.search(r"(?m)^\s*\+ FullyQualifiedErrorId : NamedParameterNotFound,Microsoft\.PowerShell\.Commands\.[A-Za-z]+Command\r?$", error)):
        return _INCOMPATIBLE_PARAMETER
    return ""

def _reported_command_diagnostic(name: str, error: str) -> str:
    """Recognize concrete reported command failures for advisory use only."""
    if name not in _COMMAND_TOOLS:
        return ""
    syntax = _reported_command_syntax_diagnostic(name, error)
    if syntax:
        return syntax
    # The shell's file-open diagnostic alone does not prove the caller
    # intended to discard output. Advice is conditional on that intent.
    if (re.search(r"(?im)^out-file : Could not find a part of the path '[a-z]:\\dev\\null'\.\r?$", error)
            and re.search(r"(?m)^\s*\+ FullyQualifiedErrorId : FileOpenFailure,Microsoft\.PowerShell\.Commands\.OutFileCommand\r?$", error)):
        return _NULL_DEVICE_PATH
    # Recognize the exact plain and NUL-interleaved diagnostic observed
    # from the executor. Never globally strip NULs or decode arbitrary
    # returned data; the original accepted result is retained verbatim.
    launch_error = "Error code: Bash/Service/CreateInstance/E_ACCESSDENIED"
    if (re.search(r"(?m)^" + re.escape(launch_error) + r"\r?$", error)
            or re.search(r"(?:\A|\n\x00)" + re.escape("".join(ch + "\x00" for ch in launch_error))
                         + r"(?=\Z|\r\x00|\n\x00)", error)):
        return _SUBSYSTEM_LAUNCH_DENIED
    if re.search(
            r"(?m)^Python was not found; run without arguments to install from the Microsoft Store, "
            r"or disable this shortcut from Settings > Apps > Advanced app settings > App execution aliases\.\r?$",
            error):
        return _PYTHON_INSTALL_ALIAS
    from jack_tool_outcomes import reported_parameter_rejection
    if reported_parameter_rejection(name, error):
        return _JUSTIFICATION_REQUIRES_PERMISSIONS
    return ""


PROCESS_LAUNCH_REJECTION_ADVICE = (
    "The executor reported that native process creation was rejected. "
    "Do not repeat the same invocation unchanged or use terminal input "
    "for a process that was not established. Use another advertised "
    "authorized capability only if it satisfies the task without "
    "bypassing a denied operation. Otherwise report the executor "
    "limitation and preserve completed evidence."
)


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
    # Advisory only. Each entry is scoped to one represented operation and
    # records reported failures, not a finding of no substantive progress.
    operation_observations: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    operation_observation_clock: int = 0
    # Separate bounded evidence observations never reset or evict failure tracking.
    unchanged_return_observations: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    def observe_operation_batch(self, observations: Dict[str, Dict[str, Any]]) -> str:
        """Observe accepted outcomes without inferring parallel execution order.

        Unrelated successes never erase an observation. A success for the
        same represented operation clears it; a mixed success/failure for
        that operation does not establish a chronological repeat streak.
        Non-failed returns with identical represented operation, outcome and
        evidence can separately warrant advisory guidance, without asserting
        execution success, lack of progress or physical effects.
        This method cannot exhaust recovery or change policy authority.
        """
        level = 0
        return_level = 0
        for key, batch in sorted(observations.items()):
            if "returned" in batch:
                # Count at most one observation per admitted batch. Different
                # or unavailable results, including mixed failed returns,
                # cannot establish a stable evidence pattern.
                digests = set(batch["returned"])
                if len(digests) == 1 and None not in digests:
                    digest = next(iter(digests))
                    self.operation_observation_clock += 1
                    prior_return = self.unchanged_return_observations.get(key, {})
                    count = (prior_return.get("count", 0) + 1
                             if digest == prior_return.get("digest") else 1)
                    previous_return_level = prior_return.get("level", 0)
                    current_return_level = (2 if count >= STRONG_ATTEMPTS else
                                            1 if count >= SOFT_ATTEMPTS else 0)
                    self.unchanged_return_observations[key] = {
                        "digest": digest, "count": count,
                        "level": max(previous_return_level, current_return_level),
                        "last_seen": self.operation_observation_clock,
                    }
                    if current_return_level > previous_return_level:
                        return_level = max(return_level, current_return_level)
                    if len(self.unchanged_return_observations) > _OPERATION_OBSERVATION_LIMIT:
                        oldest = min(self.unchanged_return_observations, key=lambda item: (
                            self.unchanged_return_observations[item]["last_seen"], item))
                        del self.unchanged_return_observations[oldest]
                else:
                    # Ambiguous or failed returns break this evidence sequence;
                    # reported failures are handled by the unchanged path below.
                    self.unchanged_return_observations.pop(key, None)
            if batch["success"]:
                self.operation_observations.pop(key, None)
                continue
            errors = batch["errors"]
            if not errors:
                continue
            self.operation_observation_clock += 1
            prior = self.operation_observations.get(key, {})
            failures = prior.get("failures", 0) + len(errors)
            # Exact full reported error fingerprint, not the truncated
            # diagnostic string or a lossy normalization. Count at most
            # one repeat observation per batch, not per parallel result.
            digests = {hashlib.sha256(str(error).encode("utf-8", "surrogatepass")).hexdigest()
                       for error in errors}
            digest = next(iter(digests)) if len(digests) == 1 else ""
            repeats = (prior.get("repeats", 0) + 1
                       if digest and digest == prior.get("error") else int(bool(digest)))
            previous_level = prior.get("level", 0)
            current_level = (2 if failures >= STRONG_ATTEMPTS or repeats >= 6 else
                             1 if failures >= SOFT_ATTEMPTS or repeats >= 3 else 0)
            self.operation_observations[key] = {
                "failures": failures, "error": digest, "repeats": repeats,
                "level": max(previous_level, current_level),
                "last_seen": self.operation_observation_clock,
            }
            if current_level > previous_level:
                level = max(level, current_level)
            if len(self.operation_observations) > _OPERATION_OBSERVATION_LIMIT:
                oldest = min(self.operation_observations, key=lambda item: (
                    self.operation_observations[item]["last_seen"], item))
                del self.operation_observations[oldest]
        if not level and not return_level:
            return ""
        notices = []
        if level:
            notices.append(
                "A represented operation has repeatedly reported failure despite other "
                "tool activity. Reassess the underlying cause and relevant state before "
                "repeating an unsuccessful method. Equal errors alone do not establish "
                "that your work has stalled. Continue any viable authorized approach "
                "and preserve completed work."
            )
        if return_level:
            notices.append(
                "A represented operation has repeatedly returned the same evidence. "
                "Reassess whether more repetition will advance the task; consider "
                "another authorized approach where useful. Unchanged evidence does not "
                "establish a failure or stall. Continue necessary inspection, polling "
                "or verification, and preserve completed work."
            )
        if max(level, return_level) == 2:
            notices.append(
                "If no viable authorized method remains, preserve completed work and "
                "record the unresolved blocker, supported progress and what is needed "
                "next. Do not fabricate completion or bypass security restrictions."
            )
        return "Jack Kernel Message: Operational Recovery Guidance. " + " ".join(notices)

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
        from jack_tool_outcomes import PROCESS_LAUNCH_REJECTION, reported_process_launch_rejection
        raw_error = str(error or "unspecified failure").strip()
        name = operation.split(":", 1)[0]
        # Inspect the complete reported failure before truncating its diagnostic
        # presentation. The original accepted tool evidence remains unchanged.
        diagnostic = (_reported_command_diagnostic(name, raw_error)
                      if not policy_denial else "")
        self.last_error = (PROCESS_LAUNCH_REJECTION
                           if reported_process_launch_rejection(name, raw_error)
                           else diagnostic or raw_error[:500])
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
        if (self.events and self.same_operation_failures in (1, 2)):
            from jack_tool_outcomes import PROCESS_LAUNCH_REJECTION
            last = self.events[-1]
            if (last["operation"].split(":", 1)[0] == "exec_command"
                    and last["error"] == PROCESS_LAUNCH_REJECTION):
                return PROCESS_LAUNCH_REJECTION_ADVICE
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
            if name in _COMMAND_TOOLS:
                error = last["error"]
                if error == _UNSUPPORTED_SEPARATOR:
                    return (
                        "The executor reported that its command interpreter does not "
                        "support the && separator in this invocation. Do not repeat "
                        "the command unchanged. Use the actual interpreter's supported "
                        "syntax or separate authorized calls; when a later action depends "
                        "on earlier success, check that outcome before continuing. "
                        "Preserve completed work and do not bypass a denied operation."
                    )
                if error == _UNTERMINATED_QUOTE:
                    return (
                        "The executor reported an unterminated command string. "
                        "Correct the quoting for the actual command interpreter and "
                        "avoid unnecessary nested shell invocations. Use simpler "
                        "authorized calls where they satisfy the task. Do not repeat "
                        "the malformed command unchanged or bypass a denied operation. "
                        "Preserve completed work."
                    )
                if error == _UNSUPPORTED_HEREDOC:
                    return (
                        "The executor rejected input redirection/heredoc syntax. "
                        "Use a structured file operation if genuinely available, or "
                        "the actual interpreter's supported literal input syntax. "
                        "Do not repeat the malformed command unchanged. Preserve completed "
                        "work and do not bypass a denied operation."
                    )
                if error == _INCOMPATIBLE_PARAMETER:
                    return (
                        "The executor reported an unsupported command parameter. "
                        "Check the actual interpreter and command/alias contract. "
                        "A failed verification command does not prove an earlier "
                        "write failed. Inspect the current result before retrying "
                        "any write; preserve completed work and do not bypass a denial."
                    )
                if error == _NULL_DEVICE_PATH:
                    return (
                        "The executor reported an output redirection failure at a path "
                        "corresponding to /dev/null. If the intent is to discard output, "
                        "use the actual interpreter's supported null sink (for PowerShell, "
                        "$null or Out-Null), or omit unnecessary redirection. Do not create "
                        "the missing path merely to silence output. Preserve relevant "
                        "diagnostics and completed work."
                    )
                if error == _SUBSYSTEM_LAUNCH_DENIED:
                    return (
                        "The executor reported access denied while creating a subsystem "
                        "instance. Repeating the same launch is unlikely to help. Do not "
                        "elevate privileges, disable restrictions or seek alternate access "
                        "to a denied resource. If the task does not require that subsystem, "
                        "use an already available authorized capability for the original "
                        "task; otherwise report the limitation. Preserve completed work."
                    )
                launcher_error = re.compile(
                    r"(?i)(?:\b(?:python3?|py)(?:\.exe)?\s*:\s*command not found|"
                    r"['\u2018]?(?:python3?|py)(?:\.exe)?['\u2019]?\s+is not recognized as (?:an internal|the name of)|"
                    r"\bpython was not found\b)"
                )
                if error == _PYTHON_INSTALL_ALIAS:
                    return (
                        "The executor reported an installation alias rather than a usable "
                        "Python interpreter. Check for an already installed compatible "
                        "interpreter in this executor, for example python or py if available. "
                        "Do not invoke the store shortcut without arguments, install software "
                        "or change global aliases merely to recover this invocation. "
                        "If the required interpreter is unavailable, report the prerequisite."
                    )
                if error == _JUSTIFICATION_REQUIRES_PERMISSIONS:
                    return (
                        "The executor rejected the tool call because `justification` was "
                        "supplied without explicit `sandbox_permissions`. For ordinary "
                        "sandboxed commands, omit `justification` and retry the command. "
                        "Do not request unsandboxed or escalated permissions merely to "
                        "satisfy `justification`. Only supply `sandbox_permissions` if the "
                        "task genuinely requires elevated access within existing authority."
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
                "Repeated failures have been reported. Strongly reconsider "
                "the method, inspect the last real tool errors, and try a different "
                "authorized approach where appropriate. Preserve all successful "
                "results. If no viable authorized method remains, record the unresolved "
                "blocker, supported progress and what is needed next. Do not fabricate "
                "completion. Never bypass a security denial."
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
            "A reported success is not proof that a requested deliverable is correct. "
            "A reported failure is not proof that no external effect occurred.",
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
