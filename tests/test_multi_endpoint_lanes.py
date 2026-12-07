import asyncio
import errno
import importlib.util
import json
import os
import socket
import sys
import uuid
from pathlib import Path

import pytest


SRC = Path(__file__).resolve().parents[1] / "jack_kernel.py"


def load_module(monkeypatch, tmp_path, *, port, fallback=True, runtime_id=None, lane_id=None):
    monkeypatch.setenv("JACK_REASONING_LEVEL", "x-high")
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    monkeypatch.setenv("JACK_BACKEND_MODEL", "test-model")
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_HOST", "127.0.0.1")
    monkeypatch.setenv("JACK_PORT", str(port))
    monkeypatch.setenv("JACK_PORT_FALLBACK", "1" if fallback else "0")
    monkeypatch.setenv("JACK_RUNTIME_REGISTRY_DIR", str(tmp_path / "runtime-registry"))
    monkeypatch.setenv("JACK_RUNTIME_ID", runtime_id or f"runtime-{uuid.uuid4().hex}")
    monkeypatch.setenv("JACK_LANE_ID", lane_id or f"lane-{uuid.uuid4().hex}")
    monkeypatch.delenv("JACK_AGENT_BASE_URL", raising=False)

    name = f"jack_multi_endpoint_{uuid.uuid4().hex}"
    spec = importlib.util.spec_from_file_location(name, SRC)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def occupied_loopback_port():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if os.name == "nt" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    sock.bind(("127.0.0.1", 0))
    sock.listen(1)
    return sock, int(sock.getsockname()[1])


def test_dynamic_port_zero_binds_and_updates_runtime_endpoint(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=0, fallback=True)
    listener = mod._bind_runtime_listener()
    try:
        actual = listener.getsockname()[1]
        assert actual > 0
        assert mod.RUNTIME_ENDPOINT_STATE["preferred_port"] == 0
        assert mod.RUNTIME_ENDPOINT_STATE["actual_port"] == actual
        assert mod.RUNTIME_ENDPOINT_STATE["fallback_used"] is False
        assert mod._runtime_agent_base_url() == f"http://127.0.0.1:{actual}/v1"
    finally:
        listener.close()


def test_occupied_preferred_port_falls_back_atomically(monkeypatch, tmp_path):
    blocker, preferred = occupied_loopback_port()
    try:
        mod = load_module(monkeypatch, tmp_path, port=preferred, fallback=True)
        listener = mod._bind_runtime_listener()
        try:
            actual = int(listener.getsockname()[1])
            assert actual > 0
            assert actual != preferred
            assert mod.RUNTIME_ENDPOINT_STATE["preferred_port"] == preferred
            assert mod.RUNTIME_ENDPOINT_STATE["actual_port"] == actual
            assert mod.RUNTIME_ENDPOINT_STATE["fallback_used"] is True
            assert mod.RUNTIME_ENDPOINT_STATE["fallback_reason"] == "EADDRINUSE"
        finally:
            listener.close()
    finally:
        blocker.close()


def test_occupied_preferred_port_fails_when_fallback_disabled(monkeypatch, tmp_path):
    blocker, preferred = occupied_loopback_port()
    try:
        mod = load_module(monkeypatch, tmp_path, port=preferred, fallback=False)
        with pytest.raises(OSError):
            mod._bind_runtime_listener()
    finally:
        blocker.close()


def test_runtime_registry_uses_positive_runtime_identity(monkeypatch, tmp_path):
    runtime_id = f"runtime-{uuid.uuid4().hex}"
    lane_id = f"lane-{uuid.uuid4().hex}"
    mod = load_module(
        monkeypatch,
        tmp_path,
        port=0,
        fallback=True,
        runtime_id=runtime_id,
        lane_id=lane_id,
    )
    listener = mod._bind_runtime_listener()
    try:
        path = mod._write_runtime_manifest("ready", claim=True)
        payload = json.loads(path.read_text(encoding="utf-8"))

        assert payload["runtime_id"] == runtime_id
        assert payload["lane_id"] == lane_id
        assert payload["endpoint"]["actual_port"] == listener.getsockname()[1]
        assert payload["endpoint"]["preferred_port"] == 0
        assert payload["backend"]["concurrency_scope"] == "process_local"

        entries = mod._list_runtime_manifests()
        matching = [entry for entry in entries if entry["runtime_id"] == runtime_id]
        assert len(matching) == 1
        assert matching[0]["process_alive"] is True
    finally:
        mod._remove_runtime_manifest()
        listener.close()


