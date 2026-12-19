"""Offline tests for Codex qualification evidence, not live agent certification."""
import json

from Codex.qualify_cli import cases, exact_line, summarize_events, save_report


def test_event_summary_distinguishes_reply_and_shell(tmp_path):
    path = tmp_path / "events.jsonl"
    marker = "JACK_TEST"
    events = [
        {"type": "item.completed", "item": {"type": "agent_message", "text": marker}},
        {"type": "item.completed", "item": {"type": "command_execution",
          "exit_code": 1, "aggregated_output": marker, "status": "failed"}},
        {"type": "turn.completed"},
    ]
    path.write_text("\n".join(map(json.dumps, events)) + "\nnot json\n", encoding="utf-8")
    result = summarize_events(path, marker)
    assert result["marker_in_reply"]
    assert not result["marker_in_successful_shell"]
    assert result["turn_completed"]
    assert result["malformed_lines"] == 1
    assert result["completed_items"] == {"command_execution:failed": 1}


def test_successful_shell_output_observed(tmp_path):
    path = tmp_path / "events.jsonl"
    path.write_text(json.dumps({"type": "item.completed", "item": {
        "type": "command_execution", "exit_code": 0,
        "aggregated_output": "MARK", "status": "completed"}}), encoding="utf-8")
    result = summarize_events(path, "MARK")
    assert result["marker_in_successful_shell"]
    assert not result["turn_completed"]


def test_exact_output_rejects_extra_content(tmp_path):
    path = tmp_path / "result.txt"
    assert not exact_line(path, "MARK")
    for payload in (b"MARK\n", b"MARK\r\n"):
        path.write_bytes(payload)
        assert exact_line(path, "MARK")
    for payload in (b"MARK", b"MARK\nextra", b" MARK\n"):
        path.write_bytes(payload)
        assert not exact_line(path, "MARK")


def test_cases_keep_native_sandbox():
    entries = {name: sandbox for name, sandbox, _ in cases("MARK")}
    assert entries == {
        "inference": "read-only", "shell_read": "read-only",
        "workspace_write": "workspace-write", "native_patch": "workspace-write",
        "multi_tool": "workspace-write", "read_only_probe": "read-only",
    }


def test_report_replacement(tmp_path):
    save_report(tmp_path, {"status": "incomplete"})
    save_report(tmp_path, {"status": "observations_collected"})
    assert json.loads((tmp_path / "report.json").read_text()) == {
        "status": "observations_collected"}
    assert not (tmp_path / "report.tmp").exists()



def test_context_resolution_preserves_binding(monkeypatch):
    from dataclasses import replace
    from Codex import qualify_cli as q
    initial = q.connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")
    resolved = replace(initial, context_window=131072)
    monkeypatch.setattr(q.connections, "verify_runtime", lambda *args: resolved)
    report = {}
    assert q.refresh_runtime({}, "", initial, report) == resolved
    assert report["context_window_changes"][0]["previous"] is None
    assert report["context_window_changes"][0]["current"] == 131072


def test_binding_changes_still_rejected(monkeypatch):
    import pytest
    from dataclasses import replace
    from Codex import qualify_cli as q
    initial = q.connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")
    for field, value in (("runtime_id", "other"), ("lane_id", "other"),
                         ("host", "::1"), ("port", 8002), ("model", "other")):
        changed = replace(initial, **{field: value})
        monkeypatch.setattr(q.connections, "verify_runtime", lambda *args: changed)
        with pytest.raises(RuntimeError):
            q.refresh_runtime({}, "", initial, {})


def test_explicit_environment_token_is_consumed(monkeypatch):
    import os
    import pytest
    from Codex import qualify_cli as q
    monkeypatch.setenv("JACK_CODEX_QUAL_TOKEN", "fixture-secret")
    monkeypatch.setattr(q.getpass, "getpass", lambda *args: pytest.fail("unexpected prompt"))
    assert q.selected_token(False, True) == "fixture-secret"
    assert "JACK_CODEX_QUAL_TOKEN" not in os.environ
    with pytest.raises(ValueError):
        q.selected_token(False, True)
    monkeypatch.setenv("JACK_CODEX_QUAL_TOKEN", "not-selected")
    assert q.selected_token(False, False) == ""
    assert "JACK_CODEX_QUAL_TOKEN" not in os.environ


