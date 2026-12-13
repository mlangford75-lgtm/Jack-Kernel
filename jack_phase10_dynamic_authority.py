"""Process-local pending-tool authority. Call only under the Kernel's existing resume lock.

This is not general interpreter attestation. The sealed call index detects a lost,
substituted or altered pending binding without trusting mutable state to find it.
"""
import copy
import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass
from types import MappingProxyType

from jack_tool_recovery import ToolRecoveryState


class DynamicAuthorityUnavailable(RuntimeError):
    pass


def _ids(value):
    if type(value) is not tuple or any(type(x) is not str or not x or x != x.strip() for x in value):
        raise DynamicAuthorityUnavailable("pending authority unavailable")
    if len(set(value)) != len(value):
        raise DynamicAuthorityUnavailable("pending authority unavailable")
    return value


def _recovery_material(tracker):
    if tracker is None:
        return None
    if type(tracker) is not ToolRecoveryState or type(tracker.seen_tool_ids) is not set:
        raise DynamicAuthorityUnavailable("pending recovery authority unavailable")
    if any(type(value) is not str for value in tracker.seen_tool_ids):
        raise DynamicAuthorityUnavailable("pending recovery authority unavailable")
    return {
        "consecutive_failures": tracker.consecutive_failures,
        "same_operation_failures": tracker.same_operation_failures,
        "current_operation": tracker.current_operation,
        "last_error": tracker.last_error,
        "exhausted": tracker.exhausted,
        "events": tracker.events,
        "successful_calls": tracker.successful_calls,
        "seen_tool_ids": sorted(tracker.seen_tool_ids),
        "policy_denial_key": tracker.policy_denial_key,
        "consecutive_policy_denials": tracker.consecutive_policy_denials,
        "last_policy_denial": tracker.last_policy_denial,
        "native_edit_target": tracker.native_edit_target,
        "native_edit_streak": tracker.native_edit_streak,
        "native_edit_advisory_due": tracker.native_edit_advisory_due,
    }


