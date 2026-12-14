"""Kernel-level loop retry, fresh-turn ownership, and cancellation regressions."""
from __future__ import annotations

import asyncio
from dataclasses import replace
import importlib.util
import os
from pathlib import Path
import sys
import uuid

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(monkeypatch, tmp_path, *, mode="off", enabled=True, repetitions=16):
    monkeypatch.setenv("JACK_REASONING_LEVEL", mode)
    monkeypatch.setenv("JACK_LOOP_DETECTOR", "1" if enabled else "0")
    monkeypatch.setenv("JACK_LOOP_REPETITIONS", str(repetitions))
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_BACKEND_MODEL", "test-model")
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    monkeypatch.setenv("JACK_AGENTIC_FORENSIC_DB", str(tmp_path / ("forensic-" + uuid.uuid4().hex + ".sqlite3")))
    name = "jack_loop_integration_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def repeated_reasoning(repetitions=16):
    cycle = [f"unique_word_{i}" for i in range(128)]
    return " ".join(cycle * repetitions) + " "


class FakeBackend:
    def __init__(self, payloads):
        self.payloads = list(payloads)
        self.calls = 0
        self.closed = 0

    async def chat_stream(self, **kwargs):
        call = self.calls
        self.calls += 1
        item = self.payloads[call]
        try:
            yield {
                "choices": [{"index": 0, "delta": {"reasoning_content": item},
                             "finish_reason": None}],
                "usage": {},
            }
            yield {
                "choices": [{"index": 0, "delta": {"content": "completed"},
                             "finish_reason": "stop"}],
                "usage": {},
            }
        finally:
            self.closed += 1

    async def chat(self, **kwargs):
        raise AssertionError("nonstream fallback must not run")


def run_stage(k, kernel, name="thesis", history=None):
    async def go():
        return [
            packet async for packet in kernel._run_stage_streamed(
                history if history is not None else [{"role": "user", "content": "Do it"}],
                "", name, {}, append=False,
            )
        ]
    return asyncio.run(go())


