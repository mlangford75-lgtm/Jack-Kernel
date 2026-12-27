"""Nonintrusive Windows Context Monitor contract and real backend provenance."""
from __future__ import annotations

import asyncio
import importlib.util
import json
import sys
import time
import types
import uuid
from pathlib import Path
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).resolve().parents[1]


def monitor():
    name = "jack_monitor_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_context_monitor.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def kernel(monkeypatch, tmp_path, *, enabled=True):
    monkeypatch.setenv("JACK_REASONING_LEVEL", "agentic")
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", "balanced")
    monkeypatch.setenv("JACK_BACKEND_MODEL", "test-model")
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_CONTEXT_MONITOR", "1" if enabled else "0")
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    monkeypatch.setenv("JACK_AGENTIC_FORENSIC_DB", str(tmp_path / (uuid.uuid4().hex + ".sqlite")))
    name = "jack_monitor_kernel_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    k = importlib.util.module_from_spec(spec)
    sys.modules[name] = k
    spec.loader.exec_module(k)
    return k


def test_status_parses_only_authoritative_backend_numbers():
    m = monitor()
    s = m.interpret_status({
        "runtime_id": "agentic-x", "context_length": 262144,
        "context_length_source": "lmstudio_loaded_instance",
        "context_usage_source": "backend_stream_usage_only",
        "backend_model": "qwen3.6-35b-a3b",
        "telemetry_status": "ok",
        "requests": [{
            "backend_request_active": True, "stage": "Agentic native pass 1",
            "backend_stream_phase": "reasoning",
            "backend_prompt_tokens": 130000,
            "backend_total_tokens": 130321,
        }],
    }, observed_at=1000)
    assert s["tokens"] == 130321
    assert s["kind"] == "request total"
    assert s["origin"] == "this request"
    assert s["capacity"] == 262144
    assert s["model"] == "qwen3.6-35b-a3b"
    assert s["measured_at"] == 1000


def test_unknown_is_not_converted_into_fake_live_occupancy():
    m = monitor()
    s = m.interpret_status({
        "context_length": 262144, "requests": [{
            "backend_request_active": True, "backend_stream_phase": "waiting_backend",
            "backend_stream_bytes": {"reasoning": 9999999},
            "backend_prompt_tokens": None,
        }],
    })
    assert s["capacity"] == 262144
    assert s["tokens"] is None
    assert s["phase"] == "waiting on model"
    assert s["origin"] == "unknown"
    for bad in (True, "12000", -1, 0.25):
        assert m._nonnegative(bad) is None


def test_completed_usage_does_not_get_erased_by_fresh_request():
    m = monitor()
    previous = m.interpret_status({
        "context_length": 262144,
        "requests": [],
        "last_request": {"backend_total_tokens": 120000, "ended_at_unix": 500.0},
    }, observed_at=501.0)
    current = m.interpret_status({
        "context_length": 262144,
        "requests": [{
            "backend_request_active": True,
            "backend_stream_phase": "waiting_backend",
            "backend_total_tokens": None,
        }],
    }, previous, observed_at=550.0)
    assert current["tokens"] == 120000
    assert current["origin"] == "last confirmed reading"
    assert current["measured_at"] == 500.0


def test_old_backend_request_usage_is_not_labeled_live():
    m = monitor()
    previous = {"kind": "request total", "tokens": 10, "measured_at": 12.0}
    out = m.interpret_status({
        "context_length": 262144,
        "requests": [{
            "backend_request_active": True,
            "last_backend_total_tokens": 105000,
            "backend_total_tokens": None,
        }],
    }, previous, observed_at=22.0)
    assert out["tokens"] == 105000
    assert out["origin"] == "previous backend request"
    assert out["measured_at"] == 12.0


def test_read_status_enforces_exact_runtime_and_authorization(monkeypatch):
    m = monitor()
    calls = []

    class FakeResponse:
        def __init__(self, response):
            self.response = response
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return None
        def read(self, amount):
            assert amount == m.MAX_STATUS_BYTES + 1
            return json.dumps(self.response).encode("utf-8")

    class FakeOpener:
        def __init__(self, response):
            self.response = response
        def open(self, request, *, timeout):
            calls.append((request, timeout))
            return FakeResponse(self.response)

    monkeypatch.setattr(m.urllib.request, "build_opener",
                        lambda *_a: FakeOpener({"runtime_id": "right", "context_length": 100}))
    good = m.read_status("http://127.0.0.1:9999/jack/runtime/status", "private", "right")
    assert good["context_length"] == 100
    assert calls[-1][0].get_header("Authorization") == "Bearer private"
    with pytest.raises(ValueError, match="identity mismatch"):
        m.read_status("http://127.0.0.1:9999/jack/runtime/status", "private", "wrong")