def test_duplicate_live_runtime_id_is_rejected(monkeypatch, tmp_path):
    runtime_id = f"runtime-{uuid.uuid4().hex}"
    first = load_module(monkeypatch, tmp_path, port=0, runtime_id=runtime_id)
    first_listener = first._bind_runtime_listener()
    first_path = first._write_runtime_manifest("ready", claim=True)
    try:
        assert first_path.exists()
        second = load_module(monkeypatch, tmp_path, port=0, runtime_id=runtime_id)
        second_listener = second._bind_runtime_listener()
        try:
            existing = json.loads(first_path.read_text(encoding="utf-8"))
            existing["pid"] = os.getpid() + 100000
            first_path.write_text(json.dumps(existing), encoding="utf-8")
            second._pid_liveness = lambda pid: True
            with pytest.raises(RuntimeError, match="already owned by live pid"):
                second._write_runtime_manifest("ready", claim=True)
        finally:
            second_listener.close()
    finally:
        first._remove_runtime_manifest()
        first_listener.close()


def test_pi_bridge_id_registry_resolution_preserves_legacy_when_unselected(monkeypatch, tmp_path):
    home = tmp_path / "home"
    config_dir = home / ".pi" / "agent"
    registry_dir = config_dir / "jack-kernel-bridges"
    config_dir.mkdir(parents=True)
    registry_dir.mkdir(parents=True)
    (config_dir / "jack-kernel.json").write_text(
        json.dumps({"controlPort": 8013, "controlToken": "secret"}),
        encoding="utf-8",
    )

    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setenv("JACK_PI_CONTROL_REGISTRY_DIR", str(registry_dir))
    monkeypatch.delenv("JACK_PI_CONTROL_URL", raising=False)
    monkeypatch.delenv("JACK_PI_CONTROL_PORT", raising=False)
    monkeypatch.delenv("JACK_PI_CONTROL_BRIDGE_ID", raising=False)

    legacy = load_module(monkeypatch, tmp_path, port=0)
    bridge = legacy._load_pi_control_bridge()
    assert bridge["url"] == "http://127.0.0.1:8013"
    assert bridge["source"] == "legacy_config"
    assert bridge["configured"] is True

    bridge_id = "debug-worker"
    manifest = {
        "bridge_id": bridge_id,
        "session_instance_id": "session-1",
        "pid": os.getpid(),
        "status": "ready",
        "host": "127.0.0.1",
        "preferred_port": 8014,
        "actual_port": 51337,
    }
    (registry_dir / "session-1.json").write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setenv("JACK_PI_CONTROL_BRIDGE_ID", bridge_id)
    monkeypatch.setenv("JACK_PI_CONTROL_TOKEN", "worker-secret")

    selected = load_module(monkeypatch, tmp_path, port=0)
    bridge = selected._load_pi_control_bridge()
    assert bridge["url"] == "http://127.0.0.1:51337"
    assert bridge["source"] == "bridge_registry"
    assert bridge["bridge_id"] == bridge_id
    assert bridge["configured"] is True


def test_named_pi_bridge_rejects_ambient_persisted_token(monkeypatch, tmp_path):
    home = tmp_path / "named-home"
    config_dir = home / ".pi" / "agent"
    registry_dir = config_dir / "jack-kernel-bridges"
    config_dir.mkdir(parents=True)
    registry_dir.mkdir(parents=True)
    (config_dir / "jack-kernel.json").write_text(
        json.dumps({"controlPort": 8013, "controlToken": "ambient-secret"}),
        encoding="utf-8",
    )
    bridge_id = "named-worker"
    (registry_dir / "named-session.json").write_text(
        json.dumps({
            "bridge_id": bridge_id,
            "session_instance_id": "named-session",
            "pid": os.getpid(),
            "status": "ready",
            "actual_port": 51234,
        }),
        encoding="utf-8",
    )

    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setenv("JACK_PI_CONTROL_REGISTRY_DIR", str(registry_dir))
    monkeypatch.setenv("JACK_PI_CONTROL_BRIDGE_ID", bridge_id)
    monkeypatch.delenv("JACK_PI_CONTROL_TOKEN", raising=False)

    mod = load_module(monkeypatch, tmp_path, port=0)
    bridge = mod._load_pi_control_bridge()
    assert bridge["configured"] is False
    assert "explicit JACK_PI_CONTROL_TOKEN" in bridge["binding_error"]



