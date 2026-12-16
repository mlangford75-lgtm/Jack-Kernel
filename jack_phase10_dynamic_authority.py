"""Process-local pending-tool authority. Call only under the Kernel's existing resume lock.

This is not general interpreter attestation. The sealed call index detects a lost,
substituted or altered pending binding without trusting mutable state to find it.
"""
import copy
import hashlib
import logging
import hmac
import json
import secrets
import sqlite3
import time
import os
import socket
from contextlib import contextmanager
from dataclasses import dataclass, replace
from types import MappingProxyType

from jack_tool_recovery import ToolRecoveryState


class DynamicAuthorityUnavailable(RuntimeError):
    pass


class PendingTransactionExpired(DynamicAuthorityUnavailable):
    """An expired transaction is unavailable, not a security violation."""


_LOG = logging.getLogger(__name__)
_EXPIRY_RETRY_SECONDS = 30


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
        "operation_observations": tracker.operation_observations,
        "operation_observation_clock": tracker.operation_observation_clock,
        "unchanged_return_observations": tracker.unchanged_return_observations,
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
        "usage": getattr(state, "usage", {}),
        "durable_owner_attempt": getattr(state, "durable_owner_attempt", None),
        "restored_after_restart": getattr(state, "restored_after_restart", False),
        "durable_restore_boot": getattr(state, "durable_restore_boot", None),
        "durable_retry_accounting": getattr(state, "durable_retry_accounting", None),
        "interrupted_inference": getattr(state, "interrupted_inference", False),
        "debugging_run_id": state.debugging_run_id,
        # Debugger-only material. Preserve the existing seal format for
        # every non-Debugger/durable checkpoint.
        **({"debugging_user_request_json": state.debugging_user_request_json}
           if getattr(state, "debugging_user_request_json", None) is not None else {}),
        "deferred_rejections": state.deferred_tool_rejection_errors,
        "deferred_policy_keys": getattr(state, "deferred_tool_policy_keys", ()),
        "deferred_retry_payload": getattr(state, "deferred_tool_retry_payload", None),
        "frozen_stage1_history": state.frozen_stage1_history,
        "frozen_stage1_answer": state.frozen_stage1_answer,
        "frozen_stage1_usage": getattr(state, "frozen_stage1_usage", None),
    }, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8", "surrogatepass")