def test_interactive_token_remains_supported(monkeypatch):
    from Codex import qualify_cli as q
    monkeypatch.setattr(q.getpass, "getpass", lambda *args: "interactive")
    assert q.selected_token(True, False) == "interactive"


def test_case_preserves_observations_with_locked_home(monkeypatch, tmp_path):
    from contextlib import contextmanager
    from types import SimpleNamespace
    from Codex import qualify_cli as q
    home = tmp_path / "locked-home"
    home.mkdir()

    @contextmanager
    def session(*args):
        yield home

    def run(args, **kwargs):
        kwargs["stdout"].write(b'{"type":"turn.completed"}\n')
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(q.connections, "_codex_session_home", session)
    monkeypatch.setattr(q.subprocess, "run", run)
    runtime = q.connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")
    outcome = q.run_case(tmp_path, "inference", "read-only", "prompt",
                         "MARK", ["codex"], runtime, "", 10)
    assert outcome["turn_completed"] and outcome["returncode"] == 0
    assert not outcome["temporary_home_removed"]
    assert outcome["residual_session_home"] == str(home)



def test_six_session_wave_has_distinct_cases_and_markers():
    from Codex import qualify_cli as q
    specs = q.concurrent_specs("native", 6, tools=True)
    assert len(specs) == 6
    assert len({spec[0] for spec in specs}) == 6
    assert len({spec[3] for spec in specs}) == 6
    assert {spec[0].split("_", 2)[2] for spec in specs} == {
        name for name, _, _ in q.cases("MARK")}
    sustained = q.concurrent_specs("sustained", 6)
    assert len({spec[3] for spec in sustained + specs}) == 12
    assert all(spec[1] == "read-only" for spec in sustained)


def test_native_event_identity_and_incomplete_lifecycle(tmp_path):
    events = [
        {"type": "thread.started", "thread_id": "thread-a"},
        {"type": "item.started", "item": {"id": "item-a"}},
        {"type": "item.started", "item": {"id": "item-a"}},
        {"type": "item.started", "item": {"id": "item-b"}},
        {"type": "item.completed", "item": {"id": "item-a", "type": "command_execution"}},
        {"type": "item.completed", "item": {"id": "item-a", "type": "command_execution"}},
    ]
    path = tmp_path / "events.jsonl"
    path.write_text("\n".join(map(json.dumps, events)), encoding="utf-8")
    result = summarize_events(path, "MARK")
    assert result["native_thread_ids"] == ["thread-a"]
    assert result["native_items_started"] == 2
    assert result["native_items_completed"] == 1
    assert result["native_items_without_completion"] == 1
    assert result["native_duplicate_starts"] == 1
    assert result["native_duplicate_completions"] == 1
    assert result["native_event_evidence_only"] is True


def test_concurrent_wave_preserves_siblings_and_reports_anomalies(monkeypatch, tmp_path):
    from threading import Barrier
    from Codex import qualify_cli as q
    specs = q.concurrent_specs("native", 6, tools=True)
    barrier = Barrier(6)

    def run(root, name, sandbox, prompt, marker, command, runtime, token, timeout):
        barrier.wait(timeout=10)
        index = int(name.split("_")[1])
        if index == 1:
            raise OSError("private diagnostic")
        return {
            "case": name, "marker": marker,
            "native_thread_ids": ["collision" if index in (2, 3) else name],
            "temporary_home_removed": index != 4,
            "timeout": index == 5,
        }

    monkeypatch.setattr(q, "run_case", run)
    wave = q.run_concurrent_wave(tmp_path, "native", specs, ["codex"],
                                 None, "", 10, 6)
    assert len(wave["cases"]) == 6
    assert wave["cases"][0]["runner_error"] == "OSError"
    assert "private diagnostic" not in json.dumps(wave)
    assert wave["cross_case_thread_id_collisions"] == 1
    assert wave["distinct_native_threads"] == 4
    assert not wave["native_session_identity_complete"]
    assert not wave["all_session_homes_removed"]
    assert wave["requires_descendant_inspection"]


