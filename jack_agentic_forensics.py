"""Jack Agentic's durable, host-owned forensic turn/attempt journal.

Only fingerprints and provenance are recorded; raw user/model contents, native
thinking, tool arguments and results never enter this database. Not a memory
retrieval system or a replacement for the caller's conversation history.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import sqlite3
import time
import uuid


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def attempt_id() -> str:
    return "jack-attempt-" + uuid.uuid4().hex


class ForensicConflict(RuntimeError):
    """Rejected ownership, state transition or stale attempt."""


class AgenticForensicJournal:
    """Persistent SQLite transition journal; records cannot synthesize model content."""

    def __init__(self, path=None, *, runtime_id=None, lane_id=None):
        if (runtime_id is None) != (lane_id is None):
            raise ValueError("forensic owner requires both runtime and lane")
        self.runtime_id = runtime_id
        self.lane_id = lane_id
        configured = path or os.environ.get("JACK_AGENTIC_FORENSIC_DB")
        self.path = Path(configured).expanduser() if configured else (
            Path.home() / ".jack_kernel" / "agentic_forensic.sqlite3"
        )
        self.path.parent.mkdir(parents=True, exist_ok=True)
        was_absent = not self.path.exists()
        with self._write() as db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS turns (
                turn_id TEXT PRIMARY KEY,
                request_sha256 TEXT NOT NULL,
                stage1_attempt TEXT NOT NULL,
                stage2_attempt TEXT,
                status TEXT NOT NULL,
                a1_sha256 TEXT,
                memory_sha256 TEXT,
                tool_sha256 TEXT,
                wire_sha256 TEXT,
                memory_chars INTEGER,
                receipt_chars INTEGER,
                answer_chars INTEGER,
                failure TEXT,
                created REAL NOT NULL,
                updated REAL NOT NULL
                )"""
            )
            # Upgrade in place without losing historical fingerprints or evidence.
            columns = {row["name"] for row in db.execute("PRAGMA table_info(turns)")}
            for column in ("runtime_id", "lane_id"):
                if column not in columns:
                    db.execute(f"ALTER TABLE turns ADD COLUMN {column} TEXT")
            if "retirement_manifest" not in columns:
                db.execute("ALTER TABLE turns ADD COLUMN retirement_manifest TEXT")
            db.execute(
                """CREATE TABLE IF NOT EXISTS events (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                turn_id TEXT NOT NULL,
                attempt TEXT NOT NULL,
                status TEXT NOT NULL,
                fingerprint TEXT,
                created REAL NOT NULL,
                FOREIGN KEY(turn_id) REFERENCES turns(turn_id)
                )"""
            )
            db.execute(
                "CREATE INDEX IF NOT EXISTS turn_artifact_pair ON "
                "turns(request_sha256,wire_sha256)"
            )
            # Host-only conversation chronology. No model contents, tool bytes,
            # or extension instructions are stored in this table.
            db.execute(
                """CREATE TABLE IF NOT EXISTS turn_ledger (
                turn_id TEXT PRIMARY KEY REFERENCES turns(turn_id),
                conversation_key TEXT NOT NULL,
                turn_number INTEGER NOT NULL CHECK(turn_number > 0),
                started_utc TEXT NOT NULL,
                completed_utc TEXT,
                status TEXT NOT NULL,
                evidence_ref TEXT,
                evidence_sha256 TEXT,
                scope_origin TEXT NOT NULL,
                UNIQUE(conversation_key, turn_number)
                )"""
            )
        if was_absent and os.name != "nt":
            try:
                os.chmod(self.path, 0o600)
            except OSError:
                pass

    def _connect(self):
        db = sqlite3.connect(str(self.path), timeout=15)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA busy_timeout=15000")
        db.execute("PRAGMA synchronous=FULL")
        db.execute("PRAGMA foreign_keys=ON")
        return db

    @contextmanager
    def _read(self):
        db = self._connect()
        try:
            yield db
        finally:
            db.close()

    @contextmanager
    def _write(self):
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def _get(self, db, key):
        """Active transitions require the runtime/lane that minted the turn."""
        return db.execute(
            "SELECT * FROM turns WHERE turn_id=? AND runtime_id IS ? AND lane_id IS ?",
            (key, self.runtime_id, self.lane_id),
        ).fetchone()

    @staticmethod
    def _utc_now():
        return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

    @staticmethod
    def _event(db, key, attempt, status, fingerprint=None):
        db.execute(
            "INSERT INTO events(turn_id,attempt,status,fingerprint,created) "
            "VALUES(?,?,?,?,?)", (key, attempt, status, fingerprint, time.time()),
        )
        # The ledger mirrors committed journal transitions in the SAME SQLite
        # transaction, so a crash cannot report a status from another stage.
        terminal = status in {"complete", "stage1_failed", "memory_failed", "incomplete_handoff"}
        db.execute(
            "UPDATE turn_ledger SET status=?,completed_utc="
            "CASE WHEN ? THEN COALESCE(completed_utc,?) ELSE completed_utc END "
            "WHERE turn_id=?",
            (status, int(terminal), AgenticForensicJournal._utc_now(), key),
        )

    @staticmethod
    def _check(condition, detail):
        if not condition:
            raise ForensicConflict(detail)

    def begin(
        self, turn_id, request_hash, a1_attempt, *,
        conversation_key=None, initial_turn_number=1, scope_origin="standalone"
    ):
        self._check(
            turn_id.startswith("jack-turn-") and len(request_hash) == 64
            and a1_attempt.startswith("jack-attempt-"),
            "invalid forensic identity",
        )
        with self._write() as db:
            old = self._get(db, turn_id)
            if old is not None:
                self._check(
                    old["request_sha256"] == request_hash
                    and old["stage1_attempt"] == a1_attempt
                    and old["status"] in ("stage1_active", "awaiting_tool"),
                    "stale attempt or conflicting request owner",
                )
                if old["status"] == "awaiting_tool":
                    db.execute(
                        "UPDATE turns SET status='stage1_active',updated=? WHERE turn_id=?",
                        (time.time(), turn_id),
                    )
                    self._event(db, turn_id, a1_attempt, "stage1_active")
                return
            self._check(db.execute("SELECT 1 FROM turns WHERE turn_id=?", (turn_id,)).fetchone() is None,
                        "forensic turn belongs to another runtime or lane")
            now = time.time()
            db.execute(
                "INSERT INTO turns(turn_id,request_sha256,stage1_attempt,status,"
                "created,updated,runtime_id,lane_id) VALUES(?,?,?,?,?,?,?,?)",
                (turn_id, request_hash, a1_attempt, "stage1_active", now, now,
                 self.runtime_id, self.lane_id),
            )
            # BEGIN IMMEDIATE serializes allocations even across processes.
            # Caller hints may group ordinal labels, never authorize evidence,
            # memory retrieval, or a change to this turn's minted Work ID.
            scope = str(conversation_key or "turn:" + turn_id)
            self._check(bool(scope) and len(scope) <= 256, "invalid ledger scope")
            base = max(1, int(initial_turn_number))
            previous_number = db.execute(
                "SELECT COALESCE(MAX(turn_number),0) FROM turn_ledger "
                "WHERE conversation_key=?", (scope,),
            ).fetchone()[0]
            ordinal = max(base, int(previous_number) + 1)
            db.execute(
                "INSERT INTO turn_ledger("
                "turn_id,conversation_key,turn_number,started_utc,status,scope_origin"
                ") VALUES(?,?,?,?,?,?)",
                (turn_id, scope, ordinal, self._utc_now(),
                 "stage1_active", str(scope_origin)),
            )
            self._event(db, turn_id, a1_attempt, "stage1_active", request_hash)

    def awaiting_tool(self, turn_id, a1_attempt):
        with self._write() as db:
            old = self._get(db, turn_id)
            self._check(
                old is not None and old["stage1_attempt"] == a1_attempt
                and old["status"] in ("stage1_active", "awaiting_tool"),
                "unowned tool suspension",
            )
            if old["status"] != "awaiting_tool":
                db.execute(
                    "UPDATE turns SET status='awaiting_tool',updated=? WHERE turn_id=?",
                    (time.time(), turn_id),
                )
                self._event(db, turn_id, a1_attempt, "awaiting_tool")

    def freeze(self, turn_id, a1_attempt, answer, *, before_publish=None):
        """Validate the owned attempt, then persist eligible answer evidence
        before committing the fingerprint. The other store is not an
        execution grant: restart still requires this journal's frozen row.
        """
        self._check(isinstance(answer, str) and bool(answer.strip()),
                    "Stage 1 has no completed answer")
        fingerprint = sha256(answer)
        with self._write() as db:
            old = self._get(db, turn_id)
            self._check(
                old is not None and old["stage1_attempt"] == a1_attempt,
                "Stage 1 cannot claim another attempt",
            )
            if old["status"] == "stage1_frozen":
                self._check(old["a1_sha256"] == fingerprint,
                            "frozen Stage-1 answer cannot be replaced")
                if before_publish is not None:
                    before_publish()
                return fingerprint
            self._check(old["status"] in ("stage1_active", "awaiting_tool"),
                        "Stage 1 cannot freeze in current state")
            if before_publish is not None:
                before_publish()
            db.execute(
                "UPDATE turns SET status='stage1_frozen',a1_sha256=?,updated=? "
                "WHERE turn_id=?", (fingerprint, time.time(), turn_id),
            )
            self._event(db, turn_id, a1_attempt, "stage1_frozen", fingerprint)
        return fingerprint

    def stage2(self, turn_id, a1_attempt, a2_attempt, answer_hash):
        with self._write() as db:
            old = self._get(db, turn_id)
            self._check(
                old is not None
                and old["stage1_attempt"] == a1_attempt
                and old["a1_sha256"] == answer_hash,
                "Stage 2 does not own the frozen Stage-1 answer",
            )
            if old["status"] == "stage2_active" and old["stage2_attempt"] == a2_attempt:
                return
            self._check(
                old["status"] in ("stage1_frozen", "memory_failed"),
                "Stage 2 requires an accepted frozen answer",
            )
            self._check(a2_attempt.startswith("jack-attempt-"),
                        "invalid Stage-2 attempt identity")
            db.execute(
                "UPDATE turns SET status='stage2_active',stage2_attempt=?,updated=? "
                "WHERE turn_id=?", (a2_attempt, time.time(), turn_id),
            )
            self._event(db, turn_id, a2_attempt, "stage2_active", answer_hash)

    def commit(self, turn_id, a2_attempt, answer, memory, receipt, *, before_publish=None,
               retirement_manifest=None, archive_ref=None):
        self._check(isinstance(memory, str) and bool(memory.strip()),
                    "cannot commit an empty Agentic Memory")
        a1_hash = sha256(answer)
        wire = memory + receipt + "\n\n" + answer
        with self._write() as db:
            old = self._get(db, turn_id)
            self._check(
                old is not None and old["status"] == "stage2_active"
                and old["stage2_attempt"] == a2_attempt
                and old["a1_sha256"] == a1_hash,
                "memory does not belong to frozen Stage-1 attempt",
            )
            if before_publish is not None:
                before_publish()
            archive_attached = False
            if archive_ref is not None:
                path, digest = archive_ref
                ledger = db.execute(
                    "SELECT evidence_ref,evidence_sha256 FROM turn_ledger WHERE turn_id=?",
                    (turn_id,)).fetchone()
                if (isinstance(path, str) and isinstance(digest, str)
                        and len(digest) == 64 and Path(path).is_file()
                        and ledger is not None and
                        (not ledger["evidence_ref"] or
                         (ledger["evidence_ref"] == path and ledger["evidence_sha256"] == digest))):
                    db.execute(
                        "UPDATE turn_ledger SET evidence_ref=?,evidence_sha256=? WHERE turn_id=?",
                        (path, digest, turn_id))
                    archive_attached = True
                else:
                    # A missing optional source never invalidates frozen A1/M.
                    retirement_manifest = None
            db.execute(
                "UPDATE turns SET status='complete',memory_sha256=?,tool_sha256=?,"
                "wire_sha256=?,memory_chars=?,receipt_chars=?,answer_chars=?,updated=?,"
                "retirement_manifest=? WHERE turn_id=?",
                (sha256(memory), sha256(receipt), sha256(wire), len(memory),
                 len(receipt), len(answer), time.time(), retirement_manifest, turn_id),
            )
            self._event(db, turn_id, a2_attempt, "complete", sha256(memory))
            return archive_attached

    def commit_flash(self, turn_id, stage1_attempt, answer, wire, *, before_publish=None,
                     retirement_manifest=None):
        """Commit Flash directly from a frozen Stage 1, without a Stage 2 attempt.

        The caller-visible wire includes a host-generated trailing Work ID; only
        its fingerprint is retained. The exact frozen answer remains separate.
        """
        self._check(isinstance(answer, str) and bool(answer.strip()),
                    "Flash has no frozen Stage-1 answer")
        self._check(isinstance(wire, str) and wire.startswith(answer)
                    and len(wire) > len(answer),
                    "Flash committed wire must contain the original answer and trailer")
        a1_hash = sha256(answer)
        with self._write() as db:
            old = self._get(db, turn_id)
            self._check(
                old is not None and old["status"] == "stage1_frozen"
                and old["stage1_attempt"] == stage1_attempt
                and old["stage2_attempt"] is None
                and old["a1_sha256"] == a1_hash,
                "Flash direct commit does not own the frozen Stage-1 answer",
            )
            if before_publish is not None:
                before_publish()
            db.execute(
                "UPDATE turns SET status='complete',memory_sha256=?,tool_sha256=?,"
                "wire_sha256=?,memory_chars=0,receipt_chars=0,answer_chars=?,updated=?,"
                "retirement_manifest=? WHERE turn_id=?",
                (sha256(""), sha256(""), sha256(wire), len(answer),
                 time.time(), retirement_manifest, turn_id),
            )
            self._event(db, turn_id, stage1_attempt, "complete", a1_hash)

    def fail(self, turn_id, attempt, reason):
        with self._write() as db:
            old = self._get(db, turn_id)
            if old is None or old["status"] in (
                "complete", "stage1_failed", "memory_failed", "incomplete_handoff",
            ):
                return
            if old["status"] in ("stage1_active", "awaiting_tool"):
                self._check(old["stage1_attempt"] == attempt,
                            "wrong Stage-1 attempt cannot fail a turn")
                state = "stage1_failed"
            else:
                self._check(
                    attempt == (old["stage2_attempt"] or old["stage1_attempt"]),
                    "wrong attempt cannot fail Stage 2",
                )
                state = "memory_failed"
            db.execute(
                "UPDATE turns SET status=?,failure=?,updated=? WHERE turn_id=?",
                (state, str(reason)[:256], time.time(), turn_id),
            )
            self._event(db, turn_id, attempt, state)

    def commit_incomplete_handoff(self, turn_id, attempt, request_hash, wire, host_report,
                                  *, before_publish=None):
        """Bind exact incomplete text to its failed owned attempt, not to success.
        The journal stores fingerprints, never raw handoff or tool contents.
        """
        self._check(isinstance(wire, str) and bool(wire.strip())
                    and isinstance(host_report, str) and wire.startswith(host_report),
                    "invalid incomplete handoff")
        fingerprint = sha256(wire)
        with self._write() as db:
            old = self._get(db, turn_id)
            self._check(old is not None
                        and old["status"] in {"stage1_failed", "memory_failed"}
                        and old["request_sha256"] == request_hash
                        and attempt == (old["stage2_attempt"] or old["stage1_attempt"]),
                        "incomplete handoff requires its failed owned attempt")
            if before_publish is not None:
                before_publish()
            db.execute(
                "UPDATE turns SET status='incomplete_handoff',wire_sha256=?,tool_sha256=?,"
                "receipt_chars=?,answer_chars=?,updated=? WHERE turn_id=?",
                (fingerprint, sha256(host_report), len(host_report), len(wire),
                 time.time(), turn_id),
            )
            self._event(db, turn_id, attempt, "incomplete_handoff", fingerprint)

    def match_incomplete_handoff(self, request_hash, wire_hash):
        """Exact unambiguous replay, scoped to the runtime/lane that minted H."""
        with self._read() as db:
            rows = db.execute(
                "SELECT * FROM turns WHERE request_sha256=? AND wire_sha256=? "
                "AND status='incomplete_handoff' AND runtime_id IS ? AND lane_id IS ? LIMIT 2",
                (request_hash, wire_hash, self.runtime_id, self.lane_id),
            ).fetchall()
            return dict(rows[0]) if len(rows) == 1 else None

    def ledger(self, turn_id):
        """Host-only turn number, timestamps and evidence reference."""
        with self._read() as db:
            row = db.execute(
                "SELECT turn_ledger.* FROM turn_ledger JOIN turns USING(turn_id) "
                "WHERE turn_id=? AND (turns.status='complete' OR "
                "(turns.runtime_id IS ? AND turns.lane_id IS ?))",
                (turn_id, self.runtime_id, self.lane_id)
            ).fetchone()
            return dict(row) if row is not None else None

    def attach_evidence(self, turn_id, archive_path, record_sha256):
        """Attach only a real host-created archive reference after successful commit."""
        self._check(
            isinstance(archive_path, str) and bool(archive_path)
            and isinstance(record_sha256, str) and len(record_sha256) == 64,
            "invalid tool evidence reference",
        )
        self._check(Path(archive_path).is_file(), "tool evidence archive does not exist")
        with self._write() as db:
            turn = self._get(db, turn_id)
            self._check(
                turn is not None and turn["status"] == "complete",
                "only a committed turn may attach its archived evidence",
            )
            old = db.execute(
                "SELECT evidence_ref,evidence_sha256 FROM turn_ledger "
                "WHERE turn_id=?", (turn_id,),
            ).fetchone()
            self._check(old is not None, "missing owner ledger record")
            self._check(
                not old["evidence_ref"]
                or (old["evidence_ref"] == archive_path
                    and old["evidence_sha256"] == record_sha256),
                "immutable evidence reference differs",
            )
            db.execute(
                "UPDATE turn_ledger SET evidence_ref=?,evidence_sha256=? "
                "WHERE turn_id=?",
                (archive_path, record_sha256, turn_id),
            )

    def get(self, turn_id):
        with self._read() as db:
            # Completed fingerprints support exact caller replay after a restart;
            # no other owner can inspect or modify an active transaction.
            obj = db.execute("SELECT * FROM turns WHERE turn_id=? AND "
                             "(status='complete' OR (runtime_id IS ? AND lane_id IS ?))",
                             (turn_id, self.runtime_id, self.lane_id)).fetchone()
            return dict(obj) if obj is not None else None

    def match_visible(self, request_hash, wire_hash):
        """Resolve only an unambiguous, exact caller-supplied completed U/M/A.

        Neither prompt content nor assistant content is retrieved from this DB.
        """
        with self._read() as db:
            rows = db.execute(
                "SELECT * FROM turns WHERE request_sha256=? AND wire_sha256=? "
                "AND status='complete' LIMIT 2",
                (request_hash, wire_hash),
            ).fetchall()
            return dict(rows[0]) if len(rows) == 1 else None

    def match_visible_turn(self, turn_id, request_hash, wire_hash):
        """Verify exact owner, user and committed capsule after process restart.

        The caller's visible ID is a locator, NEVER authority: all three values
        must match a successfully completed immutable journal transaction.
        Content is not retrieved from the database.
        """
        with self._read() as db:
            row = db.execute(
                "SELECT * FROM turns WHERE turn_id=? AND request_sha256=? "
                "AND wire_sha256=? AND status='complete'",
                (turn_id, request_hash, wire_hash),
            ).fetchone()
            return dict(row) if row is not None else None

    def events(self, turn_id):
        with self._read() as db:
            return [dict(x) for x in db.execute(
                "SELECT events.* FROM events JOIN turns USING(turn_id) "
                "WHERE turn_id=? AND (turns.status='complete' OR "
                "(turns.runtime_id IS ? AND turns.lane_id IS ?)) ORDER BY seq",
                (turn_id, self.runtime_id, self.lane_id),
            )]

    def retry_stage1(self, turn_id, request_hash, new_attempt):
        """For authenticated host recovery. Never called based on model text."""
        with self._write() as db:
            old = self._get(db, turn_id)
            self._check(
                old is not None and old["status"] == "stage1_failed"
                and old["request_sha256"] == request_hash
                and old["stage1_attempt"] != new_attempt,
                "cannot restart stale or unverified transaction",
            )
            db.execute(
                "UPDATE turns SET stage1_attempt=?,stage2_attempt=NULL,"
                "status='stage1_active',failure=NULL,updated=? WHERE turn_id=?",
                (new_attempt, time.time(), turn_id),
            )
            self._event(db, turn_id, new_attempt, "stage1_active")