def test_runtime_activity_tracker_reports_busy_stage_and_last_outcome(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=0)

    async def exercise():
        tracker = mod.RuntimeActivityTracker()
        idle = await tracker.snapshot()
        assert idle["status"] == "idle"
        assert idle["active_count"] == 0

        async with tracker.request_scope("nonstream"):
            queued = await tracker.snapshot()
            assert queued["status"] == "busy"
            assert queued["queued_count"] == 1
            assert queued["running_count"] == 0

            await tracker.update(
                state="running",
                stage_key="extended_reflection",
                stage_name="Deep Research Antithesis pass 2",
                stage_number=2,
                backend_request_active=True,
            )
            active = await tracker.snapshot()
            assert active["running_count"] == 1
            assert active["backend_active_count"] == 1
            assert active["requests"][0]["stage_key"] == "extended_reflection"
            assert active["requests"][0]["stage_number"] == 2

        done = await tracker.snapshot()
        assert done["status"] == "idle"
        assert done["active_count"] == 0
        assert done["last_request"]["status"] == "completed"
        assert done["last_request"]["backend_request_active"] is False

    asyncio.run(exercise())


def test_nonstream_disconnect_has_no_implicit_cancellation_authority(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=0)

    expected = mod.KernelResult(
        content="ok",
        tool_calls=None,
        finish_reason="stop",
        usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
    )

    class FakeRequest:
        async def json(self):
            return {
                "messages": [{"role": "user", "content": "test"}],
                "stream": False,
            }

        async def is_disconnected(self):
            raise AssertionError(
                "HTTP transport state must not be consulted as cognition-cancellation authority"
            )

    class FakeKernel:
        def __init__(self):
            self.completed = False

        async def run(self, _body):
            await asyncio.sleep(0)
            self.completed = True
            return expected

    fake = FakeKernel()
    monkeypatch.setattr(mod, "KERNEL", fake)

    async def allow_auth(_request):
        return None

    monkeypatch.setattr(mod, "enforce_kernel_auth", allow_auth)

    async def exercise():
        response = await mod.chat_completions(FakeRequest())
        assert response.status_code == 200
        assert fake.completed is True
        assert b"ok" in response.body

    asyncio.run(exercise())

def test_runtime_activity_failure_preserves_cognition_and_reports_degraded(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=0)

    expected = mod.KernelResult(
        content="authoritative-result",
        tool_calls=None,
        finish_reason="stop",
        usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
    )

    async def broken_update(**_kwargs):
        raise RuntimeError("deliberate telemetry failure")

    async def successful_cognition(_body):
        await mod.KERNEL._activity_update(state="running")
        return expected

    monkeypatch.setattr(mod.KERNEL.activity, "update", broken_update)
    monkeypatch.setattr(mod.KERNEL, "_run_impl", successful_cognition)

    async def allow_auth(_request):
        return None

    monkeypatch.setattr(mod, "enforce_kernel_auth", allow_auth)

    async def exercise():
        result = await mod.KERNEL.run(
            {"messages": [{"role": "user", "content": "test"}]}
        )

        assert result is expected
        assert result.content == "authoritative-result"
        assert mod.KERNEL._activity_telemetry_degraded is True

        status = await mod.runtime_activity_status(object())
        assert status["telemetry_status"] == "degraded"
        assert status["status"] == "unknown"
        assert status["runtime_id"] == mod.RUNTIME_ID

    asyncio.run(exercise())

def test_runtime_activity_wrapper_preserves_original_cognition_exception(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=0)

    class CognitionFailure(RuntimeError):
        pass

    async def failed_cognition(_body):
        raise CognitionFailure("authoritative cognition failure")

    monkeypatch.setattr(mod.KERNEL, "_run_impl", failed_cognition)

    async def exercise():
        with pytest.raises(CognitionFailure, match="authoritative cognition failure"):
            await mod.KERNEL.run(
                {"messages": [{"role": "user", "content": "test"}]}
            )

        assert mod.KERNEL._activity_telemetry_degraded is False

    asyncio.run(exercise())