def test_concurrent_wave_reports_clean_independent_sessions(monkeypatch, tmp_path):
    from Codex import qualify_cli as q
    specs = q.concurrent_specs("initial", 6)

    def run(root, name, sandbox, prompt, marker, command, runtime, token, timeout):
        return {"case": name, "marker": marker, "native_thread_ids": [name],
                "temporary_home_removed": True, "timeout": False}

    monkeypatch.setattr(q, "run_case", run)
    wave = q.run_concurrent_wave(tmp_path, "initial", specs, ["codex"],
                                 None, "", 10, 6)
    assert wave["distinct_native_threads"] == 6
    assert wave["cross_case_thread_id_collisions"] == 0
    assert wave["native_session_identity_complete"]
    assert wave["all_session_homes_removed"]
    assert not wave["requires_descendant_inspection"]


def test_port_selection_uses_live_identity_not_configured_model(monkeypatch):
    from Codex import qualify_cli as q
    item = {"runtime_id": "active", "lane_id": "lane", "status": "ready",
            "endpoint": {"actual_host": "127.0.0.1", "actual_port": 8001},
            "backend": {"configured_model": None, "max_concurrent_requests": 6}}
    stale = dict(item, runtime_id="stale")
    wrong_lane = dict(item, lane_id="wrong")
    calls = []
    def request(host, port, path, token=""):
        calls.append((host, port, path, token))
        if path == "/":
            return {"name": "Jack Kernel", "runtime_id": "active", "lane_id": "lane"}
        return {"current_runtime_id": "active", "runtimes": [stale, wrong_lane, item]}
    monkeypatch.setattr(q.connections, "_identity_request", request)
    assert q.select_runtime_manifest(8001, "fixture") == item
    assert calls == [("127.0.0.1", 8001, "/", ""),
                     ("127.0.0.1", 8001, "/jack/runtimes", "fixture")]


def test_port_selection_never_sends_token_to_unidentified_listener(monkeypatch):
    import pytest
    from Codex import qualify_cli as q
    def request(host, port, path, token=""):
        assert path == "/" and not token
        return {"name": "Other server"}
    monkeypatch.setattr(q.connections, "_identity_request", request)
    with pytest.raises(ValueError, match="does not identify"):
        q.select_runtime_manifest(8001, "fixture")


def test_port_selection_rejects_stale_or_ambiguous_registration(monkeypatch):
    import pytest
    from Codex import qualify_cli as q
    item = {"runtime_id": "active", "lane_id": "lane", "status": "ready",
            "endpoint": {"actual_host": "127.0.0.1", "actual_port": 8001}}
    for entries in ([dict(item, lane_id="wrong")], [item, item],
                    [dict(item, status="stopping")]):
        def request(host, port, path, token=""):
            if path == "/":
                return {"name": "Jack Kernel", "runtime_id": "active", "lane_id": "lane"}
            return {"current_runtime_id": "active", "runtimes": entries}
        monkeypatch.setattr(q.connections, "_identity_request", request)
        with pytest.raises(ValueError, match="unique ready registration"):
            q.select_runtime_manifest(8001, "")


def test_backend_model_is_resolved_and_bound_to_selected_runtime(monkeypatch):
    import pytest
    from Codex import qualify_cli as q
    runtime = q.connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")
    health = {"name": "Jack Kernel", "runtime_id": "r", "lane_id": "l",
              "virtual_model": "jack", "backend_model": "ling-3.0-tiny"}
    def request(host, port, path, token=""):
        assert (host, port, path, token) == ("127.0.0.1", 8001, "/health", "fixture")
        return health
    monkeypatch.setattr(q.connections, "_identity_request", request)
    assert q.verify_backend_model(runtime, "fixture", "ling-3.0-tiny") == "ling-3.0-tiny"
    with pytest.raises(ValueError, match="backend model"):
        q.verify_backend_model(runtime, "fixture", "another-model")
    health["lane_id"] = "wrong"
    with pytest.raises(ValueError, match="identity changed"):
        q.verify_backend_model(runtime, "fixture", "ling-3.0-tiny")