def _material(state, context_type):
    expected = _ids(state.expected_tool_call_ids)
    withheld = _ids(state.withheld_tool_call_ids)
    if not expected or set(expected).intersection(withheld):
        raise DynamicAuthorityUnavailable("pending authority unavailable")
    calls = {}
    for message in reversed(state.history):
        if isinstance(message, dict) and isinstance(message.get("tool_calls"), list):
            for call in message["tool_calls"]:
                if isinstance(call, dict):
                    call_id = str(call.get("id") or "").strip()
                    if call_id in expected:
                        calls.setdefault(call_id, call)
        if len(calls) == len(expected):
            break
    if set(calls) != set(expected):
        raise DynamicAuthorityUnavailable("pending authority unavailable")
    context = state.accepted_executor_context
    if context is not None:
        if context_type is None or type(context) is not context_type:
            raise DynamicAuthorityUnavailable("pending executor context unavailable")
        context = {name: getattr(context, name) for name in (
            "protocol_version", "runtime_id", "lane_id", "cwd", "platform",
            "adapter", "command_dialect",
        )}
        if (type(context["protocol_version"]) is not int or
                any(type(context[name]) is not str for name in (
                    "runtime_id", "lane_id", "cwd", "platform", "adapter")) or
                (context["command_dialect"] is not None and
                 type(context["command_dialect"]) is not str)):
            raise DynamicAuthorityUnavailable("pending executor context unavailable")
    if type(state.in_flight) is not bool:
        raise DynamicAuthorityUnavailable("pending authority unavailable")
    return json.dumps({
        "resume": state.resume_id, "stage": state.stage_key,
        "expected": expected, "withheld": withheld,
        "calls": calls, "results": state.accepted_tool_results,
        "history": state.history,
        "recovery": _recovery_material(getattr(state, "tool_recovery", None)),
        "context": context, "in_flight": state.in_flight,
        "created_at": state.created_at, "tools": state.tools,
        "tool_choice": state.tool_choice,
        "sequential_tools": getattr(state, "sequential_tools", False),
        "json_object_output": getattr(state, "json_object_output", False),
        "backend_binding": getattr(state, "backend_binding", None),
        "secondary_system": state.secondary_system,
        "debugging_run_id": state.debugging_run_id,
        "deferred_rejections": state.deferred_tool_rejection_errors,
        "deferred_policy_keys": getattr(state, "deferred_tool_policy_keys", ()),
        "deferred_retry_payload": getattr(state, "deferred_tool_retry_payload", None),
        "frozen_stage1_history": state.frozen_stage1_history,
        "frozen_stage1_answer": state.frozen_stage1_answer,
    }, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8", "surrogatepass")


@dataclass(frozen=True)
class _Entry:
    state: object
    resume_id: str
    expected: tuple
    withheld: tuple
    created_at: float
    in_flight: bool
    digest: bytes
    interrupted: bool = False


class PendingAuthority:
    def __init__(self, context_type=None):
        self._context_type = context_type
        self._key = secrets.token_bytes(32)
        self._entries = MappingProxyType({})
        self._current_entries = self._entries
        self._index_invalid = False
        self._invalid = set()

    def _verify_index(self):
        if self._entries is not self._current_entries:
            self._index_invalid = True
        if self._index_invalid:
            raise DynamicAuthorityUnavailable("pending authority index unavailable")

    def _replace_index(self, entries):
        self._verify_index()
        snapshot = MappingProxyType(entries)
        self._entries = self._current_entries = snapshot

    def _digest(self, state):
        try:
            return hmac.new(self._key, _material(state, self._context_type), hashlib.sha256).digest()
        except Exception:
            raise DynamicAuthorityUnavailable("pending authority unavailable") from None

    def register(self, state):
        self._verify_index()
        expected, withheld = _ids(state.expected_tool_call_ids), _ids(state.withheld_tool_call_ids)
        if id(state) in self._entries or any(e.resume_id == state.resume_id or
                set(e.expected).intersection(expected + withheld) or
                set(e.withheld).intersection(expected) for e in self._entries.values()):
            raise DynamicAuthorityUnavailable("pending authority already registered")
        entry = _Entry(state, state.resume_id, expected, withheld,
                       state.created_at, state.in_flight, self._digest(state))
        self._replace_index({**self._entries, id(state): entry})

    def verify(self, state, *, allow_interrupted=False):
        self._verify_index()
        key = id(state)
        entry = self._entries.get(key)
        if key in self._invalid or entry is None or entry.state is not state:
            raise DynamicAuthorityUnavailable("pending authority integrity unavailable")
        if not hmac.compare_digest(entry.digest, self._digest(state)):
            self._invalid.add(key)
            raise DynamicAuthorityUnavailable("pending authority integrity compromised")
        if entry.interrupted and not allow_interrupted:
            raise DynamicAuthorityUnavailable("pending transaction interrupted")

    def verify_request(self, ids, live):
        """Check only transactions selected by the incoming IDs or their sealed IDs."""
        self._verify_index()
        ids = set(ids)
        withheld = set()
        for entry in self._entries.values():
            if not ids.intersection(entry.expected + entry.withheld):
                continue
            self.verify(entry.state, allow_interrupted=True)
            if any(live.get(call_id) is not entry.state for call_id in entry.expected):
                self._invalid.add(id(entry.state))
                raise DynamicAuthorityUnavailable("pending binding integrity compromised")
            withheld.update(ids.intersection(entry.withheld))
            if entry.interrupted:
                # A terminal admission decision rejects every result for this
                # transaction, including siblings, until ordinary expiry.
                withheld.update(ids.intersection(entry.expected))
        for call_id in ids:
            if call_id in live and call_id not in withheld:
                state = live[call_id]
                self.verify(state)
                if call_id not in self._entries[id(state)].expected:
                    raise DynamicAuthorityUnavailable("pending binding integrity compromised")
        return withheld

    def interrupt(self, state):
        """Terminally invalidate an unaccepted batch under the resume lock.

        Retain its sealed IDs until normal expiry so delayed results cannot
        be mistaken for an ordinary continuation. Do not erase accepted facts.
        """
        self.verify(state)
        entry = self._entries[id(state)]
        if state.in_flight or state.accepted_tool_results is not None:
            raise DynamicAuthorityUnavailable("pending transaction already accepted")
        candidate = copy.copy(state)
        if hasattr(candidate, "deferred_tool_retry_payload"):
            candidate.deferred_tool_retry_payload = None
        successor = _Entry(state, entry.resume_id, entry.expected, entry.withheld,
                           entry.created_at, entry.in_flight, self._digest(candidate), True)
        if hasattr(state, "deferred_tool_retry_payload"):
            state.deferred_tool_retry_payload = None
        self._replace_index({**self._entries, id(state): successor})

    def transition(self, state, *, in_flight, accept=None, context=None, recovery=None):
        self.verify(state)
        entry = self._entries[id(state)]
        candidate = copy.copy(state)
        if accept is not None:
            if state.accepted_tool_results is not None:
                raise DynamicAuthorityUnavailable("pending authority already accepted")
            candidate.accepted_tool_results = copy.deepcopy(accept)
            candidate.accepted_executor_context = context
        if recovery is not None:
            if not state.in_flight or in_flight or type(recovery) is not ToolRecoveryState:
                raise DynamicAuthorityUnavailable("pending recovery settlement unavailable")
            candidate.tool_recovery = copy.deepcopy(recovery)
        candidate.in_flight = in_flight
        digest = self._digest(candidate)
        state.accepted_tool_results = candidate.accepted_tool_results
        state.accepted_executor_context = candidate.accepted_executor_context
        state.in_flight = candidate.in_flight
        if recovery is not None:
            state.tool_recovery = candidate.tool_recovery
        successor = _Entry(state, entry.resume_id, entry.expected,
            entry.withheld, entry.created_at, in_flight, digest)
        self._replace_index({**self._entries, id(state): successor})

    def freeze(self, state, history, answer):
        """Seal the completed Stage-1 checkpoint during its owned in-flight resume."""
        self.verify(state)
        entry = self._entries[id(state)]
        if (not state.in_flight or state.accepted_tool_results is None or
                state.frozen_stage1_history is not None or state.frozen_stage1_answer is not None or
                type(history) is not list or type(answer) is not str or not answer.strip()):
            raise DynamicAuthorityUnavailable("pending frozen checkpoint unavailable")
        candidate = copy.copy(state)
        candidate.frozen_stage1_history = copy.deepcopy(history)
        candidate.frozen_stage1_answer = answer
        if hasattr(candidate, "deferred_tool_retry_payload"):
            candidate.deferred_tool_retry_payload = None
        digest = self._digest(candidate)
        successor = _Entry(state, entry.resume_id, entry.expected, entry.withheld,
                           entry.created_at, entry.in_flight, digest)
        state.frozen_stage1_history = candidate.frozen_stage1_history
        state.frozen_stage1_answer = candidate.frozen_stage1_answer
        if hasattr(state, "deferred_tool_retry_payload"):
            state.deferred_tool_retry_payload = None
        self._replace_index({**self._entries, id(state): successor})

    def expire(self, cutoff, live):
        """Use sealed lifecycle facts rather than attacker-controlled expiry fields."""
        self._verify_index()
        stale = [entry for entry in self._entries.values()
                 if entry.created_at < cutoff and not entry.in_flight]
        for entry in stale:
            for call_id in entry.expected:
                if live.get(call_id) is entry.state:
                    live.pop(call_id, None)
            self.retire(entry.state)
        return len(stale)

    def retire(self, state):
        self._verify_index()
        entry = self._entries.get(id(state))
        if entry is not None and entry.state is state:
            self._replace_index({key: value for key, value in self._entries.items()
                                 if key != id(state)})
            self._invalid.discard(id(state))
            if hasattr(state, "deferred_tool_retry_payload"):
                state.deferred_tool_retry_payload = None
            return entry.expected
        return ()