def test_startup_reaps_only_proven_dead_runtime_registrations(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=0)
    root = mod._runtime_registry_root()
    root.mkdir(parents=True)
    def record(name, pid, *, endpoint=True):
        path = root / (name + ".json")
        payload = {"runtime_id": name, "lane_id": "other-lane", "pid": pid,
                   "status": "ready"}
        if endpoint:
            payload["endpoint"] = {"runtime_id": name, "lane_id": "other-lane"}
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    dead = record("dead", 12345)
    live = record("live", 12346)
    unknown = record("unknown", 12347)
    foreign = record("foreign", 12345, endpoint=False)
    invalid = root / "invalid.json"
    invalid.write_text("{", encoding="utf-8")
    monkeypatch.setattr(mod, "_pid_liveness",
                        lambda pid: {12345: False, 12346: True}.get(pid))
    own = mod._write_runtime_manifest(claim=True)
    try:
        assert own.exists()
        assert not dead.exists()
        assert all(path.exists() for path in (live, unknown, foreign, invalid))
    finally:
        mod._remove_runtime_manifest()
    assert not own.exists()


def test_unknown_pid_cannot_be_reclaimed_or_removed(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=0)
    path = mod._write_runtime_manifest(claim=True)
    original = json.loads(path.read_text(encoding="utf-8"))
    original["pid"] = 12345
    path.write_text(json.dumps(original), encoding="utf-8")
    monkeypatch.setattr(mod, "_pid_liveness", lambda pid: None)
    with pytest.raises(RuntimeError, match="unverified owner"):
        mod._write_runtime_manifest(claim=True)
    mod._write_runtime_manifest("stopping")
    mod._remove_runtime_manifest()
    assert json.loads(path.read_text(encoding="utf-8")) == original


def test_other_lane_cannot_remove_or_overwrite_registration(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=0)
    path = mod._write_runtime_manifest(claim=True)
    original = json.loads(path.read_text(encoding="utf-8"))
    original["lane_id"] = "different-lane"
    path.write_text(json.dumps(original), encoding="utf-8")
    mod._write_runtime_manifest("stopping")
    mod._remove_runtime_manifest()
    assert json.loads(path.read_text(encoding="utf-8")) == original


def test_runtime_registration_distinguishes_reused_windows_pid(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=0)
    monkeypatch.setattr(mod, "_pid_liveness", lambda pid: True)
    epoch = 116444736000000000
    actual = epoch + 200 * 10_000_000
    monkeypatch.setattr(mod, "_windows_process_birth", lambda pid: actual)
    assert mod._runtime_registration_liveness({"pid": 123, "process_birth_filetime": actual}) is True
    assert mod._runtime_registration_liveness({"pid": 123, "process_birth_filetime": actual - 1}) is False
    assert mod._runtime_registration_liveness({"pid": 123, "started_at_unix": 100}) is False
    assert mod._runtime_registration_liveness({"pid": 123, "started_at_unix": 201}) is True
    assert mod._runtime_registration_liveness({"pid": 123, "started_at_unix": 199}) is True
    monkeypatch.setattr(mod, "_windows_process_birth", lambda pid: None)
    assert mod._runtime_registration_liveness({"pid": 123, "process_birth_filetime": actual}) is None
    assert mod._runtime_registration_liveness({"pid": 123, "started_at_unix": 100}) is True


def test_reap_and_listing_reject_reused_pid_but_keep_current_process(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=0)
    root = mod._runtime_registry_root()
    root.mkdir(parents=True)
    epoch = 116444736000000000
    birth = epoch + 200 * 10_000_000
    monkeypatch.setattr(mod, "_pid_liveness", lambda pid: True)
    monkeypatch.setattr(mod, "_windows_process_birth", lambda pid: birth)
    for name, started in (("reused", 100), ("live", 201)):
        payload = {"runtime_id": name, "lane_id": name, "pid": 123,
                   "status": "ready", "started_at_unix": started,
                   "endpoint": {"runtime_id": name, "lane_id": name}}
        (root / (name + ".json")).write_text(json.dumps(payload), encoding="utf-8")
    entries = {entry["runtime_id"]: entry for entry in mod._list_runtime_manifests()}
    assert entries["reused"]["status"] == "stale"
    assert entries["reused"]["process_alive"] is False
    assert entries["live"]["process_alive"] is True
    own = mod._write_runtime_manifest(claim=True)
    try:
        assert own.exists()
        assert not (root / "reused.json").exists()
        assert (root / "live.json").exists()
    finally:
        mod._remove_runtime_manifest()