def test_output_root_preserves_windows_inherited_acl(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import Mock
    from Codex import qualify_cli as q
    root = Mock()
    monkeypatch.setattr(q, "os", SimpleNamespace(name="nt"))
    q.create_output_root(root)
    root.mkdir.assert_called_once_with(parents=False, exist_ok=False)


def test_output_root_keeps_posix_private_mode(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import Mock
    from Codex import qualify_cli as q
    root = Mock()
    monkeypatch.setattr(q, "os", SimpleNamespace(name="posix"))
    q.create_output_root(root)
    root.mkdir.assert_called_once_with(mode=0o700, parents=False, exist_ok=False)


def test_output_root_never_reuses_existing_directory(tmp_path):
    import pytest
    from Codex import qualify_cli as q
    root = tmp_path / "evidence"
    q.create_output_root(root)
    assert root.is_dir()
    with pytest.raises(FileExistsError):
        q.create_output_root(root)


def test_shell_result_encoding_accepts_exact_bom_text_only(tmp_path):
    from Codex import qualify_cli as q
    path = tmp_path / "result.txt"
    for newline in ("\n", "\r\n"):
        for encoding in ("utf-16", "utf-8-sig"):
            path.write_bytes(("MARK" + newline).encode(encoding))
            assert q.exact_line(path, "MARK", shell_text=True)
            assert not q.exact_line(path, "MARK")
            path.write_bytes(("MARK" + newline + "extra").encode(encoding))
            assert not q.exact_line(path, "MARK", shell_text=True)
    path.write_bytes("MARK\r\n".encode("utf-16-le"))
    assert not q.exact_line(path, "MARK", shell_text=True)

def test_app_server_lifecycle_matches_turn_and_waits_for_settlement(tmp_path):
    import asyncio
    from collections import deque
    from Codex import qualify_lifecycle as q
    runtime = q.connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")

    class FakeRpc:
        def __init__(self):
            self.requests = []
            self.events = deque()
            self.turns = 0

        async def send(self, message):
            assert message == {"method": "initialized"}

        async def request(self, method, params):
            self.requests.append((method, params))
            if method == "initialize":
                return {}
            if method == "thread/start":
                return {"thread": {"id": "t", "ephemeral": True}, "model": "jack",
                        "modelProvider": "p", "cwd": str(tmp_path),
                        "approvalPolicy": "never",
                        "sandbox": {"type": "readOnly", "networkAccess": False}}
            if method == "turn/start":
                self.turns += 1
                turn = str(self.turns)
                if turn == "1":
                    self.events.extend([
                        {"method": "item/agentMessage/delta", "params": {
                            "threadId": "foreign", "turnId": "1", "delta": "x"}},
                        {"method": "item/agentMessage/delta", "params": {
                            "threadId": "t", "turnId": "1", "delta": "x"}},
                    ])
                else:
                    marker = params["input"][0]["text"].split()[-1]
                    self.events.extend([
                        {"method": "turn/completed", "params": {
                            "threadId": "t", "turn": {"id": "1", "status": "interrupted"}}},
                        {"method": "item/completed", "params": {
                            "threadId": "t", "turnId": "2",
                            "item": {"type": "agentMessage", "text": marker}}},
                        {"method": "turn/completed", "params": {
                            "threadId": "t", "turn": {"id": "2", "status": "completed"}}},
                    ])
                return {"turn": {"id": turn}}
            assert method == "turn/interrupt"
            assert params == {"threadId": "t", "turnId": "1"}
            self.events.append({"method": "turn/completed", "params": {
                "threadId": "t", "turn": {"id": "1", "status": "interrupted"}}})
            return {}

        async def event(self):
            return self.events.popleft()

    rpc = FakeRpc()
    report = {}
    asyncio.run(q.run_probe(rpc, runtime, "p", tmp_path, report))
    assert [m for m, _ in rpc.requests] == [
        "initialize", "thread/start", "turn/start", "turn/interrupt", "turn/start"]
    assert report["status"] == "observations_collected"
    assert report["interrupt_acknowledged"]
    assert report["interrupted_turn_status"] == "interrupted"
    assert report["followup_turn_status"] == "completed"
    assert report["followup_marker_observed"]


def test_app_server_ack_is_not_interrupted_settlement(tmp_path):
    import asyncio
    from collections import deque
    from Codex import qualify_lifecycle as q
    runtime = q.connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")

    class FakeRpc:
        events = deque([
            {"method": "item/agentMessage/delta", "params": {
                "threadId": "t", "turnId": "1", "delta": "x"}},
            {"method": "turn/completed", "params": {
                "threadId": "t", "turn": {"id": "1", "status": "completed"}}},
        ])
        async def send(self, msg):
            pass
        async def request(self, method, params):
            if method in {"initialize", "turn/interrupt"}:
                return {}
            if method == "thread/start":
                return {"thread": {"id": "t", "ephemeral": True}, "model": "jack",
                        "modelProvider": "p", "cwd": str(tmp_path),
                        "approvalPolicy": "never",
                        "sandbox": {"type": "readOnly", "networkAccess": False}}
            assert method == "turn/start" and not getattr(self, "started", False)
            self.started = True
            return {"turn": {"id": "1"}}
        async def event(self):
            return self.events.popleft()

    report = {}
    asyncio.run(q.run_probe(FakeRpc(), runtime, "p", tmp_path, report))
    assert report["interrupt_acknowledged"]
    assert report["status"] == "interruption_not_observed"
    assert "followup_turn_id" not in report


def test_app_server_rejects_effective_provider_or_sandbox_drift(tmp_path):
    import pytest
    from Codex import qualify_lifecycle as q
    runtime = q.connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")
    good = {"thread": {"id": "t", "ephemeral": True}, "model": "jack",
            "modelProvider": "p", "cwd": str(tmp_path),
            "approvalPolicy": "never",
            "sandbox": {"type": "readOnly", "networkAccess": False}}
    assert q.verify_thread(good, runtime, "p", tmp_path) == "t"
    for change in ({"modelProvider": "cloud"}, {"model": "other"},
                   {"approvalPolicy": "on-request"},
                   {"sandbox": {"type": "readOnly", "networkAccess": True}},
                   {"sandbox": {"type": "dangerFullAccess"}},
                   {"thread": {"id": "t", "ephemeral": False}},
                   {"cwd": str(tmp_path / "other")}):
        with pytest.raises(q.ProbeError):
            q.verify_thread(dict(good, **change), runtime, "p", tmp_path)


def test_app_server_never_answers_server_approval_requests():
    import asyncio
    import pytest
    from types import SimpleNamespace
    from Codex import qualify_lifecycle as q

    async def check():
        class Reader:
            async def readline(self):
                return b'{"id":4,"method":"item/commandExecution/requestApproval","params":{}}\n'
        rpc = q.Rpc(SimpleNamespace(stdout=Reader()), 1)
        with pytest.raises(q.ProbeError, match="unexpected_server_request"):
            await rpc.read()

    asyncio.run(check())


def test_app_server_preserves_notifications_before_rpc_response():
    import asyncio
    from collections import deque
    from types import SimpleNamespace
    from Codex import qualify_lifecycle as q

    async def check():
        frames = deque([
            b'{"method":"turn/completed","params":{"threadId":"t","turn":{"id":"1","status":"interrupted"}}}\n',
            b'{"id":1,"result":{}}\n',
        ])
        class Reader:
            async def readline(self):
                return frames.popleft()
        class Writer:
            def write(self, data):
                assert json.loads(data)["method"] == "turn/interrupt"
            async def drain(self):
                pass
        rpc = q.Rpc(SimpleNamespace(stdout=Reader(), stdin=Writer()), 1)
        assert await rpc.request("turn/interrupt", {"threadId": "t", "turnId": "1"}) == {}
        method, event = q.scoped_event(await rpc.event(), "t", "1")
        assert method == "turn/completed" and event["status"] == "interrupted"

    asyncio.run(check())


def test_native_process_fixture_uses_exact_marker():
    from Codex import qualify_lifecycle as q
    marker = "JACK_PROCESS_test"
    command = q.process_fixture_command(marker)
    assert marker in command and q._PROCESS_SCRIPT in command


def test_native_process_observation_requires_ancestry_and_exact_argv():
    from types import SimpleNamespace
    import pytest
    from Codex import qualify_lifecycle as q

    class Error(Exception):
        pass

    def child(pid, argv, created=100, running=True):
        return SimpleNamespace(pid=pid, cmdline=lambda: argv,
                               create_time=lambda: created,
                               is_running=lambda: running)
    marker = "JACK_PROCESS_test"
    exact = ["python", "-c", q._PROCESS_SCRIPT, marker]
    good = child(10, exact)
    children = [child(11, ["python", "-c", "other", marker]),
                child(12, exact, 50), child(13, exact, running=False), good]
    observer = SimpleNamespace(Error=Error, Process=lambda pid:
                               SimpleNamespace(children=lambda recursive: children))
    assert q.find_fixture_process(observer, 1, marker, 100) is good
    children.append(child(14, exact))
    with pytest.raises(q.ProbeError, match="ambiguous_fixture_process"):
        q.find_fixture_process(observer, 1, marker, 100)


def test_native_process_probe_does_not_equate_turn_interrupt_with_process_exit(tmp_path, monkeypatch):
    import asyncio
    from collections import deque
    from types import SimpleNamespace
    from Codex import qualify_lifecycle as q

    runtime = q.connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")

    class FakeRpc:
        process = SimpleNamespace(pid=1, returncode=None)

        def __init__(self, survives):
            self.events = deque()
            self.turns = 0
            self.survives = survives
            self.interrupted = False

        async def send(self, message):
            assert message == {"method": "initialized"}

        async def request(self, method, params):
            if method == "initialize":
                return {}
            if method == "thread/start":
                return {"thread": {"id": "t", "ephemeral": True},
                        "model": "jack", "modelProvider": "p", "cwd": str(tmp_path),
                        "approvalPolicy": "never",
                        "sandbox": {"type": "readOnly", "networkAccess": False}}
            if method == "turn/start":
                self.turns += 1
                turn = str(self.turns)
                marker = params["input"][0]["text"].split()[-1].strip("'")
                if turn == "1":
                    self.events.append({"method": "item/started", "params": {
                        "threadId": "t", "turnId": turn, "item": {
                            "id": "command", "type": "commandExecution",
                            "command": params["input"][0]["text"]}}})
                else:
                    self.events.extend([
                        {"method": "item/completed", "params": {
                            "threadId": "t", "turnId": turn,
                            "item": {"type": "agentMessage", "text": marker}}},
                        {"method": "turn/completed", "params": {
                            "threadId": "t", "turn": {"id": turn, "status": "completed"}}},
                    ])
                return {"turn": {"id": turn}}
            assert method == "turn/interrupt"
            assert params == {"threadId": "t", "turnId": "1"}
            self.interrupted = True
            self.events.append({"method": "turn/completed", "params": {
                "threadId": "t", "turn": {"id": "1", "status": "interrupted"}}})
            return {}

        async def event(self):
            return self.events.popleft()

    for survives in (False, True):
        rpc = FakeRpc(survives)
        process = SimpleNamespace(pid=123, create_time=lambda: q.time.time() - 1)
        monkeypatch.setattr(q, "find_fixture_process", lambda *args: process)
        monkeypatch.setattr(q, "fixture_process_alive",
                            lambda *args: survives or not rpc.interrupted)
        monkeypatch.setattr(q, "_PROCESS_SETTLEMENT_LIMIT", 0.01 if survives else 15)
        report = {}
        survivor = asyncio.run(q.run_native_process_probe(
            rpc, runtime, "p", tmp_path, report, None))
        assert survivor is (process if survives else None)
        assert report["interrupt_acknowledged"]
        assert report["interrupted_turn_status"] == "interrupted"
        assert report["fixture_process_alive_after_interrupt"] is survives
        if survives:
            assert report["status"] == "process_survived_interrupt"
            assert rpc.turns == 1
        else:
            assert report["status"] == "observations_collected"
            assert rpc.turns == 2


def test_session_teardown_observation_requires_bounded_graceful_owned_exit(monkeypatch):
    from types import SimpleNamespace
    from Codex import qualify_lifecycle as q

    monkeypatch.setattr(q.time, "time", lambda: 100.0)
    good = {"status": "process_survived_interrupt",
            "fixture_alive_before_app_server_close": True,
            "forced_app_server_stop": False,
            "app_server_returncode": 0}
    cases = [
        ({}, False, 30, True),
        ({}, True, 30, False),
        ({}, False, 89, False),
        ({}, False, -1, False),
        ({"fixture_alive_before_app_server_close": False}, False, 30, False),
        ({"forced_app_server_stop": True}, False, 30, False),
        ({"app_server_returncode": 1}, False, 30, False),
        ({"status": "process_settlement_too_late"}, False, 30, False),
    ]
    for changes, alive, age, expected in cases:
        report = dict(good, **changes)
        fixture = SimpleNamespace(create_time=lambda: 100.0 - age)
        monkeypatch.setattr(q, "fixture_process_alive",
                            lambda observer, process: alive)
        q.record_session_teardown_observation(None, fixture, report)
        assert report["fixture_alive_after_app_server_close"] is alive
        assert report["fixture_age_after_app_server_close_seconds"] == age
        assert report["session_teardown_settlement"] == (
            "observed for the exact fixture only" if expected else "not qualified")
        assert report["status"] == dict(good, **changes)["status"]


def test_owned_scope_evidence_is_separate_from_native_cancellation():
    from Codex import qualify_lifecycle as q

    good = {
        "status": "process_survived_interrupt",
        "owned_scope_bootstrap_member": True,
        "owned_scope_fixture_member": True,
        "owned_scope_fixture_member_before_close": True,
        "fixture_alive_before_app_server_close": True,
        "fixture_alive_after_app_server_close": False,
        "fixture_age_after_app_server_close_seconds": 30,
        "owned_scope_members_after_close": 0,
        "owned_scope_forced_teardown": True,
        "app_server_returncode": 1,
    }
    q.record_owned_scope_observation(good)
    assert good["managed_session_settlement"] == "owned scope terminated"
    assert good["status"] == "process_survived_interrupt"
    for change in (
        {"owned_scope_bootstrap_member": False},
        {"owned_scope_fixture_member": False},
        {"owned_scope_fixture_member_before_close": False},
        {"fixture_alive_before_app_server_close": False},
        {"fixture_alive_after_app_server_close": True},
        {"fixture_age_after_app_server_close_seconds": 90},
        {"owned_scope_members_after_close": 1},
        {"unjoined_bootstrap_forced_stop": True},
        {"app_server_returncode": None},
        {"owned_scope_forced_teardown": None, "app_server_returncode": 0},
    ):
        candidate = dict(good, **change)
        q.record_owned_scope_observation(candidate)
        assert candidate["managed_session_settlement"] == "not qualified"
    graceful = dict(good, owned_scope_forced_teardown=False, app_server_returncode=0)
    q.record_owned_scope_observation(graceful)
    assert graceful["managed_session_settlement"] == "owned scope closed gracefully"
    native = dict(graceful, status="observations_collected",
                  fixture_process_alive_after_interrupt=False)
    q.record_owned_scope_observation(native)
    assert native["managed_session_settlement"] == "native settlement; owned scope closed"


def test_windows_job_owned_sibling_isolation(tmp_path):
    """Exercise actual OS ownership with two synthetic stdlib children.

    No model, Codex installation, backend or privileged credential required.
    Never kill a PID or use an existing user's process.
    """
    import asyncio
    import os
    import sys
    import pytest

    if os.name != "nt":
        pytest.skip("Windows Job Object feasibility")
    from Codex.windows_session_scope import WindowsSessionScope

    executable = getattr(sys, "_base_executable", sys.executable)
    stubborn = ("import os, sys, time; print(os.getpid(), flush=True); "
                "sys.stdin.readline(); time.sleep(30)")
    cooperative = ("import os, sys; print(os.getpid(), flush=True); "
                   "print(sys.stdin.readline().strip(), flush=True); sys.stdin.read()")

    async def check():
        first = second = None
        try:
            with WindowsSessionScope() as a, WindowsSessionScope() as b:
                first = await a.launch([executable, "-I", "-S", "-c", stubborn],
                                       cwd=tmp_path, env=dict(os.environ))
                first_pid = int(await asyncio.wait_for(first.stdout.readline(), 10))
                second = await b.launch([executable, "-I", "-S", "-c", cooperative],
                                        cwd=tmp_path, env=dict(os.environ))
                second_pid = int(await asyncio.wait_for(second.stdout.readline(), 10))
                assert a.contains(first.pid) and a.contains(first_pid)
                assert b.contains(second.pid) and b.contains(second_pid)
                assert not a.contains(second.pid) and not a.contains(second_pid)
                assert not b.contains(first.pid) and not b.contains(first_pid)
                first_report = {}
                await a.settle(first, first_report)
                assert first_report["owned_scope_forced_teardown"] is True
                assert first_report["owned_scope_members_after_close"] == 0
                assert not first_report.get("unjoined_bootstrap_forced_stop")
                assert second.returncode is None and b.contains(second_pid)
                second.stdin.write(b"sibling-alive\n")
                await second.stdin.drain()
                assert (await asyncio.wait_for(second.stdout.readline(), 5)).strip() == b"sibling-alive"
                second_report = {}
                await b.settle(second, second_report)
                assert second_report["owned_scope_forced_teardown"] is False
                assert second_report["owned_scope_members_after_close"] == 0
                assert second_report["app_server_returncode"] == 0
        finally:
            # The context managers close only their own job handles.
            # Reap their original bootstrap handles even if an assertion fails.
            for process in (first, second):
                if process is not None:
                    await asyncio.wait_for(process.wait(), 10)

    asyncio.run(check())


def test_windows_foreground_scope_settles_owned_residual_processes(tmp_path):
    """Synthetic foreground ownership exercise, not stock CLI qualification."""
    import os
    import sys
    import pytest

    if os.name != "nt":
        pytest.skip("Windows Job Object foreground feasibility")
    from Codex.windows_session_scope import WindowsSessionScope
    executable = getattr(sys, "_base_executable", sys.executable)
    script = ("import subprocess, sys; subprocess.Popen([sys.executable, "
              "'-I', '-S', '-c', 'import time; time.sleep(30)'], close_fds=True)")
    with WindowsSessionScope() as scope:
        process = scope.launch_foreground([executable, "-I", "-S", "-c", script],
                                          cwd=tmp_path, env=dict(os.environ))
        assert process.wait(timeout=10) == 0
        assert scope.active_count() >= 1
        report = {}
        scope.settle_foreground(process, report)
        assert report["owned_scope_forced_teardown"] is True
        assert report["owned_scope_members_after_close"] == 0
        assert report["foreground_returncode"] == 0


def test_windows_foreground_scope_graceful_exit(tmp_path):
    import os
    import sys
    import pytest

    if os.name != "nt":
        pytest.skip("Windows Job Object foreground feasibility")
    from Codex.windows_session_scope import WindowsSessionScope
    executable = getattr(sys, "_base_executable", sys.executable)
    with WindowsSessionScope() as scope:
        process = scope.launch_foreground([executable, "-I", "-S", "-c", "pass"],
                                          cwd=tmp_path, env=dict(os.environ))
        assert process.wait(timeout=10) == 0
        report = {}
        scope.settle_foreground(process, report)
        assert report["owned_scope_forced_teardown"] is False
        assert report["owned_scope_members_after_close"] == 0


def test_qualification_windows_sandbox_override_preserves_other_settings(monkeypatch):
    from Codex import qualify_cli as q
    from types import SimpleNamespace
    # Do not globally change os.name: pathlib/pytest may use it.
    monkeypatch.setattr(q, "os", SimpleNamespace(name="nt"))
    original = ["-c", 'windows.sandbox="unelevated"', "-c", 'features.plugins=false',
                "-c", 'approval_policy="never"']
    changed = q.qualification_windows_sandbox(original, "elevated")
    assert original[1] == 'windows.sandbox="unelevated"'
    assert changed[1] == 'windows.sandbox="elevated"'
    assert changed[2:] == original[2:]
    assert q.qualification_windows_sandbox(original) is original
    import pytest
    with pytest.raises(ValueError):
        q.qualification_windows_sandbox([], "elevated")
    with pytest.raises(ValueError):
        q.qualification_windows_sandbox(original + original, "elevated")
    with pytest.raises(ValueError):
        q.qualification_windows_sandbox(original, "disabled")
    monkeypatch.setattr(q, "os", SimpleNamespace(name="posix"))
    with pytest.raises(ValueError):
        q.qualification_windows_sandbox(original, "elevated")


def test_managed_inspection_case_preserves_native_negative_control():
    from Codex import qualify_cli as q
    entries = q.cases("PRIVATE_MARKER", managed_inspection=True)
    managed = next(entry for entry in entries if entry[0] == "managed_inspection")
    assert managed[1] == "read-only" and "PRIVATE_MARKER" not in managed[2]
    assert len(entries) == len(q.cases("PRIVATE_MARKER")) + 1
    specs = q.concurrent_specs("native", 6, tools=True, managed_inspection=True)
    assert len(specs) == 6
    assert any("managed_inspection" in spec[0] for spec in specs)
    assert any("read_only_probe" in spec[0] for spec in specs)
    assert any("workspace_write" in spec[0] for spec in specs)