def test_monitor_url_rejects_invalid_ports_and_missing_runtime():
    m = monitor()
    with pytest.raises(ValueError, match="numeric"):
        m._status_url_and_token({"JACK_CONTEXT_MONITOR_PORT": "abc"})
    with pytest.raises(ValueError, match="outside"):
        m._status_url_and_token({"JACK_CONTEXT_MONITOR_PORT": "65536"})
    with pytest.raises(ValueError, match="identity"):
        m._status_url_and_token({"JACK_CONTEXT_MONITOR_PORT": "8100"})
    assert m._status_url_and_token({
        "JACK_CONTEXT_MONITOR_PORT": "8100",
        "JACK_CONTEXT_MONITOR_RUNTIME_ID": "jack-one",
        "JACK_CONTEXT_MONITOR_TOKEN": "secret",
    }) == ("http://127.0.0.1:8100/jack/runtime/status", "secret", "jack-one")


def test_startup_config_switch_preserves_default_and_env(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path)
    assert k.CFG.context_monitor_enabled is True
    assert k.CLI_DEFAULTS["context_monitor_enabled"] is True
    cfg = dict(k.CLI_DEFAULTS)
    assert k._config_to_env(cfg)["JACK_CONTEXT_MONITOR"] == "1"
    cfg["context_monitor_enabled"] = False
    assert k._config_to_env(cfg)["JACK_CONTEXT_MONITOR"] == "0"
    k2 = kernel(monkeypatch, tmp_path, enabled=False)
    assert k2.CFG.context_monitor_enabled is False
    assert k2._launch_context_monitor_failsoft(8001) is False  # Never spawn GUI in CI


def test_windows_monitor_is_detached_and_does_not_inherit_backend_credentials(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path)
    gui = tmp_path / "jack_context_monitor.py"
    gui.write_text("# dummy monitor", encoding="utf-8")
    launched = []
    def spawn(cmd, **kw):
        launched.append((cmd, kw))
        return types.SimpleNamespace(pid=1234)
    monkeypatch.setattr(k.subprocess, "Popen", spawn)
    monkeypatch.setattr(k, "os", types.SimpleNamespace(
        name="nt", environ={"PATH": "C:/Windows", "JACK_BACKEND_API_KEY": "never-forward"},
    ))
    monkeypatch.setattr(k, "Path", lambda v: Path(gui) if str(v) == k.__file__ else Path(v))
    assert k._launch_context_monitor_failsoft(8123) is True
    cmd, kwargs = launched[0]
    assert cmd[1] == str(gui)
    assert kwargs["env"]["JACK_CONTEXT_MONITOR_PORT"] == "8123"
    assert kwargs["env"]["JACK_CONTEXT_MONITOR_RUNTIME_ID"] == k.RUNTIME_ID
    assert "JACK_BACKEND_API_KEY" not in kwargs["env"]
    assert kwargs["stdin"] == k.subprocess.DEVNULL
    assert kwargs["stdout"] == k.subprocess.DEVNULL
    monkeypatch.setitem(k.RUNTIME_ENDPOINT_STATE, "actual_host", "::")
    assert k._launch_context_monitor_failsoft(8123) is True
    assert launched[-1][1]["env"]["JACK_CONTEXT_MONITOR_HOST"] == "::1"
    monkeypatch.setitem(k.RUNTIME_ENDPOINT_STATE, "actual_host", "192.0.2.10")
    previous = len(launched)
    assert k._launch_context_monitor_failsoft(8123) is False
    assert len(launched) == previous


def test_monitor_start_failure_cannot_stop_jack(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path)
    # Must safely fail if GUI cannot start on a Windows host.
    monkeypatch.setattr(k, "os", types.SimpleNamespace(name="nt", environ={}))
    monkeypatch.setattr(k, "Path", lambda v: Path("/nonexistent/context_monitor.py"))
    assert k._launch_context_monitor_failsoft(8101) is False

