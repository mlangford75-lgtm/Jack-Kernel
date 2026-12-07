"""Healthy lifecycle regressions derived from pinned Audit 4 reproductions."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path
from typing import Any, AsyncIterator, Dict, List

import pytest

import jack_kernel as jk
import jack_evidence_guard as ev
import deep_reasoning_pi_stream as dr_stream
from jack_tool_recovery import ToolRecoveryState


TARGET_COMMIT = "7f0016613b8241bcc844629e21198575d389f89e"
REPO_ROOT = Path(__file__).resolve().parent.parent


def _extract_sse_content(frames: List[bytes]) -> str:
    parts: List[str] = []
    for chunk in frames:
        text = chunk.decode("utf-8", "replace")
        for line in text.splitlines():
            if not line.startswith("data:"):
                continue
            raw = line[5:].strip()
            if not raw or raw == "[DONE]":
                continue
            obj = json.loads(raw)
            choices = obj.get("choices") or []
            if not choices:
                continue
            delta = choices[0].get("delta") or {}
            content = delta.get("content")
            if isinstance(content, str):
                parts.append(content)
    return "".join(parts)


def _extract_sse_reasoning(frames: List[bytes]) -> str:
    parts: List[str] = []
    for chunk in frames:
        text = chunk.decode("utf-8", "replace")
        for line in text.splitlines():
            if not line.startswith("data:"):
                continue
            raw = line[5:].strip()
            if not raw or raw == "[DONE]":
                continue
            obj = json.loads(raw)
            choices = obj.get("choices") or []
            if not choices:
                continue
            delta = choices[0].get("delta") or {}
            reasoning = delta.get("reasoning_content") or delta.get("reasoning")
            if isinstance(reasoning, str):
                parts.append(reasoning)
    return "".join(parts)


class _StubBackend:
    """Minimal OpenAI-compatible backend stub for deterministic streaming tests."""

    def __init__(self, script: List[List[Dict[str, Any]]]) -> None:
        self._script = list(script)
        self.calls: List[Dict[str, Any]] = []

    async def chat_stream(
        self,
        *,
        messages: List[Dict[str, Any]],
        secondary_system: str,
        profile: Any,
        tools: Any = None,
        tool_choice: Any = None,
    ) -> AsyncIterator[Dict[str, Any]]:
        self.calls.append({"stage": profile.name, "messages": list(messages), "tools": tools})
        if not self._script:
            raise AssertionError(f"Unexpected extra backend call for {profile.name}")
        chunks = self._script.pop(0)
        for chunk in chunks:
            yield chunk


def _chunk(delta: Dict[str, Any], finish_reason: str | None = None) -> Dict[str, Any]:
    return {"choices": [{"index": 0, "delta": delta, "finish_reason": finish_reason}]}


# ---------------------------------------------------------------------------
# Precondition: verify target experimental commit & unmodified production tree
# ---------------------------------------------------------------------------


def test_r1_streamed_completion_matches_authenticated_run(monkeypatch, tmp_path: Path):
    assert jk.DEBUGGING_INSTRUCTIONS_PATH.is_file(), "Missing Agents/Debugger/Instructions.md"
    assert jk.DEBUGGING_REPORT_TEMPLATE_PATH.is_file(), "Missing Agents/Debugger/Debugging_Report.md"

    reports_root = tmp_path / "Reports"
    reports_root.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(jk, "DEBUGGING_REPORTS_ROOT", reports_root)
    monkeypatch.setattr(jk, "CODE_DEBUGGING_MODE", True)
    monkeypatch.setattr(jk, "AGENTIC_MODE", False)
    monkeypatch.setattr(jk, "ULTRA_MODE", False)
    monkeypatch.setattr(jk, "ULTRA_REVIEW_MODE", False)
    monkeypatch.setattr(jk, "DEEP_REASONING_MODE", False)
    monkeypatch.setattr(jk, "SELF_ADVERSARIAL_MODE", False)
    monkeypatch.setattr(jk, "TRANSLATOR_MODE", False)
    monkeypatch.setattr(jk, "_RUNTIME_PATH_POLICY", None)

    jk._DEBUGGING_RUNS.clear()
    jk._debugging_close_completed_index()

    intake_ack = "Intake recorded. Starting five-pass audit."
    final_report_text = "# Repair Specification\n\n1. CRITICAL: Fix race condition in app.py."
    script = [
        [_chunk({"content": f"DEBUGGING_INTAKE_COMPLETE: {intake_ack}"}), _chunk({}, "stop")],
        [_chunk({"content": "Pass 1 finding summary."}), _chunk({}, "stop")],
        [_chunk({"content": "Pass 2 finding summary."}), _chunk({}, "stop")],
        [_chunk({"content": "Pass 3 finding summary."}), _chunk({}, "stop")],
        [_chunk({"content": "Pass 4 finding summary."}), _chunk({}, "stop")],
        [_chunk({"content": "Pass 5 finding summary."}), _chunk({}, "stop")],
        [_chunk({"content": final_report_text}), _chunk({}, "stop")],
    ]
    backend = _StubBackend(script)
    kernel = jk.JackQwenKernel(backend, jk.CFG)
    tools = [{
        "type": "function",
        "function": {
            "name": "read",
            "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]},
        },
    }]
    request_body = {
        "messages": [{"role": "user", "content": "Audit app.py for concurrency bugs."}],
        "tools": tools,
        "stream": True,
    }

    try:
        async def collect() -> List[bytes]:
            out: List[bytes] = []
            async for frame in kernel.stream(request_body):
                out.append(frame)
            return out

        frames = asyncio.run(collect())

        # Strict preconditions: all 7 stages ran cleanly & retired into completed index
        assert len(backend.calls) == 7, f"Expected 7 stages (intake+5 passes+summary), got {len(backend.calls)}"
        assert not jk._DEBUGGING_RUNS, "Completed run should be retired from _DEBUGGING_RUNS"
        assembled = _extract_sse_content(frames)
        # Audit 5 separates completed intake from authoritative report content.
        # The acknowledgment remains observable, but cannot change report identity.
        assert assembled == final_report_text, (
            f"Unexpected streamed assistant.content shape: {assembled!r}"
        )
        assert intake_ack in _extract_sse_reasoning(frames)
        assert intake_ack not in assembled

        # Positive control: exact raw final_report_text DOES match the completed run
        control_followup = [
            {"role": "user", "content": "Audit app.py for concurrency bugs."},
            {"role": "assistant", "content": final_report_text},
            {"role": "user", "content": "Explain item 1 in more detail."},
        ]
        control_match = jk._debugging_completed_run_for_history(control_followup)
        assert control_match is not None, "Control failed: raw final_report_text did not match completed index"

        # The actual streamed assistant content must match the same completed run.
        streamed_followup = [
            {"role": "user", "content": "Audit app.py for concurrency bugs."},
            {"role": "assistant", "content": assembled},
            {"role": "user", "content": "Explain item 1 in more detail."},
        ]
        streamed_match = jk._debugging_completed_run_for_history(streamed_followup)
        assert streamed_match == control_match
        assert jk._debugging_completed_run_for_history([
            streamed_followup[0], {"role": "assistant", "content": "unrelated" + final_report_text},
            streamed_followup[-1],
        ]) is None
    finally:
        jk._DEBUGGING_RUNS.clear()
        jk._debugging_close_completed_index()


# ---------------------------------------------------------------------------
# R2: _run_stage_streamed() drops empty_stream_retry_depth on validation repair
# ---------------------------------------------------------------------------


def _r2_base_history_and_tools() -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    tools = [{
        "type": "function",
        "function": {
            "name": "write",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
                "required": ["path", "content"],
            },
        },
    }]
    history: List[Dict[str, Any]] = [
        {"role": "user", "content": "Create foo.txt"},
        {
            "role": "assistant",
            "content": "",
            "tool_calls": [{
                "id": "call_done_1",
                "type": "function",
                "function": {"name": "write", "arguments": '{"path":"foo.txt","content":"hello"}'},
            }],
            "_jack_internal_tool_exchange": True,
            "_jack_stage_key": "thesis",
        },
        {
            "role": "tool",
            "tool_call_id": "call_done_1",
            "name": "write",
            "content": "wrote 5 bytes",
            "_jack_internal_tool_exchange": True,
            "_jack_tool_outcome": "SUCCESS",
        },
    ]
    return history, tools


def _run_stage_streamed_sync(kernel: jk.JackQwenKernel, history: List[Dict[str, Any]], tools: List[Dict[str, Any]]) -> Dict[str, Any]:
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

    async def _run() -> Dict[str, Any]:
        token = jk._TOOL_RECOVERY_STATE.set(ToolRecoveryState())
        try:
            result = None
            async for pkt in kernel._run_stage_streamed(history, "", "thesis", usage, tools=tools, append=False):
                if pkt.get("kind") == "result":
                    result = pkt["data"]
            assert result is not None, "Stage produced no result packet"
            return result
        finally:
            jk._TOOL_RECOVERY_STATE.reset(token)

    return asyncio.run(_run())


def test_r2_control_empty_stream_recovery_blocks_duplicate_mutation(monkeypatch):
    """Positive control: without intervening schema repair, duplicate completed mutation IS blocked."""
    monkeypatch.setattr(jk, "CODE_DEBUGGING_MODE", False)
    monkeypatch.setattr(jk, "AGENTIC_MODE", False)
    monkeypatch.setattr(jk, "ULTRA_MODE", False)
    monkeypatch.setattr(jk, "ULTRA_REVIEW_MODE", False)
    monkeypatch.setattr(jk, "DEEP_REASONING_MODE", False)
    monkeypatch.setattr(jk, "SELF_ADVERSARIAL_MODE", False)
    monkeypatch.setattr(jk, "_RUNTIME_PATH_POLICY", None)

    history, tools = _r2_base_history_and_tools()
    script = [
        # Gen 1: reasoning only -> empty_stream_retry_depth becomes 1
        [_chunk({"reasoning_content": "Hmm..."}), _chunk({}, "stop")],
        # Gen 2: repeats completed mutation -> MUST be rejected by _recovery_repeats_completed_mutation
        [
            _chunk({"tool_calls": [{"index": 0, "id": "call_dup_mutation", "type": "function", "function": {"name": "write", "arguments": '{"path":"foo.txt","content":"hello"}'}}]}),
            _chunk({}, "tool_calls"),
        ],
        # Gen 3: clean final text after host rejection
        [_chunk({"content": "Already created foo.txt."}), _chunk({}, "stop")],
    ]
    backend = _StubBackend(script)
    kernel = jk.JackQwenKernel(backend, jk.CFG)
    result = _run_stage_streamed_sync(kernel, history, tools)

    assert len(backend.calls) == 3, f"Expected 3 generations in control, got {len(backend.calls)}"
    msg = result["choices"][0]["message"]
    assert not msg.get("tool_calls"), "Control failed: duplicate mutation was not rejected"
    assert msg.get("content") == "Already created foo.txt."


def test_r2_schema_repair_preserves_empty_stream_retry_depth(monkeypatch):
    """A schema-repair continuation retains the completed-mutation replay guard."""
    monkeypatch.setattr(jk, "CODE_DEBUGGING_MODE", False)
    monkeypatch.setattr(jk, "AGENTIC_MODE", False)
    monkeypatch.setattr(jk, "ULTRA_MODE", False)
    monkeypatch.setattr(jk, "ULTRA_REVIEW_MODE", False)
    monkeypatch.setattr(jk, "DEEP_REASONING_MODE", False)
    monkeypatch.setattr(jk, "SELF_ADVERSARIAL_MODE", False)
    monkeypatch.setattr(jk, "_RUNTIME_PATH_POLICY", None)

    history, tools = _r2_base_history_and_tools()
    script = [
        # Gen 1: reasoning only -> empty_stream_retry_depth becomes 1
        [_chunk({"reasoning_content": "Hmm..."}), _chunk({}, "stop")],
        # Gen 2: malformed tool call (missing required "content") -> validation-repair recursion
        [
            _chunk({"tool_calls": [{"index": 0, "id": "call_bad", "type": "function", "function": {"name": "write", "arguments": '{"path":"foo.txt"}'}}]}),
            _chunk({}, "tool_calls"),
        ],
        # Gen 3: repeats exact completed mutation -> erroneously released because depth reset to 0
        [
            _chunk({"tool_calls": [{"index": 0, "id": "call_dup_mutation", "type": "function", "function": {"name": "write", "arguments": '{"path":"foo.txt","content":"hello"}'}}]}),
            _chunk({}, "tool_calls"),
        ],
        [_chunk({"content": "Already created foo.txt."}), _chunk({}, "stop")],
    ]
    backend = _StubBackend(script)
    kernel = jk.JackQwenKernel(backend, jk.CFG)
    result = _run_stage_streamed_sync(kernel, history, tools)

    # Strict preconditions: Gen 1 recovered, Gen 2 rejected, Gen 3 executed
    assert len(backend.calls) == 4, f"Expected 4 backend calls, got {len(backend.calls)}"
    assert any(
        isinstance(m, dict) and m.get("_jack_internal_tool_validation_rejection") is True
        for m in history
    ), "Precondition failed: Gen 2 schema rejection notice not recorded in history"

    # The duplicate completed mutation must not reach the executor.
    released_calls = result["choices"][0]["message"].get("tool_calls") or []
    assert not released_calls
    assert result["choices"][0]["message"]["content"] == "Already created foo.txt."


# ---------------------------------------------------------------------------
# R3: Code Debugging streamed loops omit contextlib.aclosing() on early abort
# ---------------------------------------------------------------------------


def test_r3_control_native_mode_closes_backend_stream_immediately(monkeypatch):
    """Positive control: Native mode wraps _run_stage_streamed with contextlib.aclosing()."""
    monkeypatch.setattr(jk, "CODE_DEBUGGING_MODE", False)
    monkeypatch.setattr(jk, "AGENTIC_MODE", False)
    monkeypatch.setattr(jk, "ULTRA_MODE", False)
    monkeypatch.setattr(jk, "ULTRA_REVIEW_MODE", False)
    monkeypatch.setattr(jk, "DEEP_REASONING_MODE", False)
    monkeypatch.setattr(jk, "SELF_ADVERSARIAL_MODE", False)
    monkeypatch.setattr(jk, "TRANSLATOR_MODE", False)
    monkeypatch.setattr(jk, "_RUNTIME_PATH_POLICY", None)

    backend_closed = False

    async def run() -> tuple[str, bool]:
        stall = asyncio.Event()

        class _HangingBackend:
            async def chat_stream(self, **_kwargs) -> AsyncIterator[Dict[str, Any]]:
                nonlocal backend_closed
                try:
                    yield _chunk({"reasoning_content": "native step 1"})
                    await stall.wait()
                finally:
                    backend_closed = True

        kernel = jk.JackQwenKernel(_HangingBackend(), jk.CFG)
        stream = kernel.stream({"messages": [{"role": "user", "content": "hi"}], "stream": True})
        try:
            first = await stream.__anext__()
            second = await stream.__anext__()
            assert "assistant" in first.decode("utf-8")
            reasoning = _extract_sse_reasoning([second])
            await stream.aclose()
            closed_immediately = backend_closed
            return reasoning, closed_immediately
        finally:
            stall.set()
            await asyncio.sleep(0.02)

    reasoning, closed_immediately = asyncio.run(run())
    assert reasoning == "native step 1", f"Precondition failed: expected reasoning delta, got {reasoning!r}"
    assert closed_immediately is True, "Control failed: Native mode did not close backend_stream synchronously"


def test_r3_code_debugging_closes_backend_stream(monkeypatch, tmp_path: Path):
    """Debugging closes its backend iterator synchronously on early exit."""
    reports_root = tmp_path / "Reports"
    reports_root.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(jk, "DEBUGGING_REPORTS_ROOT", reports_root)
    monkeypatch.setattr(jk, "CODE_DEBUGGING_MODE", True)
    monkeypatch.setattr(jk, "AGENTIC_MODE", False)
    monkeypatch.setattr(jk, "ULTRA_MODE", False)
    monkeypatch.setattr(jk, "ULTRA_REVIEW_MODE", False)
    monkeypatch.setattr(jk, "DEEP_REASONING_MODE", False)
    monkeypatch.setattr(jk, "SELF_ADVERSARIAL_MODE", False)
    monkeypatch.setattr(jk, "TRANSLATOR_MODE", False)
    monkeypatch.setattr(jk, "_RUNTIME_PATH_POLICY", None)

    jk._DEBUGGING_RUNS.clear()
    jk._debugging_close_completed_index()
    backend_closed = False

    try:
        async def run() -> tuple[str, bool]:
            stall = asyncio.Event()

            class _HangingBackend:
                async def chat_stream(self, **_kwargs) -> AsyncIterator[Dict[str, Any]]:
                    nonlocal backend_closed
                    try:
                        yield _chunk({"reasoning_content": "intake step 1"})
                        await stall.wait()
                    finally:
                        backend_closed = True

            kernel = jk.JackQwenKernel(_HangingBackend(), jk.CFG)
            request_body = {
                "messages": [{"role": "user", "content": "Audit app.py"}],
                "tools": [{"type": "function", "function": {"name": "read", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}}],
                "stream": True,
            }
            stream = kernel.stream(request_body)
            try:
                first = await stream.__anext__()
                second = await stream.__anext__()
                assert "assistant" in first.decode("utf-8")
                reasoning = _extract_sse_reasoning([second])
                await stream.aclose()
                # Check IMMEDIATELY before GC / deferred loop finalizer ticks
                closed_immediately = backend_closed
                return reasoning, closed_immediately
            finally:
                stall.set()
                await asyncio.sleep(0.05)

        reasoning, closed_immediately = asyncio.run(run())
        assert reasoning == "intake step 1", f"Precondition failed: expected intake reasoning delta, got {reasoning!r}"
        assert closed_immediately is True
    finally:
        jk._DEBUGGING_RUNS.clear()
        jk._debugging_close_completed_index()


# ---------------------------------------------------------------------------
# R4: Deep Reasoning orphans run_task & semaphore on hard security interrupt
#     (plus T4 companion proving ordinary client disconnect preserves work)
# ---------------------------------------------------------------------------


class _DeepReasoningFakeKernel:
    def __init__(self, reasoning_text: str) -> None:
        self._semaphore = asyncio.Semaphore(1)
        self.reasoning_text = reasoning_text
        self.entered = asyncio.Event()
        self.proceed = asyncio.Event()
        self.finished_after_yield = False
        self.cancelled = False

    async def _run_impl(self, request_body: Dict[str, Any]) -> jk.KernelResult:
        async with self._semaphore:
            self.entered.set()
            sink = dr_stream.current_reasoning_sink()
            assert sink is not None, "Precondition failed: ReasoningSink was not bound"
            sink.offer("reasoning", self.reasoning_text)
            try:
                await asyncio.wait_for(self.proceed.wait(), timeout=2.0)
                self.finished_after_yield = True
            except asyncio.CancelledError:
                self.cancelled = True
                raise
            return jk.KernelResult(
                content="Committed synthesis answer.",
                tool_calls=None,
                finish_reason="stop",
                usage={"prompt_tokens": 10, "completion_tokens": 10, "total_tokens": 20},
            )


def test_r4_companion_ordinary_disconnect_preserves_deep_reasoning_work():
    """T4 positive control: ordinary client disconnect must preserve legitimate in-flight work."""

    async def run():
        kernel = _DeepReasoningFakeKernel("Benign reasoning text.")
        source = dr_stream.deep_reasoning_pi_stream(kernel, {"messages": [{"role": "user", "content": "hi"}]}, jk)
        first = await source.__anext__()
        second = await source.__anext__()
        assert "assistant" in first.decode("utf-8")
        assert _extract_sse_reasoning([second]) == "Benign reasoning text."
        await source.aclose()
        assert kernel.entered.is_set()
        assert kernel._semaphore.locked() is True
        kernel.proceed.set()
        await asyncio.sleep(0.05)
        return kernel.cancelled, kernel.finished_after_yield, kernel._semaphore.locked()

    cancelled, finished, sem_locked = asyncio.run(run())
    assert cancelled is False
    assert finished is True
    assert sem_locked is False


def test_r4_deep_reasoning_hard_security_interrupt_settles_run_task():
    """A confirmed Canary interrupt settles the exact running task."""
    canaries = ev.DeterministicCanarySet(
        [ev.CanaryPattern("test-canary", ev.CanaryTier.A, "CANARY_SECRET_XYZ_9876543210", sensitivity_percent=100)],
        max_window=64,
    )

    async def run():
        kernel = _DeepReasoningFakeKernel("Thinking... CANARY_SECRET_XYZ_9876543210 leaked!")
        source = dr_stream.deep_reasoning_pi_stream(kernel, {"messages": [{"role": "user", "content": "hi"}]}, jk)
        guarded = ev._guarded_stream(lambda _b: source, {}, canaries=canaries)
        matched_canary_id = None
        try:
            with pytest.raises(ev.StreamingIRQCanaryInterrupt) as exc_info:
                try:
                    async for _frame in guarded:
                        pass
                finally:
                    await guarded.aclose()
                    await source.aclose()
            matched_canary_id = exc_info.value.match.canary_id
            await asyncio.sleep(0.03)
            sem_locked_after_interrupt = kernel._semaphore.locked()
            kernel.proceed.set()
            await asyncio.sleep(0.05)
            return (
                matched_canary_id,
                sem_locked_after_interrupt,
                kernel.cancelled,
                kernel.finished_after_yield,
            )
        finally:
            kernel.proceed.set()

    matched_id, sem_locked, cancelled, finished = asyncio.run(run())
    # Strict precondition: exact canary hard interrupt fired
    assert matched_id == "test-canary", f"Unexpected canary match: {matched_id!r}"
    # The security interruption must release the semaphore without continuing the task.
    assert sem_locked is False
    assert cancelled is True and finished is False

def test_r4_interrupt_isolated_to_exact_stream_and_safe_prefix_settled():
    canaries = ev.DeterministicCanarySet(
        [ev.CanaryPattern("synthetic-test", ev.CanaryTier.A, "SYNTHETIC_PROTECTED_VALUE_123456", sensitivity_percent=100)],
        max_window=64,
    )

    async def exercise():
        bad = _DeepReasoningFakeKernel("Safe prefix. SYNTHETIC_PROTECTED_VALUE_123456")
        good = _DeepReasoningFakeKernel("Legitimate independent work.")
        ready = asyncio.Event()
        release = asyncio.Event()

        async def independent():
            stream = dr_stream.deep_reasoning_pi_stream(good, {}, jk)
            try:
                await stream.__anext__()
                await stream.__anext__()
                ready.set()
                await release.wait()
            finally:
                await stream.aclose()

        other = asyncio.create_task(independent())
        source = dr_stream.deep_reasoning_pi_stream(bad, {}, jk)
        guarded = ev._guarded_stream(lambda _b: source, {}, canaries=canaries)
        try:
            await asyncio.wait_for(ready.wait(), 2)
            await guarded.__anext__()
            safe = await guarded.__anext__()
            assert "Safe prefix." in _extract_sse_reasoning([safe])
            assert "SYNTHETIC_PROTECTED_VALUE_123456" not in safe.decode()
            # The producer is already settled before yielding the safe prefix.
            assert bad.cancelled and not bad._semaphore.locked()
            assert not good.cancelled and good._semaphore.locked()
            with pytest.raises(ev.StreamingIRQCanaryInterrupt):
                await guarded.__anext__()
        finally:
            await guarded.aclose()
            await source.aclose()
            release.set()
            await other
            good.proceed.set()
            await asyncio.sleep(0.05)
        assert good.finished_after_yield and not good.cancelled

    asyncio.run(exercise())