def test_two_independent_runtimes_coexist_with_port_fallback_and_owned_shutdown(monkeypatch, tmp_path):
    first = load_module(monkeypatch, tmp_path, port=0, runtime_id="runtime-first", lane_id="lane-first")
    first_listener = first._bind_runtime_listener()
    second = None
    second_listener = None
    try:
        first_path = first._write_runtime_manifest("ready", claim=True)
        first_port = first_listener.getsockname()[1]
        second = load_module(monkeypatch, tmp_path, port=first_port, runtime_id="runtime-second", lane_id="lane-second")
        second_listener = second._bind_runtime_listener()
        second_path = second._write_runtime_manifest("ready", claim=True)
        second_port = second_listener.getsockname()[1]
        assert second_port != first_port
        assert second.RUNTIME_ENDPOINT_STATE["fallback_used"] is True
        assert first._runtime_agent_base_url() == f"http://127.0.0.1:{first_port}/v1"
        assert second._runtime_agent_base_url() == f"http://127.0.0.1:{second_port}/v1"
        assert first_path != second_path
        assert {x["runtime_id"] for x in first._list_runtime_manifests()} >= {"runtime-first", "runtime-second"}
        first._remove_runtime_manifest()
        first_listener.close()
        assert not first_path.exists()
        assert second_path.exists()
        with socket.create_connection(("127.0.0.1", second_port), timeout=2):
            pass
    finally:
        first._remove_runtime_manifest()
        first_listener.close()
        if second is not None:
            second._remove_runtime_manifest()
        if second_listener is not None:
            second_listener.close()


def test_independent_runtime_archive_writes_preserve_both_records(monkeypatch, tmp_path):
    first = load_module(monkeypatch, tmp_path, port=0)
    second = load_module(monkeypatch, tmp_path, port=0)
    root = tmp_path / "archive"
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=2) as pool:
        a = pool.submit(first._write_agentic_stage1_archive, root, "20261206T000000Z", "same", "first")
        b = pool.submit(second._write_agentic_stage1_archive, root, "20261206T000000Z", "same", "second")
        paths = (a.result(), b.result())
    assert paths[0] != paths[1]
    assert {p.read_text(encoding="utf-8") for p in paths} == {"first", "second"}


@pytest.mark.parametrize("busy,expected,calls", [
    ({8001}, 8002, [8001, 8002]),
    ({8001, 8002, 8003}, 8004, [8001, 8002, 8003, 8004]),
    (set(range(8001, 8034)), 49152, list(range(8001, 8034)) + [0]),
    ({65534, 65535}, 49152, [65534, 65535, 0]),
    ({65535}, 49152, [65535, 0]),
])
def test_sequential_fallback_skips_busy_ports_and_retains_dynamic_allocation(
        monkeypatch, tmp_path, busy, expected, calls):
    from types import SimpleNamespace
    mod = load_module(monkeypatch, tmp_path, port=calls[0], fallback=True)
    observed = []
    def bind(host, port):
        observed.append(port)
        if port in busy:
            raise OSError(errno.EADDRINUSE, "synthetic occupied port")
        return SimpleNamespace(getsockname=lambda: (host, port or 49152))
    monkeypatch.setattr(mod, "_open_listener_socket", bind)
    listener = mod._bind_runtime_listener()
    assert observed == calls
    assert listener.getsockname()[1] == expected
    assert mod.RUNTIME_ENDPOINT_STATE["actual_port"] == expected
    assert mod.RUNTIME_ENDPOINT_STATE["fallback_used"] is True


def test_sequential_fallback_does_not_mask_unrelated_socket_errors(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=8001, fallback=True)
    observed = []
    def bind(host, port):
        observed.append(port)
        if port == 8001:
            raise OSError(errno.EADDRINUSE, "synthetic occupied port")
        raise OSError(errno.EINVAL, "synthetic unrelated socket error")
    monkeypatch.setattr(mod, "_open_listener_socket", bind)
    with pytest.raises(OSError) as exc:
        mod._bind_runtime_listener()
    assert exc.value.errno == errno.EINVAL
    assert observed == [8001, 8002]


def test_sequential_fallback_never_changes_non_loopback_listener(monkeypatch, tmp_path):
    mod = load_module(monkeypatch, tmp_path, port=8001, fallback=True)
    from dataclasses import replace
    monkeypatch.setattr(mod, "CFG", replace(mod.CFG, host="0.0.0.0"))
    observed = []
    def bind(host, port):
        observed.append(port)
        raise OSError(errno.EADDRINUSE, "synthetic occupied port")
    monkeypatch.setattr(mod, "_open_listener_socket", bind)
    with pytest.raises(RuntimeError, match="limited to loopback"):
        mod._bind_runtime_listener()
    assert observed == [8001]