class DurablePendingStore:
    """Encrypted suspension and pre-dispatch acceptance records, not a second execution authority.

    The operator supplies a private, explicitly restricted directory and a
    distinct Fernet key. SQLite commits a record and all its call locators
    together. Accepted evidence can move to a new boot before dispatch or
    after an explicitly settled, transferable ledger is durably rearmed.
    An active or uncertain claimed record never renews allowance.
    The host must protect storage against external rollback.
    """
    def __init__(self, path, key, scope, permits, *, owner_dead=None):
        from cryptography.fernet import Fernet
        self._path = path
        self._cipher = Fernet(key.encode("ascii"))
        self._scope = hmac.new(key.encode("ascii"), scope, hashlib.sha256).hexdigest()
        self._locator_key = hmac.new(key.encode("ascii"), b"jack-pending-locator-v1",
                                     hashlib.sha256).digest()
        self._boot = secrets.token_hex(32)
        self._permits = permits
        self._owner_dead = owner_dead
        self._host = socket.gethostname()

    def _interrupted_owner_absent(self, record):
        """A different boot identifier is not evidence of process death."""
        state = record.get("state")
        pid = record.get("pid")
        return bool(record["status"] in {"accepted", "claimed", "frozen"}
                    and record["boot"] != self._boot
                    and record.get("host") == self._host
                    and type(pid) is int and pid > 0 and pid != os.getpid()
                    and self._owner_dead is not None
                    and self._owner_dead(pid) is True
                    and state is not None and state["results"] is not None)

    def _abrupt_conventional_retry(self, record):
        # Legacy/bounded attempts and retrospective work cannot grant
        # automatic restart inference, even when evidence is recoverable.
        return bool(record["status"] == "claimed"
                    and self._interrupted_owner_absent(record)
                    and record.get("dispatch_class") == "conventional_unmetered"
                    and record["state"]["frozen_stage1_history"] is None)

    def _locator(self, call_id):
        return hmac.new(self._locator_key, call_id.encode("utf-8", "surrogatepass"),
                        hashlib.sha256).hexdigest()

    @contextmanager
    def _transaction(self):
        db = None
        try:
            if self._path.is_symlink():
                raise ValueError("invalid durable state object")
            if not self._path.exists():
                try:
                    fd = os.open(self._path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                    os.close(fd)
                except FileExistsError:
                    pass
            if os.name != "nt" and self._path.stat().st_mode & 0o077:
                raise ValueError("durable state permissions")
            db = sqlite3.connect(str(self._path), timeout=5)
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS pending_records "
                       "(resume TEXT PRIMARY KEY, sealed BLOB NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS pending_calls "
                       "(locator TEXT PRIMARY KEY, resume TEXT NOT NULL "
                       "REFERENCES pending_records(resume) ON DELETE CASCADE)")
            yield db
            db.commit()
        except BaseException as exc:
            if db is not None:
                db.rollback()
            if not isinstance(exc, Exception):
                raise
            raise DynamicAuthorityUnavailable("durable pending state unavailable") from None
        finally:
            if db is not None:
                db.close()

    def _seal(self, record):
        return self._cipher.encrypt(json.dumps(record, sort_keys=True,
                                     separators=(",", ":"), allow_nan=False).encode("utf-8"))

    def _open(self, resume, sealed):
        record = json.loads(self._cipher.decrypt(sealed))
        if (record["scope"] != self._scope or record["resume"] != resume
                or record["status"] not in {"awaiting", "accepted", "claimed", "frozen",
                                            "retired", "retired_evidence", "retired_successor", "retired_terminal", "retired_incomplete", "interrupted"}):
            raise ValueError("durable owner or state mismatch")
        _ids(tuple(record["expected"]))
        _ids(tuple(record["withheld"]))
        if set(record["expected"]).intersection(record["withheld"]):
            raise ValueError("durable call overlap")
        return record

    def publish(self, material, *, predecessor=None, predecessor_target_index=None):
        state = json.loads(material.decode("utf-8", "surrogatepass"))
        persist_successor = self._permits(state)
        if not persist_successor and predecessor is None:
            return False
        if state["in_flight"] or state["results"] is not None or state["frozen_stage1_history"] is not None:
            raise DynamicAuthorityUnavailable("invalid durable suspension")
        record = {"scope": self._scope, "boot": self._boot, "resume": state["resume"],
                  "pid": os.getpid(), "host": self._host,
                  "expected": state["expected"], "withheld": state["withheld"],
                  "created": state["created_at"], "status": "awaiting", "state": state}
        with self._transaction() as db:
            prior_record = None
            if predecessor is not None:
                row = db.execute("SELECT sealed FROM pending_records WHERE resume=?",
                                 (predecessor,)).fetchone()
                if row is None:
                    raise ValueError("durable predecessor missing")
                prior_record = self._open(predecessor, row[0])
                if (prior_record["boot"] != self._boot
                        or prior_record["status"] != "claimed"
                        or (prior_record["state"] is not None
                            and prior_record["state"]["results"] is None)):
                    raise ValueError("durable predecessor ownership changed")
            if persist_successor:
                for call in record["expected"] + record["withheld"]:
                    locator = self._locator(call)
                    prior = db.execute(
                        "SELECT r.resume,r.sealed FROM pending_calls c JOIN pending_records r "
                        "ON c.resume=r.resume WHERE c.locator=?", (locator,)).fetchone()
                    if prior is not None:
                        old = self._open(*prior)
                        if old["created"] >= time.time() - 6 * 60 * 60:
                            raise ValueError("durable call collision")
                        db.execute("DELETE FROM pending_records WHERE resume=?", (prior[0],))
                db.execute("INSERT INTO pending_records VALUES(?,?)",
                           (record["resume"], self._seal(record)))
                db.executemany("INSERT INTO pending_calls VALUES(?,?)",
                               [(self._locator(call), record["resume"])
                                for call in record["expected"] + record["withheld"]])
            if prior_record is not None:
                # Retire the predecessor before releasing the successor.
                # If the successor is privacy-ineligible, do not persist it;
                # independently eligible predecessor evidence still survives.
                # A durable successor and retirement share one SQLite commit.
                # Never expose the new executable call through evidence recovery.
                prior_state = prior_record["state"]
                prior_record["status"] = "retired"
                prior_record["state"] = None
                if (prior_state is not None
                        and type(predecessor_target_index) is int
                        and 0 <= predecessor_target_index < len(prior_state["history"])):
                    target = prior_state["history"][predecessor_target_index]
                    if isinstance(target, dict) and target.get("role") == "user":
                        evidence = {field: prior_state[field] for field in (
                            "calls", "results", "stage", "usage")}
                        evidence.update(history=[target], frozen_stage1_answer=None,
                                        frozen_stage1_history=None, frozen_stage1_usage=None)
                        if self._permits(evidence):
                            prior_record["status"] = ("retired_successor" if persist_successor
                                                      else "retired_incomplete")
                            prior_record["state"] = evidence
                db.execute("UPDATE pending_records SET sealed=? WHERE resume=?",
                           (self._seal(prior_record), predecessor))
        return persist_successor

    def _exact_record(self, db, ids):
        rows = {}
        for call in ids:
            row = db.execute(
                "SELECT r.resume,r.sealed FROM pending_calls c JOIN pending_records r "
                "ON c.resume=r.resume WHERE c.locator=?", (self._locator(call),)).fetchone()
            if row is not None:
                rows[row[0]] = self._open(*row)
        if not rows:
            return None
        if len(rows) != 1:
            raise ValueError("multiple durable suspensions")
        record = next(iter(rows.values()))
        if record["created"] < time.time() - 6 * 60 * 60:
            return None
        if (len(ids) != len(set(ids)) or set(ids) != set(record["expected"])):
            raise ValueError("durable frontier mismatch")
        return record

    def load(self, ids):
        with self._transaction() as db:
            record = self._exact_record(db, ids)
            if record is None:
                return None
            abrupt = self._abrupt_conventional_retry(record)
            if ((record["status"] not in {"awaiting", "accepted", "frozen"} and not abrupt)
                    or record["boot"] == self._boot or record["state"] is None):
                raise ValueError("durable suspension not recoverable")
            # A load is observational. Ownership changes only in the atomic
            # claim transaction after caller evidence has been corroborated.
            return {**record["state"], "_restore_boot": record["boot"],
                    "_abrupt_conventional": abrupt}

    def load_interrupted_evidence(self, ids):
        """Read authenticated work, not an executable suspension.

        Never register, claim, settle, change boot ownership or reopen the
        generation ledger here. The ordinary load/claim fence is unchanged.
        A complete exact frontier can retrieve a still-retained record of a
        demonstrably absent owner, or an explicitly evidence-only retirement.
        The successor's delivery and execution status are not inferred.
        """
        with self._transaction() as db:
            record = self._exact_record(db, ids)
            if record is None:
                return None
            retired = record["status"] in {"retired_evidence", "retired_successor", "retired_terminal", "retired_incomplete"}
            if not retired and not self._interrupted_owner_absent(record):
                raise ValueError("interrupted evidence unavailable")
            state = record["state"]
            if (state is None or state["results"] is None or not self._permits(state)):
                raise ValueError("interrupted evidence unavailable")
            # Return only the material needed for host corroboration and
            # evidence projection. Deliberately omit all resume/accounting
            # controls, system framing, tool catalog and ownership fields.
            return {**{field: state[field] for field in (
                "history", "calls", "results", "stage", "usage",
                "frozen_stage1_answer", "frozen_stage1_history",
                "frozen_stage1_usage")},
                "terminal_answer": state.get("terminal_answer") if record["status"] == "retired_terminal" else None,
                "incomplete_handoff": state.get("incomplete_handoff") if record["status"] == "retired_incomplete" else None,
                # Host-only corroboration of the independently published H.
                "_handoff_owner_attempt": state.get("durable_owner_attempt")
                if record["status"] == "retired_incomplete" else None,
                "committed_wire": state.get("committed_wire"),
                "_evidence_disposition": (
                    "retired_successor_published" if record["status"] == "retired_successor"
                    else "retired_native_terminal" if record["status"] == "retired_terminal"
                    else "retired_incomplete_evidence" if record["status"] == "retired_incomplete"
                    else "retired_frozen_answer" if retired else "interrupted_owner_absent")}


    def read_committing_evidence(self, ids, resume, stage1_attempt, answer):
        """Read back the owned encrypted frozen frontier for K8 eligibility.

        No admission, claim, accounting, state transition or retention renewal.
        The ordinary evidence-only recovery path must still succeed after the
        turn commits. An absent/expired or privacy-ineligible record is not proof.
        """
        with self._transaction() as db:
            record = self._exact_record(db, ids)
            if record is None:
                return None
            state = record["state"]
            if (record["resume"] != resume or record["boot"] != self._boot
                    # Stage 2 reacquires the already frozen checkpoint and
                    # transitions its durable dispatch status to claimed.
                    # Frozen answer, history and owner attempt remain mandatory.
                    or record["status"] not in {"frozen", "claimed"} or state is None
                    or state.get("durable_owner_attempt") != stage1_attempt
                    or state.get("frozen_stage1_answer") != answer
                    or not state.get("frozen_stage1_history")
                    or state.get("results") is None or not self._permits(state)):
                return None
            return {field: state[field] for field in ("history", "calls", "results")}

    def seal_committed_wire(self, resume, stage1_attempt, turn_id, answer, wire, usage):
        """Retain eligible exact public wire before its journal commit.
        This field is evidence only; it cannot authorize any retry.
        """
        if (type(answer) is not str or not answer.strip() or type(wire) is not str
                or not wire.strip() or type(usage) is not dict or not stage1_attempt
                or type(turn_id) is not str or not turn_id.startswith("jack-turn-")):
            raise DynamicAuthorityUnavailable("invalid completed wire evidence")
        with self._transaction() as db:
            row = db.execute("SELECT sealed FROM pending_records WHERE resume=?",
                             (resume,)).fetchone()
            if row is None:
                return False
            record = self._open(resume, row[0])
            state = record["state"]
            if (record["boot"] != self._boot or record["status"] not in {"claimed", "frozen"}
                    or record["created"] < time.time() - 6 * 60 * 60
                    or state is None or state["results"] is None
                    or state.get("durable_owner_attempt") != stage1_attempt
                    or state.get("frozen_stage1_answer") != answer):
                return False
            artifact = {"turn_id": turn_id, "stage1_attempt": stage1_attempt,
                        "content": wire, "usage": usage}
            prior = state.get("committed_wire")
            if prior is not None:
                return prior == artifact
            candidate = {**state, "committed_wire": artifact}
            if not self._permits(candidate):
                return False
            record["state"] = candidate
            db.execute("UPDATE pending_records SET sealed=? WHERE resume=?",
                       (self._seal(record), resume))
            return True

    def attach_incomplete_handoff(self, resume, stage1_attempt, wire, host_report):
        """Attach screened H to an already retired owned evidence record.

        No new locator, generation grant, or replacement of existing H.
        """
        if (type(wire) is not str or not wire.strip() or type(host_report) is not str
                or not wire.startswith(host_report)):
            raise DynamicAuthorityUnavailable("invalid incomplete handoff evidence")
        with self._transaction() as db:
            row = db.execute("SELECT sealed FROM pending_records WHERE resume=?",
                             (resume,)).fetchone()
            if row is None:
                return False
            record = self._open(resume, row[0])
            state = record["state"]
            if (record["boot"] != self._boot or record["status"] != "retired_incomplete"
                    or record["created"] < time.time() - 6 * 60 * 60
                    or state is None or state["results"] is None
                    or not stage1_attempt or state.get("durable_owner_attempt") != stage1_attempt):
                return False
            handoff = {"content": wire, "host_report_chars": len(host_report)}
            prior = state.get("incomplete_handoff")
            if prior is not None:
                return prior == handoff
            candidate = {**state, "incomplete_handoff": handoff}
            if not self._permits(candidate):
                return False
            record["state"] = candidate
            db.execute("UPDATE pending_records SET sealed=? WHERE resume=?",
                       (self._seal(record), resume))
            return True

    def claim(self, resume, material, *, new_accept, transfer_from=None):
        state = json.loads(material.decode("utf-8", "surrogatepass"))
        if not state["in_flight"] or state["results"] is None:
            raise DynamicAuthorityUnavailable("invalid durable acceptance")
        with self._transaction() as db:
            row = db.execute("SELECT sealed FROM pending_records WHERE resume=?",
                             (resume,)).fetchone()
            if row is None:
                raise ValueError("durable suspension missing")
            record = self._open(resume, row[0])
            own = record["boot"] == self._boot
            transfer = transfer_from is not None and record["boot"] == transfer_from
            if new_accept:
                if record["status"] != "awaiting" or not (own or transfer):
                    raise ValueError("durable acceptance ownership changed")
            elif own and record["status"] in {"accepted", "claimed", "frozen"}:
                # Same-process transport retry keeps the live generation ledger.
                return
            elif ((record["status"] not in {"accepted", "frozen"}
                   and not (state.get("interrupted_inference") is True
                            and self._abrupt_conventional_retry(record)))
                  or not transfer or record["state"] is None
                  or (record["state"].get("interrupted_inference", False)
                      and state.get("interrupted_inference") is not True)
                  or any(record["state"].get(field) != state.get(field) for field in (
                      "results", "context", "frozen_stage1_history",
                      "frozen_stage1_answer", "frozen_stage1_usage",
                      "durable_retry_accounting"))):
                raise ValueError("durable acceptance not recoverable")
            if record["status"] != "frozen":
                record["status"] = "accepted"
            record["boot"] = self._boot
            record["pid"] = os.getpid()
            record["host"] = self._host
            record["state"] = state if self._permits(state) else None
            db.execute("UPDATE pending_records SET sealed=? WHERE resume=?",
                       (self._seal(record), resume))

    def rearm_settled(self, resume, material):
        """Reopen transfer only after the current request has settled.

        The kernel supplies a detached accounting snapshot, not a live budget
        object. Neither a stale boot nor an uncertain claimed record can
        reopen its own execution authority through this transition.
        """
        state = json.loads(material.decode("utf-8", "surrogatepass"))
        if (state["in_flight"] or state["results"] is None
                or state["frozen_stage1_history"] is not None
                or state.get("durable_retry_accounting") is None):
            raise DynamicAuthorityUnavailable("invalid durable retry settlement")
        if not self._permits(state):
            return False
        with self._transaction() as db:
            row = db.execute("SELECT sealed FROM pending_records WHERE resume=?",
                             (resume,)).fetchone()
            if row is None:
                raise ValueError("durable suspension missing")
            record = self._open(resume, row[0])
            if (record["boot"] != self._boot
                    or record["status"] not in {"accepted", "claimed"}
                    or record["state"] is None
                    or any(record["state"].get(field) != state.get(field)
                           for field in ("results", "context", "history", "stage"))):
                raise ValueError("durable retry ownership changed")
            record["status"] = "accepted"
            record["state"] = state
            db.execute("UPDATE pending_records SET sealed=? WHERE resume=?",
                       (self._seal(record), resume))
        return True

    def start_inference(self, resume):
        """Fence dispatch before any receiving stage changes lifecycle or runs."""
        with self._transaction() as db:
            row = db.execute("SELECT sealed FROM pending_records WHERE resume=?",
                             (resume,)).fetchone()
            if row is None:
                raise ValueError("durable suspension missing")
            record = self._open(resume, row[0])
            if (record["boot"] != self._boot
                    or record["status"] not in {"accepted", "claimed", "frozen"}):
                raise ValueError("durable dispatch ownership changed")
            if record["status"] == "claimed":
                return
            record["status"] = "claimed"
            record["dispatch_class"] = None
            db.execute("UPDATE pending_records SET sealed=? WHERE resume=?",
                       (self._seal(record), resume))

    def note_dispatch(self, resume, *, conventional):
        """Record actual wire class before a backend request can start."""
        with self._transaction() as db:
            row = db.execute("SELECT sealed FROM pending_records WHERE resume=?",
                             (resume,)).fetchone()
            if row is None:
                raise ValueError("durable suspension missing")
            record = self._open(resume, row[0])
            if record["boot"] != self._boot or record["status"] != "claimed":
                raise ValueError("durable dispatch ownership changed")
            kind = ("conventional_unmetered" if conventional
                    and record.get("dispatch_class") in (None, "conventional_unmetered")
                    else "bounded_or_unknown")
            if record.get("dispatch_class") != kind:
                record["dispatch_class"] = kind
                db.execute("UPDATE pending_records SET sealed=? WHERE resume=?",
                           (self._seal(record), resume))

    def rebind_stage1_attempt(self, resume, previous, successor):
        """Carry an owned, accepted frontier across a host journal retry.

        Only the inference attempt changes. The accepted material, original
        task, generation accounting and current dispatch fence stay intact.
        """
        with self._transaction() as db:
            row = db.execute("SELECT sealed FROM pending_records WHERE resume=?",
                             (resume,)).fetchone()
            if row is None:
                raise ValueError("durable suspension missing")
            record = self._open(resume, row[0])
            if record["boot"] != self._boot or record["status"] != "claimed":
                raise ValueError("durable retry ownership changed")
            state = record["state"]
            if state is None:
                # Privacy-ineligible accepted material remains non-durable.
                return
            if (state["stage"] != "extended_initial" or state["results"] is None
                    or state["frozen_stage1_history"] is not None
                    or state.get("durable_owner_attempt") != previous):
                raise ValueError("durable retry attempt mismatch")
            candidate = {**state, "durable_owner_attempt": successor}
            if not self._permits(candidate):
                # Keep the existing screened evidence. The old attempt cannot
                # restore execution against the successor journal identity.
                return
            record["state"] = candidate
            db.execute("UPDATE pending_records SET sealed=? WHERE resume=?",
                       (self._seal(record), resume))

    def freeze(self, resume, material):
        """Publish completed A1 before any retrospective operation begins.

        The existing journal binds the answer fingerprint. This record owns
        the encrypted answer and history; it grants no execution authority.
        """
        state = json.loads(material.decode("utf-8", "surrogatepass"))
        if (state["stage"] != "extended_initial" or state["results"] is None
                or not state["in_flight"] or not state["frozen_stage1_answer"]
                or state["frozen_stage1_history"] is None):
            raise DynamicAuthorityUnavailable("invalid durable frozen answer")
        if not self._permits(state):
            return
        with self._transaction() as db:
            row = db.execute("SELECT sealed FROM pending_records WHERE resume=?",
                             (resume,)).fetchone()
            if row is None:
                raise ValueError("durable suspension missing")
            record = self._open(resume, row[0])
            if record["boot"] != self._boot or record["status"] != "claimed":
                raise ValueError("durable freeze ownership changed")
            record["status"] = "frozen"
            record["state"] = state
            db.execute("UPDATE pending_records SET sealed=? WHERE resume=?",
                       (self._seal(record), resume))

    def mark(self, resume, status, *, retain_frozen=False, terminal_answer=None,
             retain_incomplete=False):
        with self._transaction() as db:
            row = db.execute("SELECT sealed FROM pending_records WHERE resume=?",
                             (resume,)).fetchone()
            if row is None:
                raise ValueError("durable suspension missing")
            record = self._open(resume, row[0])
            if status not in {"retired", "interrupted"}:
                raise ValueError("invalid durable transition")
            if record["boot"] != self._boot:
                # Local expiry/cleanup must not erase a new boot's authority.
                if status == "retired" and terminal_answer is None and not retain_incomplete:
                    return
                raise ValueError("durable suspension ownership changed")
            if status == "interrupted" and record["status"] != "awaiting":
                raise ValueError("durable suspension already accepted")
            # Only an explicit answer-completion retirement may retain the
            # already sealed A1. Generic retirement (expiry, authority loss,
            # successor handoff) never grants a new retention entitlement.
            if status == "retired" and record["status"] in {
                    "retired_evidence", "retired_successor", "retired_terminal", "retired_incomplete"}:
                if terminal_answer is not None:
                    raise ValueError("durable terminal already retired")
                return
            state = record["state"]
            if terminal_answer is not None:
                # Atomically retain eligible authoritative answer bytes and
                # retire the executable frontier. Recovery is evidence only.
                if (status != "retired" or retain_frozen or record["status"] != "claimed"
                        or not isinstance(terminal_answer, dict)
                        or set(terminal_answer) != {"content", "finish_reason", "usage"}
                        or type(terminal_answer["content"]) is not str
                        or not terminal_answer["content"].strip()
                        or terminal_answer["finish_reason"] not in {
                            "stop", "length", "max_tokens", "max_output_tokens",
                            "content_filter", "operational_incomplete"}
                        or type(terminal_answer["usage"]) is not dict):
                    raise ValueError("invalid durable terminal evidence")
                # Claim may have screened the accepted result out of durable
                # storage. That is not a reason to reject normal completion.
                if state is None:
                    record["status"] = "retired"
                else:
                    if (state["stage"] != "thesis" or state["results"] is None
                            or state["frozen_stage1_history"] is not None):
                        raise ValueError("invalid durable terminal owner")
                    candidate = {**state, "terminal_answer": terminal_answer}
                    if self._permits(candidate):
                        record["status"] = "retired_terminal"
                        record["state"] = candidate
                    elif self._permits(state):
                        # A private terminal answer does not erase separately
                        # eligible accepted tool evidence.
                        record["status"] = "retired_incomplete"
                    else:
                        record["status"] = "retired"
                        record["state"] = None
            elif retain_incomplete:
                # Preserve only existing accepted evidence, never execution.
                if (status != "retired" or retain_frozen
                        or record["status"] not in {"claimed", "frozen", "accepted"}):
                    raise ValueError("invalid incomplete evidence retirement")
                if state is not None and state["results"] is not None and self._permits(state):
                    record["status"] = "retired_incomplete"
                else:
                    record["status"] = "retired"
                    record["state"] = None
            elif status == "retired" and retain_frozen:
                if record["status"] not in {"claimed", "frozen"}:
                    raise ValueError("invalid frozen evidence retirement")
                if state is not None and state["results"] is not None and self._permits(state):
                    # A1 may have been privacy-ineligible when frozen. Keep
                    # only the already screened accepted evidence rather than
                    # deleting it merely because another artifact is absent.
                    record["status"] = (
                        "retired_evidence" if state.get("frozen_stage1_answer")
                        and state.get("frozen_stage1_history") else "retired_incomplete"
                    )
                else:
                    record["status"] = "retired"
                    record["state"] = None
            else:
                record["status"] = status
                record["state"] = None
            db.execute("UPDATE pending_records SET sealed=? WHERE resume=?",
                       (self._seal(record), resume))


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
    durable: bool = False
    expired: bool = False