def test_first_loop_retries_once_then_completes(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    backend = FakeBackend([repeated_reasoning(), "new healthy reasoning"])
    kernel = k.JackQwenKernel(backend, k.CFG)
    packets = run_stage(k, kernel)
    assert backend.calls == 2
    assert backend.closed == 2
    assert "retrying once" in " ".join(p.get("text", "") for p in packets)
    assert packets[-1]["kind"] == "result"
    assert packets[-1]["data"]["choices"][0]["message"]["content"] == "completed"


def test_second_loop_is_terminal_and_closes_backend(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    backend = FakeBackend([repeated_reasoning(), repeated_reasoning()])
    kernel = k.JackQwenKernel(backend, k.CFG)
    with pytest.raises(k.RepeatedLoopInterrupt):
        run_stage(k, kernel)
    assert backend.calls == 2
    assert backend.closed == 2


def test_disabled_loop_detector_does_not_trigger(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, enabled=False)
    backend = FakeBackend([repeated_reasoning()])
    kernel = k.JackQwenKernel(backend, k.CFG)
    packets = run_stage(k, kernel)
    assert backend.calls == 1
    assert packets[-1]["kind"] == "result"


def test_fresh_user_turn_ignores_old_tool_result(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, mode="Local Agentic (Preserve Thinking)")
    async def go():
        kernel = k.KERNEL
        state = k.PendingToolResume(
            resume_id="aborted-session", stage_key="extended_initial",
            history=[{"role": "user", "content": "original work"}],
            secondary_system="", usage={}, tools=None, tool_choice=None,
            expected_tool_call_ids=("old-tool-123",), created_at=__import__("time").time(),
        )
        state.history.append({"role": "assistant", "content": "", "tool_calls": [
            {"id": "old-tool-123", "type": "function", "function": {
                "name": "bash", "arguments": '{"command":"ls"}'}}
        ]})
        kernel._pending_authority.register(state)
        kernel._pending_tool_resumes["old-tool-123"] = state
        incoming = [
            {"role": "user", "content": "original work"},
            {"role": "assistant", "content": "", "tool_calls": []},
            {"role": "tool", "tool_call_id": "old-tool-123", "content": "done"},
            {"role": "user", "content": "new real user request"},
        ]
        assert await kernel._consume_pending_tool_resume(incoming) is None
        assert state.in_flight is False
    asyncio.run(go())


def test_cancelled_resumed_checkpoint_is_retired(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, mode="Local Agentic (Preserve Thinking)")
    async def go():
        kernel = k.KERNEL
        state = k.PendingToolResume(
            resume_id="interrupted", stage_key="extended_initial",
            history=[{"role": "user", "content": "ongoing"}],
            secondary_system="", usage={}, tools=None, tool_choice=None,
            expected_tool_call_ids=("tool-interrupted",), created_at=0.0,
        )
        state.history.append({"role": "assistant", "content": "", "tool_calls": [
            {"id": "tool-interrupted", "type": "function", "function": {
                "name": "bash", "arguments": '{"command":"ls"}'}}
        ]})
        kernel._pending_authority.register(state)
        kernel._pending_tool_resumes["tool-interrupted"] = state
        kernel._pending_authority.transition(state, in_flight=True)
        scope = {"stage1_frozen": False, "bridge_messages": [], "pending_state": state}
        token = k._AGENTIC_DELAY_R2_SCOPE.set(scope)
        await kernel._agentic_phase3g_close_scope(token)
        assert "tool-interrupted" not in kernel._pending_tool_resumes
    asyncio.run(go())


def test_agentic_stage1_retry_changes_attempt_not_turn(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, mode="Local Agentic (Preserve Thinking)")
    backend = FakeBackend([repeated_reasoning(), "useful reasoning"])
    kernel = k.JackQwenKernel(backend, k.CFG)
    h = [{"role": "user", "content": "Make this clock work"}]
    packets = run_stage(k, kernel, name="extended_initial", history=h)
    assert packets[-1]["kind"] == "result"
    assert backend.calls == 2
    record = k._agentic_forensic_turn(h)
    assert record is not None
    assert record.status == "stage1_active"
    events = k._agentic_forensic_journal().events(record.turn_id)
    statuses = [e["status"] for e in events]
    assert statuses.count("stage1_active") == 2
    assert "stage1_failed" in statuses

    async def durable_retry():
        from cryptography.fernet import Fernet

        backend = FakeBackend([repeated_reasoning(), "useful reasoning"])
        kernel = k.JackQwenKernel(backend, k.CFG)
        monkeypatch.setattr(k, "KERNEL", kernel)
        path = tmp_path / "loop-owner.sqlite3"
        key = Fernet.generate_key().decode("ascii")
        scope = b"loop-owner"
        kernel._pending_authority._durable = k.DurablePendingStore(
            path, key, scope, lambda _: True)
        history = [{"role": "user", "content": "Inspect the clock source."}]
        turn = k._agentic_begin_turn(history, fresh=True)
        call = {"id": "durable-loop-owner", "type": "function",
                "function": {"name": "read", "arguments": '{"path":"clock.py"}'}}
        await kernel._register_stage_tool_resume(
            stage_key="extended_initial", history=history, secondary_system="",
            usage={}, tools=None, tool_choice="auto",
            data={"choices": [{"finish_reason": "tool_calls",
                "message": {"role": "assistant", "content": "", "tool_calls": [call]}}]})
        state = kernel._pending_tool_resumes[call["id"]]
        original_attempt = state.durable_owner_attempt
        assert original_attempt
        messages = [
            {"role": "user", "content": "Inspect the clock source."},
            {"role": "assistant", "content": "", "tool_calls": [call]},
            {"role": "tool", "tool_call_id": call["id"], "content": "verified clock source"},
        ]
        stream = kernel.stream({"messages": messages, "stream": True})
        try:
            while True:
                chunk = await asyncio.wait_for(anext(stream), timeout=3)
                if b"END STAGE 1" in chunk:
                    break
        finally:
            await stream.aclose()
        assert backend.calls == 2
        assert state.durable_owner_attempt != original_attempt
        assert state.frozen_stage1_answer == "completed"
        row = k._agentic_forensic_journal().get(turn)
        assert row["stage1_attempt"] == state.durable_owner_attempt
        receiver = k.JackQwenKernel(backend, k.CFG)
        receiver._pending_authority._durable = k.DurablePendingStore(
            path, key, scope, lambda _: True)
        material = receiver._pending_authority._durable.load([call["id"]])
        assert material["durable_owner_attempt"] == row["stage1_attempt"]
        assert material["frozen_stage1_answer"] == "completed"
        assert material["results"][0]["content"] == "verified clock source"

    asyncio.run(durable_retry())


def test_visible_output_loop_does_not_concatenate_retried_answers(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)

    class VisibleFirstBackend(FakeBackend):
        async def chat_stream(self, **kwargs):
            self.calls += 1
            try:
                yield {
                    "choices": [{"index": 0, "delta": {"content": "Visible partial answer"},
                                 "finish_reason": None}],
                    "usage": {},
                }
                yield {
                    "choices": [{"index": 0, "delta": {"reasoning_content": repeated_reasoning()},
                                 "finish_reason": None}],
                    "usage": {},
                }
            finally:
                self.closed += 1

    backend = VisibleFirstBackend([])
    kernel = k.JackQwenKernel(backend, k.CFG)
    with pytest.raises(k.PartialOutputLoopInterrupt) as interrupted:
        run_stage(k, kernel)
    assert interrupted.value.evidence_content == "Visible partial answer"
    assert interrupted.value.finish_reason == "operational_incomplete"
    assert interrupted.value.stage_key == "thesis"
    assert backend.calls == 1
    assert backend.closed == 1


def test_launcher_configuration_persists_selected_threshold(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    monkeypatch.setattr(k, "_config_paths", lambda: (tmp_path / "config.json", tmp_path / "unused.txt"))
    config = dict(k.CLI_DEFAULTS)
    config["loop_detector_repetitions"] = 128
    config["loop_detector_enabled"] = False
    k._save_cli_config(config)
    restored = k._load_cli_config()
    assert restored["loop_detector_repetitions"] == 128
    assert restored["loop_detector_enabled"] is False
    env = k._config_to_env(restored)
    assert env["JACK_LOOP_DETECTOR"] == "0"
    assert env["JACK_LOOP_REPETITIONS"] == "128"



def test_agentic_stage2_loop_aborts_without_retry_and_frozen_a1_survives(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, mode="Local Agentic (Preserve Thinking)")
    history = [{"role": "user", "content": "Construct the clock"}]
    turn_id = k._agentic_begin_turn(history, fresh=True)
    k._agentic_forensic_freeze(history, "EXACT FROZEN A1")
    history.append({
        "role": "assistant", "content": "EXACT FROZEN A1",
        "reasoning_content": "Stage1 reasoning evidence",
    })
    original = k._agentic_forensic_turn(history)
    frozen_hash = original.frozen_a1_sha256
    backend = FakeBackend([repeated_reasoning(), "unneeded retry"])
    kernel = k.JackQwenKernel(backend, k.CFG)
    with pytest.raises(k.RepeatedLoopInterrupt):
        run_stage(k, kernel, name="extended_reflection", history=history)
    assert backend.calls == 1
    assert backend.closed == 1
    record = k._agentic_forensic_turn(history)
    assert record.turn_id == turn_id
    assert record.frozen_a1_sha256 == frozen_hash
    assert history[-1]["content"] == "EXACT FROZEN A1"
    assert [e["status"] for e in k._agentic_forensic_journal().events(turn_id)].count("stage2_active") == 1

    degraded = kernel._agentic_degraded_result(
        history, {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        "EXACT FROZEN A1", "Stage-2 reasoning loop"
    )
    assert degraded.content == "EXACT FROZEN A1"
    assert degraded.finish_reason == "stop"
    assert "MEMORY NOT PRODUCED" in degraded.reasoning_content
    assert k._agentic_forensic_journal().get(turn_id)["status"] == "memory_failed"


def test_agentic_stream_loop_returns_exact_frozen_stage1_answer(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, mode="Local Agentic (Preserve Thinking)")
    backend = FakeBackend(["stage1 healthy", repeated_reasoning()])
    kernel = k.JackQwenKernel(backend, k.CFG)

    async def collect():
        return [chunk async for chunk in kernel.stream({
            "messages": [{"role": "user", "content": "Build a clock"}],
            "stream": True,
        })]

    wire = b"".join(asyncio.run(collect())).decode("utf-8")
    assert backend.calls == 2  # Stage 1, then one Stage 2 only
    assert backend.closed == 2
    assert "completed" in wire
    assert "MEMORY NOT PRODUCED" in wire
    assert "[END AGENTIC STAGE 2 — MEMORY COMPLETE" not in wire
    assert "data: [DONE]" in wire

def test_same_stage_correction_keeps_native_loop_state(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, mode="agentic", repetitions=4)
    cycle = " ".join(f"reason_{i:02d}" for i in range(64)) + " "

    class RejectingBackend:
        calls = 0

        async def chat_stream(self, **kwargs):
            self.calls += 1
            if self.calls <= 4:
                yield {"choices": [{"index": 0, "delta": {"reasoning_content": cycle}}]}
                yield {"choices": [{"index": 0, "delta": {"tool_calls": [
                    {"index": 0, "id": "bad-" + str(self.calls), "type": "function",
                     "function": {"name": "unavailable", "arguments": "{}"}}
                ]}, "finish_reason": "tool_calls"}]}
            else:
                yield {"choices": [{"index": 0, "delta": {"content": "completed"}, "finish_reason": "stop"}]}

    backend = RejectingBackend()
    kernel = k.JackQwenKernel(backend, k.CFG)
    async def run():
        return [packet async for packet in kernel._run_stage_streamed(
            [{"role": "user", "content": "Do it"}], "", "extended_initial", {},
            tools=[{"type": "function", "function": {"name": "read", "parameters": {"type": "object"}}}],
            append=False,
        )]
    packets = asyncio.run(run())
    assert backend.calls == 5
    assert "Loop Detected" in " ".join(p.get("text", "") for p in packets)
    assert packets[-1]["kind"] == "result"


def test_outer_release_failure_retires_only_owned_checkpoint(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, mode="off")

    async def go():
        import time
        kernel = k.KERNEL

        def pending(call_id):
            state = k.PendingToolResume(
                resume_id=call_id, stage_key="thesis",
                history=[{"role": "user", "content": "inspect"}, {
                    "role": "assistant", "content": "", "tool_calls": [{
                        "id": call_id, "type": "function",
                        "function": {"name": "read", "arguments": "{}"},
                    }],
                }],
                secondary_system="", usage={}, tools=None, tool_choice=None,
                expected_tool_call_ids=(call_id,), created_at=time.time(),
            )
            kernel._pending_authority.register(state)
            kernel._pending_tool_resumes[call_id] = state
            return state

        owned, unrelated = pending("owned"), pending("unrelated")
        kernel._pending_authority.transition(owned, in_flight=True)
        kernel._pending_authority.transition(unrelated, in_flight=True)

        async def source():
            async with kernel._semaphore, kernel._request_resume_scope():
                kernel._claim_request_resume(owned)
                yield b"safe"

        stream = source()
        assert await anext(stream) == b"safe"

        # ContextVar inheritance is not ownership. A child/queued task must
        # not be allowed to mark a different task's suspended checkpoint.
        async def other_task():
            kernel._note_outer_stream_failure(k.Phase4RestrictedPathInterrupt())
        await asyncio.create_task(other_task())
        assert k._REQUEST_RESUME_OWNER.get().get("outer_failure") is None

        kernel._note_outer_stream_failure(k.Phase4RestrictedPathInterrupt())
        await stream.aclose()
        assert "owned" not in kernel._pending_tool_resumes
        assert kernel._pending_tool_resumes["unrelated"] is unrelated
        assert unrelated.in_flight is True

    asyncio.run(go())


@pytest.mark.parametrize("stream", [False, True])
@pytest.mark.parametrize("outcome", ["backend_rejection", "length", "complete",
                                     "compaction_required", "max_context", "max_output"])
def test_agentic_stage2_preserves_frozen_answer_without_estimated_limits(monkeypatch, tmp_path, stream, outcome):
    import json

    k = load(monkeypatch, tmp_path, mode="Local Agentic (Preserve Thinking)", enabled=False)
    cfg = replace(k.CFG, dynamic_reasoning_defaults=False, dynamic_reasoning_rolling=True,
                  dynamic_reasoning_percent=100, dynamic_output_percent=100,
                  backend_rolling_confirmed=True,
                  backend_rolling_model="test-model", backend_rolling_context=64)
    memory = "observations: " + "x" * 256
    capacity_messages = {"compaction_required": k.COMPACTION_REQUIRED,
                         "max_context": k.MAX_CONTEXT, "max_output": k.MAX_OUTPUT}

    class BudgetBackend:
        context_length = 64
        working_context_length = 64
        _resolved_model = "test-model"
        calls = 0
        closed = 0

        def completion(self):
            self.calls += 1
            if self.calls == 1:
                return (
                    {"reasoning_content": "healthy reasoning", "content": "exact frozen A1"},
                    "stop", {"completion_tokens": 8, "completion_tokens_details": {"reasoning_tokens": 4}},
                )
            if outcome == "backend_rejection":
                raise k.HTTPException(status_code=502, detail="Backend rejected memory request")
            if outcome in capacity_messages:
                raise k.GenerationBudgetExceeded(
                    "output" if outcome == "max_output" else "admission",
                    message=capacity_messages[outcome], partial_content="uncommitted memory",
                )
            # Rolling attestation is not independent qualification. The output
            # exceeds a byte estimate of the configured allowance, but an
            # ordinary natural completion must still commit useful memory.
            # Actual length termination must never commit it.
            return (
                {"content": memory}, "length" if outcome == "length" else "stop",
                {"completion_tokens": 60, "completion_tokens_details": {"reasoning_tokens": 0}},
            )

        async def chat(self, **kwargs):
            message, finish, usage = self.completion()
            return {"choices": [{"message": {"role": "assistant", **message},
                                 "finish_reason": finish}], "usage": usage}

        async def chat_stream(self, **kwargs):
            try:
                message, finish, usage = self.completion()
                yield {"choices": [{"delta": message, "finish_reason": None}]}
                yield {"choices": [{"delta": {}, "finish_reason": finish}], "usage": usage}
            finally:
                self.closed += 1

    backend = BudgetBackend()
    kernel = k.JackQwenKernel(backend, cfg)
    request = {"messages": [{"role": "user", "content": "Build a clock"}], "stream": stream}

    async def exercise():
        if stream:
            wire = b"".join([chunk async for chunk in kernel.stream(request)]).decode()
            chunks = [json.loads(line[6:]) for line in wire.splitlines()
                      if line.startswith("data: ") and line != "data: [DONE]"]
            choices = [choice for chunk in chunks for choice in chunk.get("choices", [])]
            content = "".join(choice.get("delta", {}).get("content") or "" for choice in choices)
            reasoning = "".join(choice.get("delta", {}).get("reasoning_content") or "" for choice in choices)
            assert "data: [DONE]" in wire
            assert backend.closed == 2
        else:
            result = await kernel.run(request)
            content, reasoning = result.content, result.reasoning_content or ""
        if outcome == "complete":
            assert memory in content and "exact frozen A1" in content
            assert "MEMORY NOT PRODUCED" not in reasoning
        else:
            expected = "exact frozen A1"
            if outcome in capacity_messages:
                expected += "\n\n" + capacity_messages[outcome]
            assert content == expected
            assert "MEMORY NOT PRODUCED" in reasoning
            assert "uncommitted memory" not in content
        assert backend.calls == 2

    asyncio.run(exercise())

    if outcome == "backend_rejection":
        # Failure to record an ordinary memory-stage failure cannot erase
        # the already authenticated answer or trigger another inference.
        import sqlite3
        journal = k._agentic_forensic_journal()

        def unavailable(*_args, **_kwargs):
            raise sqlite3.OperationalError("simulated journal write outage")

        monkeypatch.setattr(journal, "fail", unavailable)
        backend.calls = backend.closed = 0
        asyncio.run(exercise())
        record = k._AGENTIC_TURN_LIFECYCLES[k._AGENTIC_ACTIVE_TURN.get()] if (
            k._AGENTIC_ACTIVE_TURN.get() is not None
        ) else list(k._AGENTIC_TURN_LIFECYCLES.values())[-1]
        assert record.status == "memory_failed"
        assert record.failure == "durable_failure_disposition_unavailable"


@pytest.mark.parametrize("stream", [False, True])
@pytest.mark.parametrize("finish", ["stop", "length"])
def test_one_shot_fresh_task_and_terminal_notice(monkeypatch, tmp_path, stream, finish):
    import json
    k = load(monkeypatch, tmp_path, mode="one-shot-max", enabled=False)
    assert k._one_shot_max_enabled() and k.AGENTIC_MODE and k.AGENTIC_CODER_MODE
    assert k.STAGES["coder_planner"].thinking and k.STAGES["extended_initial"].thinking
    seen = []

    class Backend:
        def reply(self, messages, profile):
            seen.append((list(messages), profile.name))
            if profile.name == k.STAGES["coder_planner"].name:
                return "Review the task, then independently verify the result.", "stop"
            assert profile.name == k.STAGES["extended_initial"].name
            return "current answer", finish

        async def chat(self, *, messages, profile, **kwargs):
            content, reason = self.reply(messages, profile)
            return {"choices": [{"message": {"content": content, "role": "assistant"},
                                 "finish_reason": reason}], "usage": {}}

        async def chat_stream(self, *, messages, profile, **kwargs):
            content, reason = self.reply(messages, profile)
            yield {"choices": [{"delta": {"content": content}, "finish_reason": None}]}
            yield {"choices": [{"delta": {}, "finish_reason": reason}]}

    kernel = k.JackQwenKernel(Backend(), k.CFG)

    async def exercise():
        messages = [{"role": "system", "content": "caller contract"},
                    {"role": "user", "content": "old task"},
                    {"role": "assistant", "content": "old answer", "reasoning_content": "old thinking"},
                    {"role": "tool", "tool_call_id": "old-call", "content": "old evidence"},
                    {"role": "user", "content": "new task"}]
        for task in ("new task", "follow up"):
            messages[-1] = {"role": "user", "content": task}
            request = {"messages": messages, "stream": stream}
            if stream:
                wire = b"".join([chunk async for chunk in kernel.stream(request)]).decode()
                chunks = [json.loads(line[6:]) for line in wire.splitlines()
                          if line.startswith("data: ") and line != "data: [DONE]"]
                choices = [choice for chunk in chunks for choice in chunk.get("choices", [])]
                content = "".join(choice.get("delta", {}).get("content") or "" for choice in choices)
                assert "data: [DONE]" in wire
                assert choices[-1]["finish_reason"] == finish
            else:
                result = await kernel.run(request)
                content = result.content
                assert result.finish_reason == finish
            expected = "current answer" + ("\n\n" + k.TASK_COMPLETE if finish == "stop" else "")
            assert content == expected
            assert [m.get("content") for m in seen[-2][0] if m.get("role") == "user"] == [task]
            assert not any(m.get("content") in ("old task", "old answer", "old evidence")
                           for m in seen[-1][0])
        assert [name for _, name in seen] == [
            k.STAGES["coder_planner"].name, k.STAGES["extended_initial"].name
        ] * 2

    asyncio.run(exercise())


def test_one_shot_nominal_budgets_do_not_claim_independent_qualification(monkeypatch, tmp_path):
    from types import SimpleNamespace
    k = load(monkeypatch, tmp_path, mode="one-shot-max", enabled=False)
    cfg = dict(k.CLI_DEFAULTS, reasoning_level="one-shot-max")
    backend = SimpleNamespace(working_context_length=16000, _resolved_model="test-model",
                              rolling_evidence="observed_native", logical_sequence_limit=0)
    status = k._dynamic_reasoning_status(cfg, backend)
    assert status["agent_minimum_context"] is None
    assert status["requested_reasoning_limit"] == 15840
    assert status["requested_output_limit"] == 17600
    assert status["requested_combined_limit"] == 33440
    assert not status["active"]
    assert status["rolling_status"] == "awaiting_independent_budget_qualification"
    assert status["reasoning_limit"] is None and status["combined_limit"] is None
    architect = k._dynamic_reasoning_status(cfg, backend, stage_key="coder_planner")
    assert architect["requested_reasoning_limit"] == 15840
    assert architect["requested_output_limit"] == 12000
    assert not architect["active"]