def test_context_measurement_tracks_real_dispatches_and_never_equates_usage_with_occupancy(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path)
    m = monitor()
    tracker = k.RuntimeActivityTracker()
    backend = k.BACKEND
    monkeypatch.setattr(backend, "_loaded_working_context", 128000)
    monkeypatch.setattr(backend, "_detected_context_source", "test_loaded_instance")

    async def exercise():
        async with tracker.request_scope("stream") as ident:
            token = k._BACKEND_CONTEXT_SINK.set(tracker.update)
            try:
                payload = {"messages": []}
                meter = k.GenerationBudgetMonitor()
                meter._context_measurement = (payload, 1000)
                await backend._observe_context_dispatch(
                    "test-model", primary=True, payload=payload, meter=meter, stage_name="Stage 1")
                first = (await tracker.snapshot())["requests"][0]["context_measurement"]
                assert first["input"]["tokens"] == 1000
                assert first["input"]["source"] == "qualified_rendered_input"
                assert meter._context_measurement is None

                await backend._observe_context_packet(
                    {"prompt_progress": {"total": 1000, "cache": 200, "processed": 400}},
                    model="test-model", primary=True)
                reading = m.interpret_status(await tracker.snapshot(), request_id=ident)
                assert reading["prefill_processed"]["tokens"] == 400
                assert reading["cached_input"]["tokens"] == 200
                assert reading["occupied"] is None and reading["available"] is None

                # Ordinary usage snapshots may exceed the physical context
                # under rolling generation. They remain cumulative counts.
                for completion in (120000, 150000):
                    await backend._observe_context_packet(
                        {"usage": {"prompt_tokens": 1000, "completion_tokens": completion,
                                   "total_tokens": completion + 1000}},
                        model="test-model", primary=True)
                snap = await tracker.snapshot()
                snap.update(telemetry_status="ok", working_context_length=128000)
                reading = m.interpret_status(snap, request_id=ident)
                assert reading["input"]["tokens"] == 1000
                assert reading["generated"]["tokens"] == 150000
                assert reading["request_total"]["tokens"] == 151000
                assert reading["occupied"] is None and reading["available"] is None
                assert reading["working_capacity"] == 128000

                # Explicit host adapter sample, not an upstream arbitrary
                # occupancy key or an inferred prompt + completion sum.
                monkeypatch.setattr(backend, "_native_context_sample", lambda *_a, **_kw: {
                    "occupied_tokens": 84000, "capacity_tokens": 128000,
                    "basis": "native_active_sequence",
                })
                await backend._observe_context_packet({}, model="test-model", primary=True)
                snap = await tracker.snapshot()
                reading = m.interpret_status(snap, request_id=ident)
                assert reading["occupied"]["tokens"] == 84000
                assert reading["available"] == 44000
                assert reading["request_total"]["tokens"] == 151000

                await tracker.update(backend_request_active=False)
                await backend._observe_context_dispatch(
                    "auxiliary-model", primary=False, payload={}, meter=None, stage_name="Stage 2")
                snap = await tracker.snapshot()
                reading = m.interpret_status(snap, request_id=ident)
                assert reading["attempt"] == 2
                assert reading["receiving_model"] == "auxiliary-model"
                assert reading["working_capacity"] is None
                assert reading["occupied"] is None and reading["input"] is None
                assert reading["generated"] is None and reading["request_total"] is None
                assert reading["prefill_processed"] is None and reading["cached_input"] is None
                assert reading["historical_total"]["tokens"] == 151000
            finally:
                k._BACKEND_CONTEXT_SINK.reset(token)

    asyncio.run(exercise())
    assert k._backend_context_counts({
        "usage": {"prompt_tokens": True, "completion_tokens": -1, "total_tokens": "9"},
        "occupied_tokens": 500,
    }) == {}
    assert k._backend_context_counts({"prompt_progress": {"total": 20, "cache": 5, "processed": 7}}) == {
        "input": (20, "backend_prompt_progress"),
        "prefill_processed": (7, "backend_prompt_progress"),
        "cached_input": (5, "backend_prompt_progress"),
    }
    assert k._backend_context_counts({"prompt_progress": {"total": 5, "cache": 2, "processed": 6}}) == {}
    assert k._backend_context_counts({"timings": {"prompt_n": 12, "cache_n": 8, "predicted_n": 4}}) == {
        "input": (20, "backend_timings"), "generated": (4, "backend_timings"),
        "cached_input": (8, "backend_timings"),
    }