class PendingAuthority:
    def __init__(self, context_type=None):
        self._context_type = context_type
        self._key = secrets.token_bytes(32)
        self._entries = MappingProxyType({})
        self._current_entries = self._entries
        self._index_invalid = False
        self._invalid = set()
        self._durable = None
        self._expiry_retry_after = 0.0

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

    def register(self, state, *, durable=False, restored=False, predecessor=None,
                 predecessor_target_index=None):
        self._verify_index()
        expected, withheld = _ids(state.expected_tool_call_ids), _ids(state.withheld_tool_call_ids)
        if id(state) in self._entries or any(e.resume_id == state.resume_id or
                set(e.expected).intersection(expected + withheld) or
                set(e.withheld).intersection(expected) for e in self._entries.values()):
            raise DynamicAuthorityUnavailable("pending authority already registered")
        digest = self._digest(state)
        if durable:
            if self._durable is None:
                raise DynamicAuthorityUnavailable("durable state not configured")
            if not restored:
                prior = self._entries.get(id(predecessor)) if predecessor is not None else None
                predecessor_id = None
                if prior is not None and prior.durable:
                    self.verify(predecessor)
                    if not predecessor.in_flight or predecessor.accepted_tool_results is None:
                        raise DynamicAuthorityUnavailable("durable predecessor not accepted")
                    predecessor_id = prior.resume_id
                durable = self._durable.publish(
                    _material(state, self._context_type), predecessor=predecessor_id,
                    predecessor_target_index=(predecessor_target_index
                                              if predecessor_id is not None else None))
        entry = _Entry(state, state.resume_id, expected, withheld,
                       state.created_at, state.in_flight, digest, durable=durable)
        self._replace_index({**self._entries, id(state): entry})

    def verify(self, state, *, allow_interrupted=False):
        self._verify_index()
        key = id(state)
        entry = self._entries.get(key)
        if key in self._invalid or entry is None or entry.state is not state:
            raise DynamicAuthorityUnavailable("pending authority integrity unavailable")
        if entry.expired:
            raise PendingTransactionExpired("pending transaction expired")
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
            if entry.expired:
                # Expiry already removed executable bindings. Retained sealed
                # IDs are a tombstone until durable retirement can be written.
                raise PendingTransactionExpired("pending transaction expired")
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
        digest = self._digest(candidate)
        if entry.durable:
            self._durable.mark(entry.resume_id, "interrupted")
        successor = _Entry(state, entry.resume_id, entry.expected, entry.withheld,
                           entry.created_at, entry.in_flight, digest, True, entry.durable)
        if hasattr(state, "deferred_tool_retry_payload"):
            state.deferred_tool_retry_payload = None
        self._replace_index({**self._entries, id(state): successor})

    def transition(self, state, *, in_flight, accept=None, context=None, recovery=None,
                   durable_retry_accounting=None):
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
        if durable_retry_accounting is not None:
            if (in_flight or not state.in_flight or state.accepted_tool_results is None
                    or state.frozen_stage1_history is not None):
                raise DynamicAuthorityUnavailable("pending retry settlement unavailable")
            if entry.durable:
                candidate.durable_retry_accounting = copy.deepcopy(durable_retry_accounting)
                # Validate the new seal before writing the durable record.
                self._digest(candidate)
                try:
                    written = self._durable.rearm_settled(
                        entry.resume_id, _material(candidate, self._context_type))
                except DynamicAuthorityUnavailable:
                    # The old record remains fenced. A storage problem must
                    # not discard the live process's eligible retry evidence.
                    written = False
                    _LOG.warning("Durable retry settlement unavailable; retaining live checkpoint")
                if not written:
                    candidate.durable_retry_accounting = state.durable_retry_accounting
        digest = self._digest(candidate)
        if entry.durable and in_flight:
            self._durable.claim(entry.resume_id, _material(candidate, self._context_type),
                                new_accept=accept is not None,
                                transfer_from=getattr(state, "durable_restore_boot", None))
        state.accepted_tool_results = candidate.accepted_tool_results
        state.accepted_executor_context = candidate.accepted_executor_context
        state.in_flight = candidate.in_flight
        if recovery is not None:
            state.tool_recovery = candidate.tool_recovery
        if hasattr(state, "durable_retry_accounting"):
            state.durable_retry_accounting = candidate.durable_retry_accounting
        successor = _Entry(state, entry.resume_id, entry.expected,
            entry.withheld, entry.created_at, in_flight, digest, durable=entry.durable)
        self._replace_index({**self._entries, id(state): successor})

    def start_inference(self, state):
        self.verify(state)
        entry = self._entries[id(state)]
        if not state.in_flight or state.accepted_tool_results is None:
            raise DynamicAuthorityUnavailable("pending inference not accepted")
        if entry.durable:
            self._durable.start_inference(entry.resume_id)

    def note_dispatch(self, state, *, conventional):
        entry = self._entries.get(id(state))
        if entry is None or not entry.durable:
            return
        self.verify(state)
        if not state.in_flight or state.accepted_tool_results is None:
            raise DynamicAuthorityUnavailable("pending inference not accepted")
        self._durable.note_dispatch(entry.resume_id, conventional=conventional)

    def rebind_stage1_attempt(self, state, previous, successor):
        self.verify(state)
        entry = self._entries[id(state)]
        if (not state.in_flight or state.accepted_tool_results is None
                or state.stage_key != "extended_initial"
                or state.frozen_stage1_history is not None
                or state.durable_owner_attempt != previous
                or not isinstance(successor, str) or not successor
                or previous == successor):
            raise DynamicAuthorityUnavailable("pending retry attempt unavailable")
        candidate = copy.copy(state)
        candidate.durable_owner_attempt = successor
        digest = self._digest(candidate)
        if entry.durable:
            self._durable.rebind_stage1_attempt(entry.resume_id, previous, successor)
        state.durable_owner_attempt = successor
        self._replace_index({**self._entries, id(state): replace(entry, digest=digest)})

    def freeze(self, state, history, answer, *, usage=None):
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
        if hasattr(candidate, "frozen_stage1_usage"):
            candidate.frozen_stage1_usage = copy.deepcopy(
                state.usage if usage is None else usage)
        if hasattr(candidate, "deferred_tool_retry_payload"):
            candidate.deferred_tool_retry_payload = None
        digest = self._digest(candidate)
        if entry.durable:
            self._durable.freeze(entry.resume_id, _material(candidate, self._context_type))
        successor = _Entry(state, entry.resume_id, entry.expected, entry.withheld,
                           entry.created_at, entry.in_flight, digest, durable=entry.durable)
        state.frozen_stage1_history = candidate.frozen_stage1_history
        state.frozen_stage1_answer = candidate.frozen_stage1_answer
        if hasattr(state, "frozen_stage1_usage"):
            state.frozen_stage1_usage = candidate.frozen_stage1_usage
        if hasattr(state, "deferred_tool_retry_payload"):
            state.deferred_tool_retry_payload = None
        self._replace_index({**self._entries, id(state): successor})

    def expire(self, cutoff, live):
        """Withdraw stale execution authority even if durable cleanup is unavailable.

        A failed store write retains a sealed, non-executable tombstone. It
        cannot be resumed or reused as a fresh call. Retry cleanup at a bounded
        cadence; ordinary requests and independent checkpoints do not depend
        on the successful retirement of unrelated expired transactions.
        """
        self._verify_index()
        stale = [entry for entry in self._entries.values()
                 if entry.expired or (entry.created_at < cutoff and not entry.in_flight)]
        expired = 0
        for entry in stale:
            if not entry.expired:
                entry = replace(entry, expired=True)
                self._replace_index({**self._entries, id(entry.state): entry})
                for call_id in entry.expected:
                    if live.get(call_id) is entry.state:
                        live.pop(call_id, None)
                expired += 1
            if entry.durable and time.monotonic() < self._expiry_retry_after:
                continue
            try:
                self.retire(entry.state)
            except DynamicAuthorityUnavailable:
                # The index itself is still mandatory authority. Only a
                # failure to retire this durable record may be deferred.
                self._verify_index()
                if not entry.durable:
                    raise
                self._expiry_retry_after = time.monotonic() + _EXPIRY_RETRY_SECONDS
                _LOG.warning("Expired durable tool checkpoint cleanup deferred; execution authority withdrawn")
        return expired

    def retire(self, state, *, retain_frozen=False, terminal_answer=None,
               retain_incomplete=False):
        self._verify_index()
        entry = self._entries.get(id(state))
        if entry is not None and entry.state is state:
            if entry.durable:
                if terminal_answer is not None:
                    self.verify(state)
                    if (not state.in_flight or state.accepted_tool_results is None
                            or state.stage_key != "thesis" or state.frozen_stage1_history is not None):
                        raise DynamicAuthorityUnavailable("pending terminal evidence unavailable")
                    self._durable.mark(entry.resume_id, "retired", terminal_answer=terminal_answer)
                elif retain_incomplete:
                    self.verify(state)
                    if not state.in_flight or state.accepted_tool_results is None:
                        raise DynamicAuthorityUnavailable("pending incomplete evidence unavailable")
                    self._durable.mark(entry.resume_id, "retired", retain_incomplete=True)
                elif retain_frozen:
                    self.verify(state)
                    self._durable.mark(entry.resume_id, "retired", retain_frozen=True)
                else:
                    self._durable.mark(entry.resume_id, "retired")
            self._replace_index({key: value for key, value in self._entries.items()
                                 if key != id(state)})
            self._invalid.discard(id(state))
            if hasattr(state, "deferred_tool_retry_payload"):
                state.deferred_tool_retry_payload = None
            return entry.expected
        return ()
