"""Agentic authenticated tool-result recovery is independent of SSE transport."""
import asyncio
import copy
from dataclasses import replace
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import types
import uuid

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(monkeypatch, tmp_path, reasoning_level="agentic", profile="balanced"):
    monkeypatch.setenv("JACK_REASONING_LEVEL", reasoning_level)
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", profile)
    monkeypatch.setenv("JACK_BACKEND_MODEL", "test-model")
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    monkeypatch.setenv("JACK_AGENTIC_FORENSIC_DB", str(tmp_path / (uuid.uuid4().hex + ".sqlite")))
    name = "jack_recovery_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


async def install_pending(k, call_id, *, created_at=None, durable=False):
    history = [{"role": "user", "content": "Read the clock source."}]
    k._agentic_begin_turn(history, fresh=True)
    k._agentic_turn_status(history, "awaiting_tool")
    state = k.PendingToolResume(
        resume_id="resume-" + call_id,
        stage_key="extended_initial",
        history=copy.deepcopy(history),
        secondary_system="",
        usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        tools=None,
        tool_choice="auto",
        expected_tool_call_ids=(call_id,),
        created_at=time.time() if created_at is None else created_at,
    )
    state.history.append({"role": "assistant", "tool_calls": [{
        "id": call_id, "type": "function", "function": {
            "name": "read", "arguments": '{"path":"clock.py"}'},
    }], "_jack_internal_tool_exchange": True})
    async with k.KERNEL._pending_tool_resume_lock:
        k.KERNEL._pending_authority.register(state, durable=durable)
        k.KERNEL._pending_tool_resumes[call_id] = state
    return state


@pytest.mark.parametrize("disconnect", ["cancel", "transport_error"])
def test_interrupted_accepted_tool_evidence_is_retryable_and_immutable(
    monkeypatch, tmp_path, disconnect
):
    async def run():
        k = load(monkeypatch, tmp_path)
        call_id = "tool-proof-" + disconnect
        state = await install_pending(k, call_id)
        messages = [
            {"role": "user", "content": "Read the clock source."},
            {"role": "tool", "tool_call_id": call_id, "content": "actual observed source"},
        ]
        # A matching call ID does not authorize attaching results to a
        # different explicitly replayed task, even before first acceptance.
        other_task = [{**messages[0], "content": "A different task."}, messages[1]]
        with pytest.raises(k.TaskContinuationUnavailable):
            await k.KERNEL._consume_pending_tool_resume(other_task)
        assert state.accepted_tool_results is None and not state.in_flight
        original = await k.KERNEL._consume_pending_tool_resume(messages)
        assert original is not None and state.in_flight
        assert len(state.accepted_tool_results) == 1
        assert state.accepted_tool_results[0]["content"] == "actual observed source"
        # A real resumed Stage 1 updates the same host-owned turn.
        k._agentic_begin_turn(state.history, fresh=False)
        scope = {
            "stage1_frozen": False, "bridge_messages": [], "pending_state": state
        }
        token = k._AGENTIC_DELAY_R2_SCOPE.set(scope)
        await k.KERNEL._agentic_phase3g_close_scope(token)
        assert k.KERNEL._pending_tool_resumes[call_id] is state
        assert not state.in_flight
        assert k._agentic_forensic_turn(state.history).status == "awaiting_tool"
        if disconnect == "transport_error":
            # The public SSE wrapper must not convert a retryable transport
            # failure into a terminal forensic failure.
            k._agentic_mark_stage1_failure("SyntheticTransportError")
            assert k._agentic_forensic_turn(state.history).status == "awaiting_tool"

        tampered = copy.deepcopy(messages)
        tampered[-1]["content"] = "substituted output"
        with pytest.raises(k.HTTPException, match="differ from authenticated"):
            await k.KERNEL._consume_pending_tool_resume(tampered)
        assert state.in_flight is False

        unknown = copy.deepcopy(messages)
        unknown[-1]["tool_call_id"] = "not-a-real-checkpoint"
        assert await k.KERNEL._consume_pending_tool_resume(unknown) is None
        assert state.in_flight is False

        with pytest.raises(k.TaskContinuationUnavailable):
            await k.KERNEL._consume_pending_tool_resume(other_task)
        assert state.in_flight is False
        # Result-only native continuation remains valid. The original user
        # artifact and immutable evidence come from the sealed checkpoint.
        second = await k.KERNEL._consume_pending_tool_resume(messages[1:])
        assert second is not None and second[0] is state
        assert second[1][0]["content"] == "actual observed source"
        assert state.in_flight is True
        with pytest.raises(k.HTTPException, match="already being resumed"):
            await k.KERNEL._consume_pending_tool_resume(messages)
        await k.KERNEL._retire_pending_tool_resume(state)
        assert call_id not in k.KERNEL._pending_tool_resumes
    asyncio.run(run())


def test_busy_withheld_tool_fragments_emit_heartbeat(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path)
        monkeypatch.setenv("JACK_LOOP_DETECTOR", "0")

        class Backend:
            async def chat_stream(self, **kwargs):
                for segment in ('{"command":"', 'hello', '"}'):
                    yield {
                        "choices": [{"index": 0, "delta": {
                            "tool_calls": [{"index": 0, "id": "call-1", "type": "function",
                                            "function": {"name": "bash", "arguments": segment}}]
                        }, "finish_reason": None}],
                        "usage": {},
                    }
                yield {
                    "choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls"}],
                    "usage": {},
                }

        real_time = time.time
        ticks = iter([0.0, 3.2, 6.4, 9.6, 12.8, 16.0, 19.2, 22.4, 25.6])
        clock = types.SimpleNamespace(time=real_time, monotonic=lambda: next(ticks))
        monkeypatch.setattr(k, "time", clock)
        kernel = k.JackQwenKernel(Backend(), k.CFG)
        packets = []
        stream = kernel._run_stage_streamed(
            [{"role": "user", "content": "Use tool"}], "",
            "extended_initial", {}, tools=None, append=False,
        )
        try:
            async for packet in stream:
                packets.append(packet)
                # Stop before tool-call completion: no executable bytes should
                # have been released while the arguments were still incomplete.
                if packet.get("kind") == "keepalive" and packet.get("event", "").endswith(".busy"):
                    break
        finally:
            await stream.aclose()
        assert any(p.get("kind") == "keepalive" and p.get("event", "").endswith(".busy")
                   for p in packets), packets
        assert all(p.get("kind") != "tool_calls" for p in packets)
    asyncio.run(run())


def test_real_stream_disconnect_retries_same_tool_result_without_reexecuting_tool(
    monkeypatch, tmp_path
):
    async def run():
        k = load(monkeypatch, tmp_path)
        call_id = "streamed-tool-accepted"
        state = await install_pending(k, call_id)
        messages = [
            {"role": "user", "content": "Read the clock source."},
            {"role": "tool", "tool_call_id": call_id, "content": "verified file contents"},
        ]
        started = asyncio.Event()

        class Backend:
            def __init__(self):
                self.calls = 0
                self.closed = 0

            async def chat_stream(self, **kwargs):
                self.calls += 1
                number = self.calls
                try:
                    if number == 1:
                        started.set()
                        yield {"choices": [{"index": 0, "delta": {
                            "reasoning_content": "Resumed model is working."
                        }, "finish_reason": None}], "usage": {}}
                        await asyncio.sleep(3600)
                    else:
                        text = "Frozen useful answer" if number == 2 else "Consequential memory"
                        yield {"choices": [{"index": 0, "delta": {
                            "content": text
                        }, "finish_reason": "stop"}], "usage": {}}
                        yield {"choices": [{"index": 0, "delta": {},
                                           "finish_reason": "STOP"}], "usage": {}}
                finally:
                    self.closed += 1

        backend = Backend()
        k.KERNEL.backend = backend
        body = {"messages": messages, "stream": True}
        stream = k.KERNEL.stream(body)
        try:
            # Consume through the first real generated token, then detach
            # the Pi transport while LM Studio's work is unfinished.
            frames = []
            while not started.is_set():
                frames.append(await asyncio.wait_for(anext(stream), timeout=3))
            assert backend.calls == 1
        finally:
            await stream.aclose()
        assert backend.closed == 1
        assert call_id in k.KERNEL._pending_tool_resumes
        assert state.in_flight is False
        assert state.accepted_tool_results[0]["content"] == "verified file contents"
        assert k._agentic_forensic_turn(state.history).status == "awaiting_tool"

        # Identical Pi history reenters the same checkpoint. The agent must
        # not re-execute its completed tool or restart at a fresh user turn.
        frames = [frame async for frame in k.KERNEL.stream(body)]
        rendered = b"".join(frames).decode("utf-8")
        assert backend.calls == 3  # interrupted R1, resumed R1, single Balanced R2
        assert "Frozen useful answer" in rendered
        assert call_id not in k.KERNEL._pending_tool_resumes
        assert state.accepted_tool_results[0]["content"] == "verified file contents"

        for boundary in ("disconnect", "conflicting_terminal"):
            # A backend body failure after answer text is not a client detach.
            # Preserve useful partial cognition as incomplete, without rerunning
            # the tool, generating memory, or claiming a successful terminal.
            failed_id = "streamed-tool-partial-" + boundary
            failed_state = await install_pending(k, failed_id)
            failed_messages = [
                {"role": "user", "content": "Read the clock source."},
                {"role": "tool", "tool_call_id": failed_id, "content": "accepted second source"},
            ]

            class PartialBackend:
                def __init__(self):
                    self.calls = 0

                async def chat_stream(self, **kwargs):
                    self.calls += 1
                    yield {"choices": [{"index": 0, "delta": {
                        "content": "Useful partial conclusion."
                    }, "finish_reason": None}], "usage": {}}
                    if boundary == "disconnect":
                        raise k.BackendStreamInterrupted("Backend stream disconnected before terminal finish.")
                    # Even a later clean stop cannot override an incompatible
                    # earlier terminal. Accept the usage-only trailer normally.
                    for reason in ("content_filter", "stop"):
                        yield {"choices": [{"index": 0, "delta": {},
                                           "finish_reason": reason}], "usage": {}}
                    yield {"choices": [], "usage": {
                        "prompt_tokens": 3, "completion_tokens": 4, "total_tokens": 7}}

            partial_backend = PartialBackend()
            k.KERNEL.backend = partial_backend
            partial_frames = [frame async for frame in k.KERNEL.stream(
                {"messages": failed_messages, "stream": True})]
            events = [json.loads(frame.decode("utf-8").removeprefix("data: ").strip())
                      for frame in partial_frames
                      if frame.startswith(b"data: ") and frame.strip() != b"data: [DONE]"]
            choices = [choice for event in events for choice in event.get("choices", [])]
            assert partial_backend.calls == 1
            assert any(choice.get("finish_reason") == "operational_incomplete" for choice in choices)
            assert not any(choice.get("finish_reason") == "stop" for choice in choices)
            assert not any(choice.get("delta", {}).get("tool_calls") for choice in choices)
            if boundary == "conflicting_terminal":
                assert any(event.get("usage", {}).get("total_tokens") == 7 for event in events)
            answer = "".join(choice.get("delta", {}).get("content", "") or "" for choice in choices)
            assert answer.count("Useful partial conclusion.") == 1
            assert failed_id not in k.KERNEL._pending_tool_resumes
            assert failed_state.accepted_tool_results[0]["content"] == "accepted second source"
    asyncio.run(run())


