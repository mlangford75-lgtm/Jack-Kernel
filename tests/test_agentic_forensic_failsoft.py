import importlib.util
import os
import sys
import tempfile
import uuid
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "jack_kernel.py"


def load():
    os.environ["JACK_REASONING_LEVEL"] = "agentic"
    os.environ["JACK_FORENSIC_ARCHIVE_MODE"] = "stage"
    os.environ["JACK_BACKEND_MODEL"] = "test-model"
    os.environ["JACK_BACKEND_PROFILE"] = "lmstudio"

    name = f"jack_agentic_forensic_failsoft_{uuid.uuid4().hex}"
    spec = importlib.util.spec_from_file_location(name, SRC)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_agentic_archive_missing_snapshot_fails_soft():
    mod = load()
    history = []

    result = mod._archive_agentic_stage1_forensic(
        history,
        "FROZEN_A1",
        "<jack>XML</jack>",
    )

    assert result is None


def test_agentic_archive_io_failure_fails_soft_and_discards_snapshot():
    mod = load()

    with tempfile.TemporaryDirectory() as tmp:
        blocker = Path(tmp) / "not-a-directory"
        blocker.write_text("block", encoding="utf-8")

        mod._forensic_archive_root = lambda: blocker

        history = [
            {
                "_jack_agentic_stage1_forensic_snapshot": {
                    "schema": "jack.forensic.agentic.stage1.v2",
                    "active_response_target": {"id": "test-target"},
                    "reasoning_trace": "native reasoning",
                    "tool_trajectory": [],
                }
            }
        ]

        result = mod._archive_agentic_stage1_forensic(
            history,
            "FROZEN_A1",
            "<jack>XML</jack>",
        )

        assert result is None
        assert all(
            "_jack_agentic_stage1_forensic_snapshot" not in item
            for item in history
        )


def _snapshot_history():
    return [{
        "_jack_agentic_stage1_forensic_snapshot": {
            "schema": "jack.forensic.agentic.stage1.v2",
            "active_response_target": {"id": "test-target"},
            "reasoning_trace": "native reasoning",
            "tool_trajectory": [],
        }
    }]


def test_async_archive_writes_off_owner_thread_and_keeps_exact_record(tmp_path, monkeypatch):
    import asyncio
    import hashlib
    import json
    import threading

    mod = load()
    monkeypatch.setattr(mod, "_forensic_archive_root", lambda: tmp_path)
    history = _snapshot_history()
    owner = threading.get_ident()
    original = mod._write_agentic_stage1_archive
    calls = []

    def write(*args):
        calls.append(threading.get_ident())
        assert threading.get_ident() != owner
        return original(*args)

    monkeypatch.setattr(mod, "_write_agentic_stage1_archive", write)
    path = asyncio.run(mod._archive_agentic_stage1_forensic_async(
        history, "Exact A1 \n", "<jack>XML</jack>"))
    assert path is not None and path.is_file()
    assert len(calls) == 1
    record = json.loads(path.read_text(encoding="utf-8"))
    digest = record.pop("record_sha256")
    canonical = json.dumps(record, ensure_ascii=False, sort_keys=True,
                           separators=(",", ":"), default=str)
    assert hashlib.sha256(canonical.encode()).hexdigest() == digest
    assert record["frozen_stage1_answer_sha256"] == hashlib.sha256(b"Exact A1 \n").hexdigest()
    assert "_jack_agentic_stage1_forensic_snapshot" not in history[0]


def test_async_archive_privacy_denial_never_dispatches_worker(tmp_path, monkeypatch):
    import asyncio

    mod = load()
    monkeypatch.setattr(mod, "_forensic_archive_root", lambda: tmp_path)
    monkeypatch.setattr(mod, "_diagnostic_archive_allowed", lambda record: False)
    calls = []
    monkeypatch.setattr(mod, "_write_agentic_stage1_archive", lambda *a: calls.append(a))
    history = _snapshot_history()
    assert asyncio.run(mod._archive_agentic_stage1_forensic_async(history, "A1", "XML")) is None
    assert calls == []
    assert not list(tmp_path.rglob("*_stage1.json"))
    assert "_jack_agentic_stage1_forensic_snapshot" not in history[0]


def test_async_archive_io_failure_is_optional(tmp_path, monkeypatch):
    import asyncio

    mod = load()
    blocker = tmp_path / "not-a-directory"
    blocker.write_text("block", encoding="utf-8")
    monkeypatch.setattr(mod, "_forensic_archive_root", lambda: blocker)
    history = _snapshot_history()
    assert asyncio.run(mod._archive_agentic_stage1_forensic_async(history, "A1", "XML")) is None
    assert "_jack_agentic_stage1_forensic_snapshot" not in history[0]


def test_async_archive_cancellation_settles_write_before_retirement(tmp_path, monkeypatch):
    import asyncio
    import threading

    mod = load()
    monkeypatch.setattr(mod, "_forensic_archive_root", lambda: tmp_path)
    entered = threading.Event()
    release = threading.Event()
    original = mod._write_agentic_stage1_archive
    history = _snapshot_history()

    def blocked_write(*args):
        entered.set()
        assert release.wait(5)
        return original(*args)

    monkeypatch.setattr(mod, "_write_agentic_stage1_archive", blocked_write)

    async def exercise():
        task = asyncio.create_task(mod._archive_agentic_stage1_forensic_async(history, "A1", "XML"))
        try:
            assert await asyncio.to_thread(entered.wait, 5)
            task.cancel()
            await asyncio.sleep(0)
            assert not task.done()
            assert "_jack_agentic_stage1_forensic_snapshot" in history[0]
            task.cancel()
        finally:
            release.set()
        try:
            await task
        except asyncio.CancelledError:
            pass
        else:
            raise AssertionError("Caller cancellation was swallowed")

    asyncio.run(exercise())
    assert len(list(tmp_path.rglob("*_stage1.json"))) == 1
    assert not list(tmp_path.rglob("*.tmp"))
    assert "_jack_agentic_stage1_forensic_snapshot" not in history[0]