def test_context_monitor_selects_independent_active_requests_and_rejects_invalid_occupancy():
    m = monitor()
    def sample(tokens, source="backend_usage"):
        return {"tokens": tokens, "source": source, "observed_at_unix": 500.0}

    payload = {
        "telemetry_status": "ok",
        "requests": [
            {"request_id": "first", "backend_request_active": True, "context_measurement": {
                "route_bound": True, "model": "first-model", "capacity": 128000,
                "capacity_verified": True, "input": sample(1000), "total": sample(151000),
                "occupied": sample(151000),
            }},
            {"request_id": "second", "backend_request_active": True, "context_measurement": {
                "route_bound": True, "model": "second-model", "capacity": 64000,
                "capacity_verified": True, "input": sample(8000),
                "occupied": sample(9000, "native_active_sequence"),
            }},
        ],
    }
    first = m.interpret_status(payload, request_id="first")
    second = m.interpret_status(payload, first, request_id="second")
    assert first["occupied"] is None and first["available"] is None
    assert second["receiving_model"] == "second-model"
    assert second["occupied"]["tokens"] == 9000 and second["available"] == 55000
    assert second["input"]["tokens"] == 8000 and second["request_total"] is None
    payload["requests"][1]["backend_request_active"] = False
    idle = m.interpret_status(payload, second, request_id="second")
    assert idle["occupied"] is None and idle["input"] is None
    assert idle["historical_input"]["tokens"] == 8000


def test_primary_display_preserves_real_usage_without_claiming_occupancy():
    m = monitor()

    def sample(tokens, source="backend_usage"):
        return {"tokens": tokens, "source": source, "observed_at_unix": 500.0}

    completed = {
        "model": "observed-model", "route_bound": True,
        "capacity": 140032, "capacity_verified": True,
        "input": sample(61499), "generated": sample(546), "total": sample(62045),
    }
    payload = {
        "telemetry_status": "ok", "working_context_length": 140032,
        "working_context_verified": True, "requests": [],
        "last_request": {"context_measurement": completed, "last_context_measurement": completed},
    }
    idle = m.interpret_status(payload)
    primary = m.primary_reading(idle)
    assert primary["label"] == "Previous inference · request total"
    assert primary["tokens"] == 62045 and primary["capacity"] == 140032
    assert primary["fraction"] is None
    assert idle["occupied"] is None and idle["available"] is None

    # A new receiving route cannot inherit another dispatch's capacity.
    entry = {"request_id": "current", "backend_request_active": True,
             "context_measurement": {"route_bound": True, "model": "different-model",
                                     "capacity": 64000, "capacity_verified": True},
             "last_context_measurement": completed}
    payload["requests"] = [entry]
    primary = m.primary_reading(m.interpret_status(payload))
    assert primary["tokens"] == 62045 and primary["capacity"] == 140032
    entry["context_measurement"]["input"] = sample(17000)
    primary = m.primary_reading(m.interpret_status(payload))
    assert primary["label"] == "Current inference · input"
    assert primary["tokens"] == 17000 and primary["capacity"] == 64000
    assert primary["fraction"] is None
    entry["context_measurement"]["total"] = sample(71000)
    primary = m.primary_reading(m.interpret_status(payload))
    assert primary["tokens"] == 71000 and primary["fraction"] is None
    entry["context_measurement"]["occupied"] = sample(20000, "native_active_sequence")
    reading = m.interpret_status(payload)
    primary = m.primary_reading(reading)
    assert primary["tokens"] == 20000
    assert primary["fraction"] == 20000 / 64000
    assert reading["available"] == 44000

    payload["telemetry_status"] = "degraded"
    assert m.primary_reading(m.interpret_status(payload))["tokens"] is None