@pytest.mark.parametrize("retry_streaming", [True, False])
def test_stage2_disconnect_reuses_frozen_stage1_without_regeneration(monkeypatch, tmp_path, retry_streaming):
    async def run():
        k = load(monkeypatch, tmp_path)
        call_id = "stage2-tool-result"
        state = await install_pending(k, call_id)
        messages = [
            {"role": "user", "content": "Read the clock source."},
            {"role": "tool", "tool_call_id": call_id, "content": "actual checked source"},
        ]

        class Backend:
            def __init__(self):
                self.calls = 0
                self.closed = 0

            async def chat_stream(self, **kwargs):
                self.calls += 1
                n = self.calls
                if n == 3:
                    assert k._DYNAMIC_REASONING_TURN.get() is state.retrospective_budget
                    assert state.retrospective_budget.accounting.started
                    assert not state.retrospective_budget.accounting.total_known
                try:
                    if n == 1:
                        yield {"choices": [{"index": 0, "delta": {"content": "EXACT A1"},
                                            "finish_reason": "stop"}],
                               "usage": {"prompt_tokens": 7, "completion_tokens": 3, "total_tokens": 10}}
                    elif n == 2:
                        yield {"choices": [{"index": 0, "delta": {
                            "content": "partial, uncommitted memory"
                        }, "finish_reason": None}], "usage": {}}
                        await asyncio.sleep(3600)
                    else:
                        yield {"choices": [{"index": 0, "delta": {
                            "content": "completed, useful working memory"
                        }, "finish_reason": "stop"}], "usage": {}}
                finally:
                    self.closed += 1

        backend = Backend()

        async def retry_chat(**kwargs):
            backend.calls += 1
            assert kwargs["profile"].name == "Agentic native pass 2"
            assert k._DYNAMIC_REASONING_TURN.get() is state.retrospective_budget
            assert state.retrospective_budget.accounting.started
            assert not state.retrospective_budget.accounting.total_known
            return {"choices": [{"message": {"content": "completed, useful working memory"},
                                 "finish_reason": "stop"}], "usage": {}}

        backend.chat = retry_chat
        k.KERNEL.backend = backend
        body = {"messages": messages, "stream": True}
        stream = k.KERNEL.stream(body)
        try:
            while True:
                chunk = await asyncio.wait_for(anext(stream), timeout=3)
                if b"partial, uncommitted memory" in chunk:
                    break
        finally:
            await stream.aclose()

        assert backend.calls == 2
        assert backend.closed == 2
        assert state.frozen_stage1_answer == "EXACT A1"
        assert state.frozen_stage1_history is not None
        assert state.frozen_stage1_usage == {"prompt_tokens": 7, "completion_tokens": 3, "total_tokens": 10}
        ledger = state.retrospective_budget
        assert ledger is not None and ledger is not state.generation_budget
        assert call_id in k.KERNEL._pending_tool_resumes
        assert not state.in_flight
        assert k._agentic_forensic_turn(state.frozen_stage1_history).status == "stage2_active"

        if retry_streaming:
            chunks = [c async for c in k.KERNEL.stream(body)]
            wire = b"".join(chunks).decode("utf-8")
        else:
            result = await k.KERNEL.run(dict(body, stream=False))
            wire = result.content
        assert backend.calls == 3, "Stage 1 must never be regenerated after A1 freezes"
        assert state.retrospective_budget is ledger
        assert "EXACT A1" in wire
        assert "completed, useful working memory" in wire
        assert call_id not in k.KERNEL._pending_tool_resumes
    asyncio.run(run())


def test_real_resume_working_history_and_recovery_settlement(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path)
        call_id = "sealed-recovery"
        pending = await install_pending(k, call_id)
        messages = [
            {"role": "user", "content": "Read the clock source."},
            {"role": "tool", "tool_call_id": call_id, "content": "authenticated outcome"},
        ]
        original_history = copy.deepcopy(pending.history)
        state, matched = await k.KERNEL._consume_pending_tool_resume(messages)
        working = k.KERNEL._pending_tool_resume_history(state, matched)
        tracker = k._TOOL_RECOVERY_STATE.get()
        tracker.fail("edit", "rejected attempt", policy_denial=True, policy_key="same")
        working[0]["content"] = "working projection only"
        assert pending.history == original_history
        k.KERNEL._pending_authority.verify(pending)
        await k.KERNEL._rearm_pending_tool_resume(pending)
        assert not pending.in_flight
        assert pending.tool_recovery.consecutive_policy_denials == 1
        k.KERNEL._pending_authority.verify(pending)
        state, matched = await k.KERNEL._consume_pending_tool_resume(messages)
        working = k.KERNEL._pending_tool_resume_history(state, matched)
        assert working[0]["content"] == original_history[0]["content"]
        assert k._TOOL_RECOVERY_STATE.get().consecutive_policy_denials == 1
        await k.KERNEL._retire_pending_tool_resume(pending)
    asyncio.run(run())


def test_executor_admission_hard_interrupt_prevents_late_resume(monkeypatch, tmp_path):
    async def run():
        import json
        import jack_path_policy as path_policy

        k = load(monkeypatch, tmp_path)
        k._RUNTIME_PATH_POLICY = path_policy.build_runtime_path_policy(
            runtime_id=k.RUNTIME_ID, lane_id=k.LANE_ID,
            raw_json=json.dumps({"version": 1, "workspace_root": r"D:\Projects",
                                 "never_paths": [r"D:\Sensitive"]}),
            host_environment={"SystemRoot": r"C:\Windows", "WINDIR": r"C:\Windows",
                              "SystemDrive": "C:", "USERPROFILE": r"C:\Users\Operator"},
        )
        call_id = "hard-interrupt-admission"
        other_id = "independent-admission"
        state = await install_pending(k, call_id)
        other = await install_pending(k, other_id)
        payload = {
            "protocol_version": 1, "runtime_id": k.RUNTIME_ID, "lane_id": k.LANE_ID,
            "tool_call_id": call_id, "tool_name": "read", "arguments": {"path": "clock.py"},
            "executor_cwd": r"D:\Sensitive", "executor_platform": "win32",
        }
        # A substituted proposal must not invalidate the legitimate transaction.
        with pytest.raises(k.HTTPException) as wrong:
            await k.KERNEL._phase4_pending_tool_call_snapshot(
                call_id, admission_payload={**payload, "arguments": {"path": "other.py"}})
        assert wrong.value.status_code == 409
        assert (await k.KERNEL._phase4_pending_tool_call_snapshot(call_id))["id"] == call_id
        decision = await k.KERNEL._phase4_pending_tool_call_snapshot(
            call_id, admission_payload=payload)
        assert decision["outcome"] == "HARD_INTERRUPT"
        with pytest.raises(k.HTTPException) as rejected:
            await k.KERNEL._phase4_pending_tool_call_snapshot(call_id, admission_payload=payload)
        assert rejected.value.status_code == 409
        with pytest.raises(k.HTTPException) as delayed:
            await k.KERNEL._consume_pending_tool_resume([
                {"role": "tool", "tool_call_id": call_id, "content": "late result"}
            ])
        assert delayed.value.status_code == 409
        assert state.accepted_tool_results is None
        # Terminal containment is transaction-local, not global.
        assert (await k.KERNEL._phase4_pending_tool_call_snapshot(other_id))["id"] == other_id
        assert k.KERNEL._pending_tool_resumes[other_id] is other
        await k.KERNEL._retire_pending_tool_resume(state)
        await k.KERNEL._retire_pending_tool_resume(other)
    asyncio.run(run())