def test_active_monitor_displays_runtime_history_separately_and_live_bytes():
    m = monitor()
    sample = {"tokens": 16000, "source": "backend_usage", "observed_at_unix": 500.0}
    old = {"model": "old-model", "capacity": 32000, "capacity_verified": True, "route_bound": True,
           "total": sample}
    current = {"model": "new-model", "capacity": 64000, "capacity_verified": True,
               "route_bound": True, "retirement": {"reasoning_chars": 120, "tool_messages": 2}}
    active = {"request_id": "selected", "transport": "stream", "backend_request_active": True,
              "context_measurement": current,
              "backend_stream_bytes": {"reasoning": 31, "content": 7, "tool_arguments": 0}}
    payload = {"requests": [active], "last_request": {"request_id": "other", "last_context_measurement": old},
               "telemetry_status": "ok"}
    reading = m.interpret_status(payload, request_id="selected")
    assert reading["historical_scope"] == "runtime"
    assert reading["historical_model"] == "old-model"
    assert reading["input"] is None and reading["occupied"] is None and reading["available"] is None
    assert reading["stream_bytes"] == active["backend_stream_bytes"]
    assert reading["retirement"] == current["retirement"]
    prior = m.primary_reading(reading)
    assert prior["label"].startswith("Last completed runtime inference")
    assert prior["capacity"] == 32000 and prior["fraction"] is None
    assert prior["bar_basis"] == "logical_observed" and prior["bar_fraction"] == .5

    current["total"] = {**sample, "tokens": 72000}
    primary = m.primary_reading(m.interpret_status(payload))
    assert primary["fraction"] is None and primary["bar_fraction"] == 1.0
    assert "exceed" in primary["detail"]
    current["occupied"] = {**sample, "tokens": 32000, "source": "native_active_sequence"}
    primary = m.primary_reading(m.interpret_status(payload))
    assert primary["bar_basis"] == "physical_occupied" and primary["fraction"] == .5
    payload["telemetry_status"] = "degraded"
    reading = m.interpret_status(payload)
    assert not reading["stream_bytes"] and reading["retirement"] is None
    assert m.primary_reading(reading)["bar_fraction"] is None


def test_legacy_history_and_ipv6_loopback():
    m = monitor()
    reading = m.interpret_status({"last_request": {"backend_total_tokens": 123}})
    assert reading["historical_legacy"] == ("request total", 123)
    env = {"JACK_CONTEXT_MONITOR_PORT": "8010", "JACK_CONTEXT_MONITOR_RUNTIME_ID": "test",
           "JACK_CONTEXT_MONITOR_HOST": "::1", "JACK_CONTEXT_MONITOR_TOKEN": "local"}
    assert m._status_url_and_token(env) == ("http://[::1]:8010/jack/runtime/status", "local", "test")
    for invalid in ("localhost", "0.0.0.0", "example.com", "::", "127.0.0.1:1234"):
        with pytest.raises(ValueError, match="loopback"):
            m._status_url_and_token({**env, "JACK_CONTEXT_MONITOR_HOST": invalid})


def test_retirement_observation_is_request_local_and_binds_to_dispatch(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path)
    backend = k.BACKEND
    async def run(retired):
        async with k.KERNEL._activity_request_scope("stream"):
            history = [{"role": "user", "content": "earlier"},
                       {"role": "assistant", "content": "answer", "reasoning_content": "x" * retired},
                       {"role": "user", "content": "current"}]
            projected = k.compact_incoming_history(history)
            assert "reasoning_content" not in projected[1]
            assert history[1]["reasoning_content"] == "x" * retired
            assert k._CONTEXT_RETIREMENT_COUNTS.get() == (retired, 0)
            await asyncio.sleep(0)
            await backend._observe_context_dispatch("test-model", primary=True,
                payload={"messages": projected}, meter=None, stage_name="Stage 1")
            ident = k.KERNEL.activity._current_request_id.get()
            status = (await k.KERNEL.activity.snapshot())["requests"]
            entry = next(x for x in status if x["request_id"] == ident)
            assert entry["context_measurement"]["retirement"] == {
                "reasoning_chars": retired, "tool_messages": 0}
            assert "x" * retired not in json.dumps(entry["context_measurement"])
            from jack_phase11_privacy import PrivacyBoundary
            credential_policy = types.SimpleNamespace(credentials=[types.SimpleNamespace(value="x" * retired)])
            canary_policy = types.SimpleNamespace(canaries=types.SimpleNamespace(_patterns=[]))
            assert PrivacyBoundary(credential_policy, canary_policy).permits_diagnostic(
                entry["context_measurement"]["retirement"])
            await asyncio.sleep(0)
    async def exercise():
        await asyncio.gather(run(51), run(83))
        assert k._CONTEXT_RETIREMENT_COUNTS.get() is None
    asyncio.run(exercise())