@pytest.mark.parametrize("initial_name,retry_name", [(None, "read"), ("read", None)])
def test_omni_authenticated_retry_accepts_only_redundant_tool_name(
        monkeypatch, tmp_path, initial_name, retry_name):
    async def run():
        k = load(monkeypatch, tmp_path)
        state = await install_pending(k, "omni-retry")
        result = {"role": "tool", "tool_call_id": "omni-retry",
                  "content": "actual observed source"}
        initial = [state.history[0], {**result, **({"name": initial_name} if initial_name else {})}]
        await k.KERNEL._consume_pending_tool_resume(initial)
        sealed = copy.deepcopy(state.accepted_tool_results)
        await k.KERNEL._rearm_pending_tool_resume(state)
        retry = [state.history[0], {**result, **({"name": retry_name} if retry_name else {})}]
        for changed in ({"name": "write"}, {"content": "different evidence"},
                        {"is_error": True}):
            with pytest.raises(k.HTTPException, match="differ from authenticated"):
                await k.KERNEL._consume_pending_tool_resume(
                    [retry[0], {**retry[1], **changed}])
            assert state.accepted_tool_results == sealed and not state.in_flight
        resumed = await k.KERNEL._consume_pending_tool_resume(retry)
        assert resumed[0] is state
        assert state.accepted_tool_results == sealed
        assert resumed[1][0].get("name") == initial_name
        await k.KERNEL._retire_pending_tool_resume(state)
    asyncio.run(run())


def test_omni_idle_discovery_expires_only_stale_unowned_checkpoints(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path)
        backend = k.KERNEL.backend
        backend._resolved_model = "old-model"
        backend._model_metadata_checked = True
        refreshed = []

        async def refresh():
            refreshed.append(True)
            backend._resolved_model = "new-model"
            return "new-model"

        monkeypatch.setattr(backend, "refresh_loaded_model", refresh)
        from cryptography.fernet import Fernet
        authority = k.KERNEL._pending_authority
        authority._durable = k.DurablePendingStore(
            tmp_path / "expired.sqlite3", Fernet.generate_key().decode("ascii"),
            b"expiry-owner", lambda _: True)
        stale = await install_pending(k, "expired", created_at=time.time() - 7 * 60 * 60)
        durable = await install_pending(k, "expired-durable",
                                        created_at=time.time() - 7 * 60 * 60, durable=True)
        live = await install_pending(k, "live")
        mark = authority._durable.mark
        attempts = []
        def unavailable(resume, status):
            attempts.append((resume, status))
            raise k.DynamicAuthorityUnavailable("simulated storage failure")
        monkeypatch.setattr(authority._durable, "mark", unavailable)
        k.KERNEL._model_discovery_active = 1
        try:
            assert await k.KERNEL._resolve_discovery_model(backend) == "old-model"
            assert k.KERNEL._pending_tool_resumes["expired"] is stale
            assert not refreshed
        finally:
            k.KERNEL._model_discovery_active = 0
        assert await k.KERNEL._resolve_discovery_model(backend) == "new-model"
        assert "expired" not in k.KERNEL._pending_tool_resumes
        assert k.KERNEL._pending_tool_resumes["live"] is live
        assert refreshed == [True]
        assert "expired-durable" not in k.KERNEL._pending_tool_resumes
        assert attempts == [(durable.resume_id, "retired")]
        # No durable cleanup failure can revive a stale call or block
        # discovery for another task. The backoff prevents a write per request.
        with pytest.raises(k.TaskContinuationUnavailable) as exc:
            await k.KERNEL._consume_pending_tool_resume([
                {"role": "tool", "tool_call_id": "expired-durable", "content": "late result"}])
        assert exc.value.reason == "expired_tool"
        with pytest.raises(k.HTTPException) as exc:
            await k.KERNEL._phase4_pending_tool_call_snapshot("expired-durable")
        assert exc.value.status_code == 409
        assert await k.KERNEL._resolve_discovery_model(backend) == "new-model"
        assert attempts == [(durable.resume_id, "retired")]
        assert k.KERNEL._pending_tool_resumes["live"] is live
        monkeypatch.setattr(authority._durable, "mark", mark)
        authority._expiry_retry_after = 0
        await k.KERNEL._resolve_discovery_model(backend)
        assert id(durable) not in authority._entries
        assert "expired-durable" not in k.KERNEL._pending_tool_resumes
        await k.KERNEL._retire_pending_tool_resume(live)
        await backend.close()
    asyncio.run(run())


@pytest.mark.parametrize("configured", [False, True])
def test_omni_generic_idle_discovery_preserves_selection_and_reacts_to_removal(
        monkeypatch, tmp_path, configured):
    async def check():
        k = load(monkeypatch, tmp_path)
        backend = k.KERNEL.backend
        backend.cfg = replace(backend.cfg, backend_profile="custom")
        backend._configured_model = "old-model" if configured else None
        backend._resolved_model = None
        backend._model_metadata_checked = False
        catalog = [{"id": "old-model", "context_length": 8192}]
        requests = []

        async def get(url, **kwargs):
            requests.append(url)
            return k.httpx.Response(200, json={"data": catalog},
                                    request=k.httpx.Request("GET", url))

        monkeypatch.setattr(backend._client, "get", get)
        assert await backend.resolve_model() == "old-model"
        catalog[:] = [{"id": "new-model", "context_length": 16384},
                      {"id": "old-model", "context_length": 8192}]
        assert await k.KERNEL._resolve_discovery_model(backend) == "old-model"
        catalog[:] = [{"id": "new-model", "context_length": 16384}]
        count = len(requests)
        k.KERNEL._model_discovery_active = 1
        try:
            assert await k.KERNEL._resolve_discovery_model(backend) == "old-model"
            assert len(requests) == count
        finally:
            k.KERNEL._model_discovery_active = 0
        pending = await install_pending(k, "generic-pinned")
        if configured:
            with pytest.raises(k.HTTPException) as exc:
                await k.KERNEL._resolve_discovery_model(backend)
            assert exc.value.status_code == 409
            assert backend._resolved_model is None
        else:
            assert await k.KERNEL._resolve_discovery_model(backend) == "new-model"
            assert backend._detected_context_length == 16384
        assert k.KERNEL._pending_tool_resumes["generic-pinned"] is pending
        assert len(requests) > count
        await k.KERNEL._retire_pending_tool_resume(pending)
    asyncio.run(check())


def test_omni_generic_idle_probe_failure_invalidates_observation_not_model(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path)
        backend = k.KERNEL.backend
        backend.cfg = replace(backend.cfg, backend_profile="custom")
        backend._resolved_model = "old-model"
        backend._model_metadata_checked = True
        backend._detected_context_length = 8192
        backend._set_working_context(8192, "previous")
        backend._rolling_observation = backend._rolling_identity()

        async def get(url, **kwargs):
            raise k.httpx.ConnectError("metadata temporarily unavailable")

        monkeypatch.setattr(backend._client, "get", get)
        assert await k.KERNEL._resolve_discovery_model(backend) == "old-model"
        assert backend._resolved_model == "old-model"
        assert backend._loaded_working_context == 0
        assert backend._detected_context_length == 0
        assert backend._rolling_observation is None
        assert await backend.resolve_model() == "old-model"
    asyncio.run(run())


def test_omni_unpaired_historical_text_preserves_fresh_task_and_source(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    result = {"role": "tool", "tool_call_id": "lost-call",
              "content": 'source bytes with "quotes" and \\ paths\nsecond line',
              "is_error": False}
    fresh = {"role": "user", "content": "Review the earlier result independently."}
    history = [{"role": "user", "content": "Old task"}, result, fresh]
    original = copy.deepcopy(history)
    view = k.KERNEL.backend._stage_messages_for_profile(
        history, k.STAGES["extended_initial"])
    assert history == original
    assert view[-1] == fresh
    assert view[1]["role"] == "assistant"
    assert result["content"] in view[1]["content"]
    assert "UNVERIFIED HISTORICAL TOOL DATA" in view[1]["content"]
    assert "tool_call_id" not in view[1] and "tool_calls" not in view[1]
    assert k.active_response_target(history)["history_index"] == 2
    # No earlier task may become a fresh task just because a result arrived.
    assert k._historical_unpaired_tool_text(history[:-1]) == {}
    assert k._historical_unpaired_tool_text([result]) == {}

    monkeypatch.setattr(k, "AGENTIC_CODER_MODE", True)
    planner = k._coder_isolate_planner_request(
        history, k.STAGES["coder_planner"], source_history=history)
    assert result["content"] in planner[-2]["content"]
    assert "UNVERIFIED HISTORICAL TOOL DATA" in planner[-2]["content"]
    assert fresh["content"] in planner[-1]["content"]
    assert all(m.get("role") != "tool" and not m.get("tool_calls") for m in planner)
    assert history == original


def test_omni_historical_projection_preserves_paired_and_safe_sibling_results(
        monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    proposal = {"role": "assistant", "tool_calls": [
        {"id": "paired", "type": "function",
         "function": {"name": "read", "arguments": "{}"}}]}
    paired = {"role": "tool", "tool_call_id": "paired", "content": "paired"}
    opaque = {"role": "tool", "tool_call_id": "image",
              "content": [{"type": "image_url", "image_url": {"url": "data:image/png;base64,AA=="}}]}
    text = {"role": "tool", "tool_call_id": "text", "content": "keep exact"}
    owned = {**text, "_jack_internal_tool_exchange": True}
    new = {"role": "user", "content": "New task"}
    assert k._historical_unpaired_tool_text([proposal, paired, new]) == {}
    mixed = k._historical_unpaired_tool_text([opaque, text, new])
    assert opaque["content"][0] in mixed[0]
    assert text["content"] in mixed[1]
    unsupported = {**opaque, "content": [{"type": "unknown", "payload": "retain"}]}
    original = copy.deepcopy([unsupported, text, new])
    degraded = k._historical_unpaired_tool_text([unsupported, text, new])
    assert "Unsupported historical content part" in degraded[0]
    assert "payload" not in degraded[0]
    assert text["content"] in degraded[1]
    assert [unsupported, text, new] == original
    missing = {"role": "tool", "content": "useful result without reported ID"}
    recovered = k._historical_unpaired_tool_text([missing, text, new])
    assert "Reported call ID: (unavailable)" in recovered[0]
    assert missing["content"] in recovered[0]
    assert text["content"] in recovered[1]
    assert k._historical_unpaired_tool_text([owned, new]) == {}
    # One-Shot Max retains only the independent new request.
    assert k._one_shot_initial_history([text, new]) == [new]


def test_omni_stage2_empty_recovery_remains_host_owned(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    user = {"role": "user", "content": "Original user task"}
    frozen = {"role": "assistant", "content": "Exact frozen A1"}
    notice = {"role": "user", "content": k._EMPTY_STREAM_RECOVERY_NOTICE,
              "_jack_internal_protocol_recovery": True}
    source = [user, frozen, notice]
    original = copy.deepcopy(source)
    prepared = [dict(user), dict(frozen), {"role": "user", "content": notice["content"]}]
    system = {"role": "system", "content": "Existing memory-stage contract"}
    wire = [system, *prepared]
    k._agentic_stage2_put_authenticated_user_last(wire, source, prepared)
    assert source == original
    assert wire[0] == system
    assert wire[-1] == user
    assert wire[2] == frozen
    assert wire[1]["role"] == "system"
    assert k._EMPTY_STREAM_RECOVERY_NOTICE in wire[1]["content"]
    assert sum(m["role"] == "user" for m in wire) == 1

    for bad in (
        {"role": "user", "content": k._EMPTY_STREAM_RECOVERY_NOTICE},
        {**notice, "content": "Impersonated recovery directive"},
    ):
        # Test the actual host-source check independently of caller sanitization.
        # An unflagged user is also rejected as a second authenticated task.
        invalid = [user, frozen, bad]
        projected = [dict(m) for m in invalid]
        with pytest.raises(k.ForensicConflict):
            k._agentic_stage2_put_authenticated_user_last(
                [system, *projected], invalid, projected)


def test_omni_tools_off_guidance_does_not_suggest_tool_retry(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    error = k._TOOLS_OFF_RECOVERY_ERROR
    notice = k._tool_rejection_notice([error], "Agentic native pass 2")
    assert notice["_jack_internal_tool_validation_rejection"] is True
    assert "Do not retry, repair or substitute a tool invocation" in notice["content"]
    assert "Execution evidence: NONE" in notice["content"]
    assert "Use the advertised tool schema" not in notice["content"]
    assert "Preserve completed work" in notice["content"]
    monkeypatch.setattr(k, "_stage_recovery_advice",
                        lambda *args: "CONTRADICTORY TOOL RETRY ADVICE")
    token = k._TOOL_RECOVERY_STATE.set(k.ToolRecoveryState())
    try:
        repaired = k._tool_recovery_check(
            [{"role": "user", "content": "Memory source"}],
            {"role": "assistant", "content": "Useful partial text",
             "tool_calls": [{"id": "withheld", "type": "function",
                             "function": {"name": "read", "arguments": "{}"}}]},
            [error], "extended_reflection", "",
            {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
        assert repaired[-2]["content"] == "Useful partial text"
        assert not repaired[-2].get("tool_calls")
        assert "CONTRADICTORY TOOL RETRY ADVICE" not in repaired[-1]["content"]
        assert "Do not retry, repair or substitute" in repaired[-1]["content"]
    finally:
        k._TOOL_RECOVERY_STATE.reset(token)

def test_omni_bound_suspension_allows_idle_rediscovery_and_retains_exact_result(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path)
        kernel = k.KERNEL
        backend = kernel.backend
        backend.cfg = replace(backend.cfg, backend_profile="custom")
        backend._configured_model = None
        backend._resolved_model = None
        backend._model_metadata_checked = False
        catalog = [{"id": "original-model", "context_length": 8192}]
        probes = []

        async def get(url, **kwargs):
            probes.append(url)
            return k.httpx.Response(200, json={"data": catalog},
                                    request=k.httpx.Request("GET", url))

        monkeypatch.setattr(backend._client, "get", get)
        assert await backend.resolve_model() == "original-model"
        history = [{"role": "user", "content": "Read the clock source."}]
        k._agentic_begin_turn(history, fresh=True)
        call = {"id": "bound-model-read", "type": "function",
                "function": {"name": "read", "arguments": '{"path":"clock.py"}'}}
        result = await kernel._register_stage_tool_resume(
            stage_key="extended_initial", history=history, secondary_system="",
            usage={"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5},
            tools=None, tool_choice="auto", data={"choices": [{"finish_reason": "tool_calls",
                "message": {"role": "assistant", "content": "", "tool_calls": [call]}}]})
        assert result.tool_calls == [call]
        state = kernel._pending_tool_resumes[call["id"]]
        assert state.backend_binding[:3] == (
            backend.cfg.backend_base_url.rstrip("/"), "custom", "original-model")
        original_history = copy.deepcopy(state.history)
        original_binding = state.backend_binding
        ledger = state.generation_budget
        messages = [history[0], {"role": "tool", "tool_call_id": call["id"],
                                  "content": "exact observed clock source"}]
        # Accept the first evidence and simulate a retryable transport failure.
        assert (await kernel._consume_pending_tool_resume(messages))[0] is state
        await kernel._rearm_pending_tool_resume(state)
        accepted = copy.deepcopy(state.accepted_tool_results)
        catalog[:] = [{"id": "replacement-model", "context_length": 16384}]
        before = len(probes)
        kernel._model_discovery_active = 1
        try:
            assert await kernel._resolve_discovery_model(backend) == "original-model"
            assert len(probes) == before
        finally:
            kernel._model_discovery_active = 0
        # A new idle admission no longer waits for the old checkpoint to expire.
        async with kernel._request_resume_scope():
            assert await backend.resolve_model() == "replacement-model"
            resumed, matched = await kernel._consume_pending_tool_resume(messages)
            assert resumed is state and matched == list(accepted)
            assert state.in_flight
        assert state.history == original_history
        assert state.accepted_tool_results == accepted
        assert state.generation_budget is ledger and not state.in_flight
        assert kernel._pending_tool_resumes[call["id"]] is state
        # Falsifying the original producer's provenance is still forbidden;
        # its corruption cannot prevent discovery for an unrelated task.
        state.backend_binding = (*original_binding[:2], "replacement-model", *original_binding[3:])
        with pytest.raises(k.DynamicAuthorityUnavailable):
            kernel._pending_authority.verify(state)
        catalog[:] = [{"id": "third-model", "context_length": 8192}]
        assert await kernel._resolve_discovery_model(backend) == "third-model"
        assert kernel._pending_tool_resumes[call["id"]] is state
        with pytest.raises(k.HTTPException) as rejected:
            await kernel._consume_pending_tool_resume(messages)
        assert rejected.value.status_code == 503
        await kernel._retire_pending_tool_resume(state)
        await backend.close()

    asyncio.run(run())


def test_omni_checkpoint_accepts_evidence_across_receivers_without_replay_or_budget_renewal(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path)
        kernel = k.KERNEL
        backend = kernel.backend
        backend._resolved_model = "original-model"
        backend._model_metadata_checked = True
        backend._set_working_context(8192, "measured-original")
        history = [{"role": "user", "content": "Inspect clock.py"}]
        k._agentic_begin_turn(history, fresh=True)
        call = {"id": "restore-read", "type": "function",
                "function": {"name": "read", "arguments": '{"path":"clock.py"}'}}
        await kernel._register_stage_tool_resume(
            stage_key="extended_initial", history=history, secondary_system="",
            usage={"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5},
            tools=None, tool_choice="auto", data={"choices": [{"finish_reason": "tool_calls",
                "message": {"role": "assistant", "content": "", "tool_calls": [call]}}]})
        state = kernel._pending_tool_resumes[call["id"]]
        ledger = state.generation_budget
        messages = [history[0], {"role": "tool", "tool_call_id": call["id"], "content": "observed bytes"}]
        # First evidence can be accepted even when no receiving model exists.
        backend._resolved_model = None
        backend._set_working_context(0, "")
        assert (await kernel._consume_pending_tool_resume(messages))[0] is state
        await kernel._rearm_pending_tool_resume(state)
        evidence = copy.deepcopy(state.accepted_tool_results)
        producer = state.backend_binding
        for model, context, signature in [
            ("replacement-model", 8192, "measured-original"),
            ("smaller-model", 4096, "changed-window"),
            ("conventional-model", 0, ""),
        ]:
            backend._resolved_model = model
            backend._set_working_context(context, signature)
            resumed, matched = await kernel._consume_pending_tool_resume(messages)
            assert resumed is state and matched == list(evidence)
            assert state.backend_binding == producer
            assert state.generation_budget is ledger
            await kernel._rearm_pending_tool_resume(state)
            assert state.accepted_tool_results == evidence
            assert not state.in_flight
        with pytest.raises(k.HTTPException, match="differ from authenticated"):
            await kernel._consume_pending_tool_resume([messages[0], {**messages[1], "content": "substituted"}])
        resumed, matched = await kernel._consume_pending_tool_resume(messages)
        assert resumed is state
        assert state.generation_budget is ledger
        assert state.usage == {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5}
        assert matched == list(evidence)
        working = kernel._pending_tool_resume_history(resumed, matched)
        observed = next(item for item in working
                        if item.get("tool_call_id") == call["id"])
        assert observed == matched[0]
        assert k._recovery_tool_effect(call, historical=True) == "READ"
        assert matched == list(evidence)
        assert state.accepted_tool_results == evidence
        await kernel._retire_pending_tool_resume(state)
        await backend.close()
    asyncio.run(run())

@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("vision", [True, False])
@pytest.mark.parametrize("structured_proposal", [False, True])
def test_omni_mixed_incomplete_history_projects_data_not_execution(
        monkeypatch, tmp_path, streamed, vision, structured_proposal):
    k = load(monkeypatch, tmp_path)
    backend = k.KERNEL.backend
    backend._supports_vision = vision
    proposal = {"role": "assistant", "content": "Earlier proposed inspection",
        "tool_calls": [
            {"id": "seen", "type": "function", "function": {"name": "read", "arguments": "{}"}},
            {"id": "missing", "type": "function", "function": {"name": "read", "arguments": "{}"}},
        ]}
    image = {"type": "image_url", "image_url": {"url": "data:image/png;base64,AA=="}}
    proposal_image = {"type": "image_url", "image_url": {"url": "data:image/png;base64,AQ=="}}
    if structured_proposal:
        proposal["content"] = [
            {"type": "text", "text": "Earlier proposed inspection"},
            {"type": "unknown", "payload": "opaque-proposal-not-model-data"},
            proposal_image,
            {"type": "text", "text": "Safe proposal sibling"},
        ]
    returned = {"role": "tool", "tool_call_id": "seen", "content": [
        {"type": "text", "text": "Observed image description"}, image]}
    extra = {"role": "tool", "tool_call_id": "extra", "content": [
        {"type": "text", "text": "Earlier independent evidence"},
        {"type": "unknown", "payload": "opaque-payload-not-model-data"},
        {"type": "text", "text": "Additional safe observation"}],
             "is_error": True}
    fresh = {"role": "user", "content": "Review the earlier observations independently."}
    history = [{"role": "user", "content": "Old task"}, proposal, returned, extra, fresh]
    original = copy.deepcopy(history)
    payload, _ = backend._build_stage_request(
        model="test-model", messages=history, secondary_system="",
        profile=k.STAGES["extended_initial"], tools=None, tool_choice="none", streamed=streamed)
    wire = payload["messages"]
    assert wire[-1] == fresh
    assert all(m.get("role") != "tool" and not m.get("tool_calls") for m in wire)
    assert all(not any(key.startswith("_jack_") for key in m) for m in wire)
    text = str(wire)
    for marker in ("Earlier proposed inspection", "Observed image description",
                   "Earlier independent evidence", "UNVERIFIED HISTORICAL TOOL DATA"):
        assert marker in text
    assert "Caller-reported outcome (not independently verified): FAILED" in text
    assert "Caller-reported outcome (not independently verified): UNKNOWN" in text
    assert "Additional safe observation" in text
    assert "Unsupported historical content part" in text
    assert "opaque-payload-not-model-data" not in text
    if structured_proposal:
        assert "Safe proposal sibling" in text
        assert "opaque-proposal-not-model-data" not in text
        assert "END UNVERIFIED PROPOSAL" in text
        assert (proposal_image["image_url"]["url"] in text) is vision
    if vision:
        assert any(isinstance(m.get("content"), list) and image in m["content"]
                   and m["role"] == "user" for m in wire)
    else:
        assert "Image content is unavailable" in text
        assert image["image_url"]["url"] not in text
    assert history == original
    assert k.active_response_target(history)["history_index"] == 4
    assert k._historical_unpaired_tool_text(history[:-1]) == {}

    # Architect uses the same caller-only historical data, before the actual
    # task. No historical proposal can appear as its own executable tool call.
    monkeypatch.setattr(k, "AGENTIC_CODER_MODE", True)
    planned, _ = backend._build_stage_request(
        model="test-model", messages=history, secondary_system="",
        profile=k.STAGES["coder_planner"], tools=None, tool_choice="none", streamed=streamed)
    pw = planned["messages"]
    assert fresh["content"] in pw[-1]["content"]
    assert "Earlier independent evidence" in str(pw)
    assert all(m.get("role") != "tool" and not m.get("tool_calls") for m in pw)
    assert (image["image_url"]["url"] in str(pw)) is vision
    if structured_proposal:
        assert "Safe proposal sibling" in str(pw)
        assert "opaque-proposal-not-model-data" not in str(pw)
        assert (proposal_image["image_url"]["url"] in str(pw)) is vision
    assert history == original


def test_omni_historical_missing_duplicate_and_complete_batches(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    call = {"id": "old", "type": "function", "function": {"name": "read", "arguments": "{}"}}
    proposal = {"role": "assistant", "content": "", "tool_calls": [call]}
    result = {"role": "tool", "tool_call_id": "old", "content": "exact historical observation"}
    fresh = {"role": "user", "content": "Independent task"}
    assert k._historical_unpaired_tool_text([proposal, result, fresh]) == {}
    assert set(k._historical_unpaired_tool_text([proposal, fresh])) == {0}
    assert set(k._historical_unpaired_tool_text([proposal, result, result, fresh])) == {0, 1, 2}
    assert k._historical_unpaired_tool_text([
        {**proposal, "_jack_internal_tool_exchange": True}, fresh]) == {}
    assert k._historical_unpaired_tool_text([
        fresh, proposal, result, result]) == {}


@pytest.mark.parametrize("reasoning_level", ["agentic", "off"])
@pytest.mark.parametrize("streamed", [False, True])
def test_omni_responses_unlinked_frontier_requires_new_user(
        monkeypatch, tmp_path, reasoning_level, streamed):
    from jack_responses_compat import _chat_body

    async def run():
        k = load(monkeypatch, tmp_path, reasoning_level)
        backend = k.KERNEL.backend
        backend._supports_vision = True
        image = {"type": "input_image", "image_url": "data:image/png;base64,AA=="}
        body = {"input": [
            {"type": "message", "role": "user", "content": "Original task"},
            {"type": "function_call_output", "id": "item-not-call", "is_error": True,
             "output": [{"type": "input_text", "text": "Retained observation"}, image]},
        ], "stream": streamed}
        original = copy.deepcopy(body)
        chat, _ = _chat_body(body)
        assert chat["messages"][-1]["role"] == "tool"
        assert "tool_call_id" not in chat["messages"][-1]
        def unexpected(*args, **kwargs):
            pytest.fail("Unbound result must not reach a cognitive dispatch")
        monkeypatch.setattr(backend, "chat", unexpected)
        monkeypatch.setattr(backend, "chat_stream", unexpected)
        with pytest.raises(k.TaskContinuationUnavailable) as exc:
            if streamed:
                async for _ in k.KERNEL.stream(chat):
                    pass
            else:
                await k.KERNEL.run(chat)
        assert exc.value.reason == "unbound_tool"
        assert body == original
        assert k.KERNEL._pending_tool_resumes == {}

        fresh = {"role": "user", "content": "Review the prior observation independently"}
        body["input"].append({"type": "message", **fresh})
        chat, _ = _chat_body(body)
        history = chat["messages"]
        before = copy.deepcopy(history)
        profile = k.STAGES["extended_initial" if reasoning_level == "agentic" else "thesis"]
        payload, _ = backend._build_stage_request(
            model="test-model", messages=history, secondary_system="", profile=profile,
            tools=None, tool_choice="none", streamed=streamed)
        wire = payload["messages"]
        assert wire[-1] == fresh
        assert all(m.get("role") != "tool" and not m.get("tool_calls") for m in wire)
        assert "Reported call ID: (unavailable)" in str(wire)
        assert "Caller-reported outcome (not independently verified): FAILED" in str(wire)
        assert "Retained observation" in str(wire)
        assert any(m.get("role") == "user" and isinstance(m.get("content"), list)
                   and {"type": "image_url", "image_url": {"url": image["image_url"]}} in m["content"]
                   for m in wire)
        assert history == before
        await backend.close()
    asyncio.run(run())


@pytest.mark.parametrize("streamed", [False, True])
def test_omni_accepts_tool_only_evidence_before_receiver_discovery(
        monkeypatch, tmp_path, streamed):
    async def run():
        k = load(monkeypatch, tmp_path)
        kernel = k.KERNEL
        backend = kernel.backend
        backend._resolved_model = "previous-model"
        state = await install_pending(k, "completed-during-receiver-change")
        messages = [{"role": "tool", "tool_call_id": state.expected_tool_call_ids[0],
                     "content": "completed inspection"}]
        observed = []

        async def refresh():
            # Simulate loss of the receiver during discovery. Authority must
            # already own the result, and the scope must rearm on cancellation.
            assert state.in_flight
            assert state.accepted_tool_results[0]["content"] == "completed inspection"
            observed.append(True)
            raise asyncio.CancelledError()

        monkeypatch.setattr(backend, "refresh_loaded_model", refresh)
        monkeypatch.setattr(backend, "refresh_dynamic_reasoning", refresh)
        with pytest.raises(asyncio.CancelledError):
            if streamed:
                async for _ in kernel.stream({"messages": messages, "stream": True}):
                    pass
            else:
                await kernel.run({"messages": messages})
        assert observed == [True]
        assert not state.in_flight
        assert state.accepted_tool_results[0]["content"] == "completed inspection"
        assert kernel._model_discovery_active == 0
        assert kernel._pending_tool_resumes[state.expected_tool_call_ids[0]] is state
        # A missing call ID cannot trigger another discovery or generation.
        with pytest.raises(k.TaskContinuationUnavailable):
            if streamed:
                async for _ in kernel.stream({"messages": [{"role": "tool",
                        "content": "unbound evidence"}], "stream": True}):
                    pass
            else:
                await kernel.run({"messages": [{"role": "tool",
                                 "content": "unbound evidence"}]})
        assert observed == [True]
        assert kernel._model_discovery_active == 0
        await backend.close()

    asyncio.run(run())


def test_omni_durable_clean_suspension_recovery(monkeypatch, tmp_path):
    from cryptography.fernet import Fernet

    async def run():
        k = load(monkeypatch, tmp_path)
        kernel = k.KERNEL
        key = Fernet.generate_key().decode("ascii")
        path = tmp_path / "pending.sqlite3"
        scope = b"stable-owner-contract"
        kernel._pending_authority._durable = k.DurablePendingStore(path, key, scope, lambda _: True)
        history = [{"role": "user", "content": "Read the clock source."}]
        turn = k._agentic_begin_turn(history, fresh=True)
        call = {"id": "durable-read", "type": "function",
                "function": {"name": "read", "arguments": '{"path":"clock.py"}'}}
        await kernel._register_stage_tool_resume(
            stage_key="extended_initial", history=history, secondary_system="",
            usage={"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5},
            tools=None, tool_choice="auto", data={"choices": [{"finish_reason": "tool_calls",
                "message": {"role": "assistant", "content": "", "tool_calls": [call]}}]})
        old = kernel._pending_tool_resumes[call["id"]]
        replacement = k.JackQwenKernel(kernel.backend, k.CFG)
        replacement._pending_authority._durable = k.DurablePendingStore(path, key, scope, lambda _: True)
        k._AGENTIC_TURN_LIFECYCLES.clear()
        k._AGENTIC_FORENSIC_JOURNAL = None
        messages = [{"role": "user", "content": "Read the clock source."},
                    {"role": "assistant", "content": "", "tool_calls": [call]},
                    {"role": "tool", "tool_call_id": call["id"], "content": "exact returned source"}]
        with pytest.raises(k.TaskContinuationUnavailable):
            await replacement._consume_pending_tool_resume(
                [{**messages[0], "content": "Different user task"}, *messages[1:]])
        state, matched = await replacement._consume_pending_tool_resume(messages)
        assert state is not old and state.restored_after_restart
        assert state.history == old.history and state.usage == old.usage
        assert state.backend_binding == old.backend_binding
        assert matched[0]["content"] == "exact returned source"
        assert k._agentic_forensic_turn(state.history).turn_id == turn
        assert state.generation_budget.accounting.completion == 0
        third = k.JackQwenKernel(kernel.backend, k.CFG)
        third._pending_authority._durable = k.DurablePendingStore(path, key, scope, lambda _: True)
        # The accepted evidence is durable before cognition begins. A new
        # boot can take ownership without accepting altered tool results.
        k._AGENTIC_TURN_LIFECYCLES.clear()
        with pytest.raises(k.HTTPException):
            await third._consume_pending_tool_resume(
                [*messages[:-1], {**messages[-1], "content": "altered result"}])
        resumed, evidence = await third._consume_pending_tool_resume(messages)
        assert resumed.accepted_tool_results == state.accepted_tool_results
        assert evidence == matched
        assert resumed.generation_budget.accounting.completion == 0
        # Old boot is fenced before receiving cognition, even if still alive.
        with pytest.raises(k.DynamicAuthorityUnavailable):
            replacement._pending_authority.start_inference(state)
        await third._rearm_pending_tool_resume(resumed)
        # Exercise the shared admission boundary used by both public APIs.
        # No metadata discovery or backend inference is needed in this test.
        third.backend._resolved_model = None
        async with third._request_resume_scope(messages) as admitted:
            assert admitted[2][0] is resumed
            fourth = k.JackQwenKernel(kernel.backend, k.CFG)
            fourth._pending_authority._durable = k.DurablePendingStore(path, key, scope, lambda _: True)
            with pytest.raises(k.TaskContinuationUnavailable):
                await fourth._consume_pending_tool_resume(messages)
            assert b"Read the clock source." not in path.read_bytes()
            await replacement._retire_pending_tool_resume(state)
            # Stale cleanup cannot erase the current boot's record.
            third._pending_authority.start_inference(resumed)
            # Simulate a settled, independently metered attempt. The next
            # boot must retain these exact counters and nominal limits.
            meter = resumed.generation_budget
            meter.stage_key = "extended_initial"
            meter.thinking = True
            meter.context = 100
            meter.model = "qualified-model"
            meter.reasoning_limit = 99
            meter.output_limit = 110
            meter.logical_limit = 200
            meter._policy_resolved = True
            meter._extended_controls_prepared = True
            meter._identity = k.QualificationIdentity(
                "endpoint", "transport", "build", "runtime", "qualified-model",
                "template", "configuration", 100)
            meter.accounting.begin()
            meter.accounting.reconcile({"completion_tokens": 7,
                "completion_tokens_details": {"reasoning_tokens": 3}})
        k._AGENTIC_TURN_LIFECYCLES.clear()
        fourth_state, fourth_evidence = await fourth._consume_pending_tool_resume(messages)
        assert fourth_evidence == matched
        restored_meter = fourth_state.generation_budget
        assert restored_meter.accounting.completion == 7
        assert restored_meter.accounting.reasoning == 3
        assert restored_meter.remaining_reasoning() == 96
        assert restored_meter.remaining_output() == 106
        assert restored_meter._controls is None
        assert restored_meter.requires_preserved_controls()
        with pytest.raises(k.DynamicAuthorityUnavailable):
            third._pending_authority.start_inference(resumed)
        fourth._pending_authority.start_inference(fourth_state)
        fourth._pending_authority.note_dispatch(fourth_state, conventional=False)
        # A subsequent unreported attempt cannot reopen restart authority.
        restored_meter.accounting.begin()
        await fourth._rearm_pending_tool_resume(fourth_state)
        fifth = k.JackQwenKernel(kernel.backend, k.CFG)
        fifth._pending_authority._durable = k.DurablePendingStore(path, key, scope, lambda _: True)
        # These simulated boots share one Python module. Keep the live fourth
        # boot's process-local lifecycle separate from the fifth's restore probe.
        fourth_lifecycles = dict(k._AGENTIC_TURN_LIFECYCLES)
        k._AGENTIC_TURN_LIFECYCLES.clear()
        try:
            with pytest.raises(k.TaskContinuationUnavailable):
                await fifth._consume_pending_tool_resume(messages)
        finally:
            k._AGENTIC_TURN_LIFECYCLES.clear()
            k._AGENTIC_TURN_LIFECYCLES.update(fourth_lifecycles)
        # A dead bounded owner cannot reopen generation, but its accepted
        # work is recoverable independently, without changing the record.
        from jack_phase10_dynamic_authority import os as store_os
        owner_pid = store_os.getpid()
        fifth._pending_authority._durable._owner_dead = lambda pid: pid == owner_pid
        before = path.read_bytes()
        with monkeypatch.context() as probe:
            probe.setattr(store_os, "getpid", lambda: owner_pid + 1)
            with pytest.raises(k.TaskContinuationUnavailable):
                await fifth._consume_pending_tool_resume(messages)
            with pytest.raises(k.TaskContinuationUnavailable):
                await fifth._recover_interrupted_task_evidence(
                    [{**messages[0], "content": "Different task"}, messages[1]])
            with pytest.raises(k.TaskContinuationUnavailable):
                await fifth._recover_interrupted_task_evidence(messages)
            recovered_work = await fifth._recover_interrupted_task_evidence(messages[:-1])
            assert recovered_work["generation_authority"] is False
            assert recovered_work["interrupted_consumption_known"] is False
            assert recovered_work["evidence"] == [{
                "kind": "accepted_result", "tool_call_id": call["id"],
                "content": "exact returned source", "reported_outcome": k.TOOL_UNKNOWN}]
            assert "history" not in recovered_work and "secondary_system" not in recovered_work
            assert not fifth._pending_tool_resumes
            with pytest.raises(k.TaskContinuationUnavailable):
                await fifth._consume_pending_tool_resume(messages)
        assert path.read_bytes() == before
        # A live exact-result retry can publish a successor. Verify the
        # durable predecessor is retired before normal in-memory cleanup.
        async with fourth._request_resume_scope(messages) as admitted:
            assert admitted[2][0] is fourth_state
            successor_history = fourth._pending_tool_resume_history(
                fourth_state, admitted[2][1])
            successor_call = {**call, "id": "durable-successor"}
            await fourth._register_stage_tool_resume(
                stage_key="extended_initial", history=successor_history,
                secondary_system="", usage=dict(fourth_state.usage),
                tools=None, tool_choice="auto", data={"choices": [{
                    "finish_reason": "tool_calls", "message": {"role": "assistant",
                    "content": "", "tool_calls": [successor_call]}}]})
            observer = k.DurablePendingStore(path, key, scope, lambda _: True)
            with pytest.raises(k.DynamicAuthorityUnavailable):
                observer.load((call["id"],))
            material = observer.load((successor_call["id"],))
            assert material["history"][-2]["content"] == "exact returned source"
            assert material["calls"][successor_call["id"]] == successor_call
            await fourth._retire_pending_tool_resume(fourth_state)
            # Recover by the last frontier the caller actually received, not
            # the successor whose delivery is ambiguous. No executable call
            # or full prior reasoning transcript is projected.
            retained = await fifth._recover_interrupted_task_evidence(messages[:-1])
            assert retained["disposition"] == "retired_successor_published"
            assert retained["generation_authority"] is False
            assert retained["successor_delivery"] == retained["successor_execution"] == "unknown"
            assert retained["evidence_scope"] == "accepted_predecessor_batch"
            assert retained["evidence"] == recovered_work["evidence"]
            assert successor_call["id"] not in json.dumps(retained)
            with pytest.raises(k.TaskContinuationUnavailable):
                await fifth._consume_pending_tool_resume(messages)
        # A conventional attempt is interrupted after dispatch. A different
        # boot ID alone is insufficient to recover a claimed frontier.
        next_messages = [*messages, {"role": "assistant", "content": "",
            "tool_calls": [successor_call]}, {"role": "tool",
            "tool_call_id": successor_call["id"], "content": "new exact evidence"}]
        accepted, _ = await fourth._consume_pending_tool_resume(next_messages)
        fourth._pending_authority.start_inference(accepted)
        fourth._pending_authority.note_dispatch(accepted, conventional=True)
        dead = k.JackQwenKernel(kernel.backend, k.CFG)
        dead._pending_authority._durable = k.DurablePendingStore(
            path, key, scope, lambda _: True, owner_dead=lambda _: False)
        from jack_phase10_dynamic_authority import os as store_os
        live_pid = store_os.getpid()
        with monkeypatch.context() as probe:
            probe.setattr(store_os, "getpid", lambda: live_pid + 1)
            with pytest.raises(k.TaskContinuationUnavailable):
                await dead._consume_pending_tool_resume(next_messages)
            dead._pending_authority._durable._owner_dead = lambda pid: pid == live_pid
            k._AGENTIC_TURN_LIFECYCLES.clear()
            recovered, evidence = await dead._consume_pending_tool_resume(next_messages)
        assert recovered.interrupted_inference and recovered.restored_after_restart
        assert recovered.history == accepted.history
        assert evidence[0]["content"] == "new exact evidence"
        assert not recovered.generation_budget.accounting.total_known
        assert not recovered.generation_budget.accounting.reasoning_known
        assert recovered.generation_budget._policy_resolved
        assert recovered.generation_budget.context is None
        with pytest.raises(k.DynamicAuthorityUnavailable):
            fourth._pending_authority.start_inference(accepted)
        # An accepted pre-dispatch record also has useful evidence when its
        # owner is demonstrably absent. Observation must not claim that record.
        observer = k.JackQwenKernel(kernel.backend, k.CFG)
        observer._pending_authority._durable = k.DurablePendingStore(
            path, key, scope, lambda _: True, owner_dead=lambda _: False)
        before = path.read_bytes()
        with pytest.raises(k.TaskContinuationUnavailable):
            await observer._recover_interrupted_task_evidence(next_messages[:-1])
        with monkeypatch.context() as probe:
            probe.setattr(store_os, "getpid", lambda: live_pid + 2)
            observer._pending_authority._durable._owner_dead = lambda pid: pid == live_pid + 1
            accepted_work = await observer._recover_interrupted_task_evidence(next_messages[:-1])
        assert accepted_work["generation_authority"] is False
        assert accepted_work["evidence"][-1]["content"] == "new exact evidence"
        assert path.read_bytes() == before
        # A private successor stays process-local. Its publication must
        # retire the prior executable record, preserving the independently
        # screened accepted batch even if normal cleanup follows.
        from jack_phase10_dynamic_authority import _material
        store = dead._pending_authority._durable
        dead._pending_authority.start_inference(recovered)
        private_call = {**call, "id": "private-successor"}
        private_state = copy.copy(recovered)
        private_state.resume_id = "private-successor-resume"
        private_state.history = [*recovered.history, {
            "role": "assistant", "tool_calls": [private_call],
            "content": "private successor content"}]
        private_state.expected_tool_call_ids = (private_call["id"],)
        private_state.in_flight = False
        private_state.accepted_tool_results = None
        private_state.accepted_executor_context = None
        store._permits = lambda value: "private successor content" not in json.dumps(value)
        target = k.active_response_target(recovered.history)
        assert store.publish(_material(private_state, dead._pending_authority._context_type),
                             predecessor=recovered.resume_id,
                             predecessor_target_index=int(target["history_index"])) is False
        assert store.load((private_call["id"],)) is None
        with pytest.raises(k.DynamicAuthorityUnavailable):
            store.load((successor_call["id"],))
        await dead._retire_pending_tool_resume(recovered)
        retained_private = await observer._recover_interrupted_task_evidence(next_messages[:-1])
        assert retained_private["generation_authority"] is False
        assert retained_private["evidence"][-1]["content"] == "new exact evidence"
        assert private_call["id"] not in json.dumps(retained_private)
        assert "private successor content" not in json.dumps(retained_private)
        await third._retire_pending_tool_resume(resumed)
        await kernel.backend.close()

    asyncio.run(run())

def test_flash_frozen_resume_commits_without_another_inference(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path, profile="flash")
        from cryptography.fernet import Fernet
        key = Fernet.generate_key().decode("ascii")
        path = tmp_path / "flash-pending.sqlite3"
        scope = b"flash-owner"
        kernel = k.KERNEL
        kernel._pending_authority._durable = k.DurablePendingStore(path, key, scope, lambda _: True)
        history = [{"role": "user", "content": "Read the clock source."}]
        k._agentic_begin_turn(history, fresh=True)
        call = {"id": "flash-frozen-retry", "type": "function",
                "function": {"name": "read", "arguments": '{"path":"clock.py"}'}}
        await kernel._register_stage_tool_resume(
            stage_key="extended_initial", history=history, secondary_system="",
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            tools=None, tool_choice="auto", data={"choices": [{"finish_reason": "tool_calls",
                "message": {"role": "assistant", "content": "", "tool_calls": [call]}}]})
        state = kernel._pending_tool_resumes[call["id"]]
        messages = [
            {"role": "user", "content": "Read the clock source."},
            {"role": "assistant", "content": "", "tool_calls": [call]},
            {"role": "tool", "tool_call_id": "flash-frozen-retry", "content": "verified file contents"},
        ]

        class Backend:
            calls = 0

            async def chat_stream(self, **kwargs):
                self.calls += 1
                assert self.calls == 1, "Frozen Flash must not dispatch another model call"
                yield {"choices": [{"index": 0, "delta": {"content": "Exact Flash answer"},
                                    "finish_reason": "stop"}],
                       "usage": {"prompt_tokens": 7, "completion_tokens": 3, "total_tokens": 10}}

        backend = Backend()
        k.KERNEL.backend = backend
        journal = k._agentic_forensic_journal()
        original_event = journal._event
        publication_checked = []

        def check_publication(db, turn_id, attempt, status, fingerprint=None):
            if status == "stage1_frozen":
                # Inspect the real encrypted store before the journal's
                # transaction commits. A crash here must preserve A1, not
                # grant executable retrospective authority.
                receiver = k.JackQwenKernel(backend, k.CFG)
                receiver._pending_authority._durable = k.DurablePendingStore(
                    path, key, scope, lambda _: True)
                material = receiver._pending_authority._durable.load([call["id"]])
                assert material["frozen_stage1_answer"] == "Exact Flash answer"
                assert material["frozen_stage1_history"][-1]["content"] == "Exact Flash answer"
                assert journal.get(turn_id)["status"] != "stage1_frozen"
                with pytest.raises(k.TaskContinuationUnavailable):
                    receiver._restore_durable_tool_resume(messages, [call["id"]])
                publication_checked.append(True)
            return original_event(db, turn_id, attempt, status, fingerprint)

        monkeypatch.setattr(journal, "_event", check_publication)
        body = {"messages": messages, "stream": True}
        stream = k.KERNEL.stream(body)
        try:
            while True:
                chunk = await asyncio.wait_for(anext(stream), timeout=3)
                if b"END STAGE 1" in chunk:
                    break
        finally:
            await stream.aclose()
        assert publication_checked == [True]
        assert state.frozen_stage1_answer == "Exact Flash answer"
        assert not state.in_flight
        replacement = k.JackQwenKernel(backend, k.CFG)
        replacement._pending_authority._durable = k.DurablePendingStore(path, key, scope, lambda _: True)
        k._AGENTIC_TURN_LIFECYCLES.clear()
        k._AGENTIC_FORENSIC_JOURNAL = None
        monkeypatch.setattr(k, "KERNEL", replacement)
        frames = [frame async for frame in replacement.stream(body)]
        assert b"Exact Flash answer" in b"".join(frames)
        assert backend.calls == 1
        assert state.retrospective_budget is None
        assert "flash-frozen-retry" not in replacement._pending_tool_resumes
        assert b"Exact Flash answer" not in path.read_bytes()
        with pytest.raises(k.TaskContinuationUnavailable):
            await replacement._consume_pending_tool_resume(messages)
        # The successful host commit retires execution before sending the
        # wire answer. A lost response acknowledgement must not erase A1.
        evidence = await replacement._recover_interrupted_task_evidence(messages[:-1])
        assert evidence["status"] == "evidence_only"
        assert evidence["recovery_mode"] == "authenticated_interrupted_task"
        assert evidence["disposition"] == "retired_frozen_answer"
        assert evidence["generation_authority"] is False
        assert evidence["frozen_answer"] == "Exact Flash answer"
        assert evidence["evidence"][-1]["content"] == "verified file contents"
        with pytest.raises(k.TaskContinuationUnavailable):
            await replacement._recover_interrupted_task_evidence(
                [{**messages[0], "content": "Different task"}, messages[1]])
        assert backend.calls == 1
        assert "flash-frozen-retry" not in replacement._pending_tool_resumes

        # Failure after the encrypted A1 write, but before the journal
        # commits, is not a retryable unfinished Stage-1 inference.
        history2 = [{"role": "user", "content": "Inspect another clock."}]
        k._agentic_begin_turn(history2, fresh=True)
        call2 = {**call, "id": "flash-journal-interruption"}
        await replacement._register_stage_tool_resume(
            stage_key="extended_initial", history=history2, secondary_system="",
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            tools=None, tool_choice="auto", data={"choices": [{"finish_reason": "tool_calls",
                "message": {"role": "assistant", "content": "", "tool_calls": [call2]}}]})
        messages2 = [
            {"role": "user", "content": "Inspect another clock."},
            {"role": "assistant", "content": "", "tool_calls": [call2]},
            {"role": "tool", "tool_call_id": call2["id"], "content": "second verified source"},
        ]
        import sqlite3
        journal2 = k._agentic_forensic_journal()
        original_event2 = journal2._event

        def fail_frozen_publication(db, turn_id, attempt, status, fingerprint=None):
            if status == "stage1_frozen":
                raise sqlite3.OperationalError("simulated journal publication failure")
            return original_event2(db, turn_id, attempt, status, fingerprint)

        monkeypatch.setattr(journal2, "_event", fail_frozen_publication)
        backend2 = Backend()
        replacement.backend = backend2
        with pytest.raises(sqlite3.OperationalError, match="simulated journal publication failure"):
            async for _ in replacement.stream({"messages": messages2, "stream": True}):
                pass
        assert backend2.calls == 1
        assert call2["id"] not in replacement._pending_tool_resumes
        evidence2 = await replacement._recover_interrupted_task_evidence(messages2[:-1])
        assert evidence2["generation_authority"] is False
        assert evidence2["frozen_answer"] == "Exact Flash answer"
        assert evidence2["evidence"][-1]["content"] == "second verified source"
        assert "committed_response" not in evidence2
        with pytest.raises(k.TaskContinuationUnavailable):
            await replacement._consume_pending_tool_resume(messages2)

        # A disconnect after a successful publication but before optional
        # archive/response delivery finishes must not erase sealed A1 just
        # because a second, non-authoritative journal read is unavailable.
        monkeypatch.setattr(journal2, "_event", original_event2)
        history3 = [{"role": "user", "content": "Inspect a third clock."}]
        k._agentic_begin_turn(history3, fresh=True)
        call3 = {**call, "id": "flash-postcommit-interruption"}
        await replacement._register_stage_tool_resume(
            stage_key="extended_initial", history=history3, secondary_system="",
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            tools=None, tool_choice="auto", data={"choices": [{"finish_reason": "tool_calls",
                "message": {"role": "assistant", "content": "", "tool_calls": [call3]}}]})
        messages3 = [
            {"role": "user", "content": "Inspect a third clock."},
            {"role": "assistant", "content": "", "tool_calls": [call3]},
            {"role": "tool", "tool_call_id": call3["id"], "content": "third verified source"},
        ]
        original_get = journal2.get

        def unavailable_get(*args, **kwargs):
            raise sqlite3.OperationalError("simulated journal read outage")

        async def interrupted_archive(*args, **kwargs):
            monkeypatch.setattr(journal2, "get", unavailable_get)
            raise asyncio.CancelledError()

        monkeypatch.setattr(k, "_archive_agentic_stage1_forensic_async", interrupted_archive)
        backend3 = Backend()
        replacement.backend = backend3
        try:
            with pytest.raises(asyncio.CancelledError):
                async for _ in replacement.stream({"messages": messages3, "stream": True}):
                    pass
        finally:
            monkeypatch.setattr(journal2, "get", original_get)
        assert backend3.calls == 1
        assert call3["id"] not in replacement._pending_tool_resumes
        evidence3 = await replacement._recover_interrupted_task_evidence(messages3[:-1])
        assert evidence3["generation_authority"] is False
        assert evidence3["frozen_answer"] == "Exact Flash answer"
        assert evidence3["evidence"][-1]["content"] == "third verified source"
        assert evidence3["committed_response"].startswith("Exact Flash answer")
        assert evidence3["client_delivery"] == "unknown"
        with pytest.raises(k.TaskContinuationUnavailable):
            await replacement._consume_pending_tool_resume(messages3)
    asyncio.run(run())



@pytest.mark.parametrize("profile", ["balanced", "flash"])
def test_k8_committed_unique_result_uses_existing_encrypted_recovery(monkeypatch, tmp_path, profile):
    async def run():
        from cryptography.fernet import Fernet
        from jack_tool_history_retirement import uses_durable
        monkeypatch.setenv("JACK_API_KEY", "test-k8-authenticated-caller")
        k = load(monkeypatch, tmp_path, profile=profile)
        kernel = k.KERNEL
        monkeypatch.setattr(k, "_recovery_tool_effect", lambda *a, **kw: "READ")
        key = Fernet.generate_key().decode("ascii")
        path = tmp_path / "k8-pending.sqlite3"
        kernel._pending_authority._durable = k.DurablePendingStore(
            path, key, b"k8-owner", lambda _: True)
        # A unique external observation still requires exact recoverability.
        # Ordinary completed local reads now have a separate M/E policy.
        user = {"role": "user", "content": "Inspect the external source snapshot."}
        history = [dict(user)]
        turn = k._agentic_begin_turn(history, fresh=True)
        call = {"id": "k8-unique-result", "type": "function",
                "function": {"name": "web_fetch", "arguments": '{"url":"https://example.invalid/snapshot"}'}}
        proposal = {"role": "assistant", "content": "", "tool_calls": [call]}
        await kernel._register_stage_tool_resume(
            stage_key="extended_initial", history=history, secondary_system="",
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            tools=None, tool_choice="auto",
            data={"choices": [{"finish_reason": "tool_calls", "message": proposal}]})
        payload = "unique source detail 32984\n" * 500
        messages = [user, proposal, {"role": "tool", "tool_call_id": call["id"],
                                     "content": payload, "tool_outcome": "SUCCESS"}]

        class Backend:
            calls = 0
            async def chat_stream(self, **kwargs):
                self.calls += 1
                content = ("The external source has been inspected." if self.calls == 1
                           else "The external observation was inspected and its useful findings established.")
                assert self.calls <= (1 if profile == "flash" else 2)
                yield {"choices": [{"index": 0, "delta": {"content": content},
                                    "finish_reason": "stop"}],
                       "usage": {"prompt_tokens": 7, "completion_tokens": 3, "total_tokens": 10}}

        backend = Backend()
        kernel.backend = backend
        frames = [chunk async for chunk in kernel.stream({"messages": messages, "stream": True})]
        import json
        visible = "".join(
            str(choice.get("delta", {}).get("content") or "")
            for frame in frames for line in frame.decode("utf-8").splitlines()
            if line.startswith("data: ") and line[6:] != "[DONE]"
            for choice in json.loads(line[6:]).get("choices", []))
        record = k._agentic_forensic_journal().get(turn)
        assert record["status"] == "complete"
        assert backend.calls == (1 if profile == "flash" else 2)
        assert payload not in visible
        assert uses_durable(record.get("retirement_manifest")) == (profile != "flash")
        incoming = messages + [{"role": "assistant", "content": visible},
                               {"role": "user", "content": "What did we find?"}]
        unqualified = k.compact_incoming_history(incoming)
        assert any(m.get("role") == "tool" and m.get("content") == payload for m in unqualified)
        compact = k.compact_incoming_history(incoming, allow_off_context=True)
        assert any(m.get("role") == "tool" and m.get("content") == payload
                   for m in compact) == (profile == "flash")
        evidence = await kernel._recover_interrupted_task_evidence(messages[:2])
        assert evidence["generation_authority"] is False
        assert evidence["evidence"][-1]["content"] == payload
        assert payload.encode() not in path.read_bytes()
        with pytest.raises(k.TaskContinuationUnavailable):
            await kernel._recover_interrupted_task_evidence(
                [{**user, "content": "Different task"}, proposal])
        # Missing recovery authority must fall back to the complete caller replay.
        kernel._pending_authority._durable = None
        fallback = k.compact_incoming_history(incoming, allow_off_context=True)
        assert any(m.get("role") == "tool" and m.get("content") == payload for m in fallback)
        assert backend.calls == (1 if profile == "flash" else 2)

    asyncio.run(run())
