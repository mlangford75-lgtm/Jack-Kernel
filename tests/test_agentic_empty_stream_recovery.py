"""Agentic empty SSE recovery never replays completed tools or changes the turn."""
import asyncio
import importlib.util
import sys
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(monkeypatch, tmp_path):
    monkeypatch.setenv("JACK_REASONING_LEVEL", "agentic")
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", "balanced")
    monkeypatch.setenv("JACK_AGENTIC_FINAL_REVIEW", "0")
    monkeypatch.setenv("JACK_AGENTIC_STAGE1_VERIFY_BEFORE_ALIGNMENT", "0")
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_FINAL_REVIEW", "0")
    monkeypatch.setenv("JACK_BACKEND_MODEL", "test-model")
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_LOOP_DETECTOR", "0")
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    monkeypatch.setenv("JACK_AGENTIC_FORENSIC_DB", str(tmp_path / (uuid.uuid4().hex + ".sqlite")))
    name = "agentic_empty_recovery_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    k = importlib.util.module_from_spec(spec)
    sys.modules[name] = k
    spec.loader.exec_module(k)
    return k


def response(text=None):
    return {"choices": [{"index": 0, "delta": ({"content": text} if text else {}),
             "finish_reason": "stop"}], "usage": {}}


@pytest.mark.parametrize("after_tools", [False, True])
def test_single_empty_retries_same_stream_without_replaying_tools(monkeypatch, tmp_path, after_tools):
    async def run():
        k = load(monkeypatch, tmp_path)
        class Backend:
            def __init__(self):
                self.calls = []
            async def chat_stream(self, **kwargs):
                self.calls.append(kwargs)
                yield response("Recovered answer" if len(self.calls) == 2 else None)
        b = Backend()
        kernel = k.JackQwenKernel(b, k.CFG)
        h = [{"role": "user", "content": "Inspect workspace"}]
        if after_tools:
            h.extend([
                {"role": "assistant", "content": "", "tool_calls": [
                    {"id": "already-ran", "type": "function",
                     "function": {"name": "bash", "arguments": '{"command":"ls"}'}}]},
                {"role": "tool", "tool_call_id": "already-ran", "content": "(no output)"},
            ])
        tools = [{"type": "function", "function": {"name": "bash", "parameters": {
            "type": "object", "properties": {"command": {"type": "string"}}}}}]
        packets = [p async for p in kernel._run_stage_streamed(
            h, "", "extended_initial", {}, tools=tools, tool_choice="auto",
            same_stage_resume=after_tools, append=False)]
        assert len(b.calls) == 2, "only one streaming retry is allowed"
        assert b.calls[0]["messages"] is h and b.calls[1]["messages"] is h
        if after_tools:
            assert b.calls[1]["tools"] == tools
            assert b.calls[1]["tool_choice"] == "auto"
        results = [p["data"] for p in packets if p["kind"] == "result"]
        assert len(results) == 1
        assert results[0]["choices"][0]["message"]["content"] == "Recovered answer"
        assert sum(x.get("role") == "tool" for x in h) == int(after_tools)
    asyncio.run(run())


def test_double_empty_fails_with_bounded_attempts(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path)
        class Backend:
            def __init__(self):
                self.calls = 0
            async def chat_stream(self, **kwargs):
                self.calls += 1
                yield response()
        b = Backend()
        kernel = k.JackQwenKernel(b, k.CFG)
        with pytest.raises(k.HTTPException, match="after one same-stage streaming retry"):
            async for _ in kernel._run_stage_streamed(
                    [{"role": "user", "content": "Hello"}], "",
                    "extended_initial", {}, append=False):
                pass
        assert b.calls == 2
    asyncio.run(run())


def _call(name, arguments, call_id):
    import json
    return {"id": call_id, "type": "function",
            "function": {"name": name, "arguments": json.dumps(arguments)}}


def test_recovery_duplicate_mutation_guard_is_surgical(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    prior = _call("write", {"path": "created.txt", "content": "done"}, "completed-id")
    duplicate = _call("write", {"content": "done", "path": "created.txt"}, "new-id")
    different = _call("write", {"path": "different.txt", "content": "new"}, "fresh-id")
    listing = _call("bash", {"command": "ls -R ."}, "read-id")
    history = [
        {"role": "user", "content": "Create files"},
        {"role": "assistant", "content": "", "tool_calls": [prior],
         "_jack_internal_tool_exchange": True, "_jack_stage_key": "extended_initial"},
        {"role": "tool", "tool_call_id": "completed-id", "content": "written",
         "_jack_internal_tool_exchange": True},
    ]
    assert k._recovery_repeats_completed_mutation(history, [duplicate])
    assert k._recovery_repeats_completed_mutation(history, [listing, duplicate])
    assert not k._recovery_repeats_completed_mutation(history, [different])
    assert not k._recovery_repeats_completed_mutation(history, [listing])
    read = _call("read", {"path": "created.txt"}, "verification")
    allowed, notices = k._partition_recovery_replays(
        history, [duplicate, read, different], stage_key="extended_initial")
    assert allowed == [read]
    assert len(notices) == 2
    assert k._recovery_tool_effect(read) == "READ"
    opaque = _call("mcp__external__operation", {"value": "x"}, "opaque")
    assert k._recovery_tool_effect(opaque) == "UNKNOWN"
    history[1]["tool_calls"].append(opaque)
    history.append({"role": "tool", "tool_call_id": "opaque", "content": "returned",
                    "_jack_internal_tool_exchange": True, "_jack_tool_outcome": k.TOOL_UNKNOWN})
    from types import SimpleNamespace
    token = k._TOOL_RECOVERY_PENDING.set(SimpleNamespace(
        interrupted_inference=True, in_flight=False, stage_key="extended_initial"))
    try:
        repeat_opaque = {**opaque, "id": "opaque-repeat"}
        assert k._recovery_repeats_completed_mutation(
            history, [repeat_opaque], stage_key="extended_initial")
        allowed, notices = k._partition_recovery_replays(
            history, [repeat_opaque, read], stage_key="extended_initial")
        assert allowed == [read] and len(notices) == 1
    finally:
        k._TOOL_RECOVERY_PENDING.reset(token)
    # A successful read sibling may publish another tool checkpoint. That
    # does not reconcile the unknown external effect or renew replay authority.
    history.append({"role": "user", "content": "Host recovery advisory",
                    "_jack_internal_tool_validation_rejection": True,
                    "_jack_internal_abrupt_inference_recovery": "extended_initial"})
    assert k._recovery_repeats_completed_mutation(
        history, [repeat_opaque], stage_key="extended_initial")
    differently_cased = _call("mcp__external__Operation", {"value": "x"}, "case")
    assert not k._recovery_repeats_completed_mutation(
        history, [differently_cased], stage_key="extended_initial")
    # Compact evidence must preserve the exact admitted callable even when
    # the returned result supplies a different (case-sensitive) tool name.
    receipts = k._tool_evidence_receipts_from_group([
        history[1], history[2],
        {**history[3], "name": "mcp__external__Operation"},
    ])
    compact = [history[0], *receipts, history[-1]]
    assert receipts[-1]["_jack_tool_name"] == "mcp__external__operation"
    assert k._recovery_repeats_completed_mutation(
        compact, [repeat_opaque], stage_key="extended_initial")
    assert not k._recovery_repeats_completed_mutation(
        compact, [differently_cased], stage_key="extended_initial")
    # A request's executor shell dialect is not a custom tool contract.
    context_token = k._PHASE4_EXECUTOR_REQUEST_CONTEXT.set(SimpleNamespace(command_dialect="bash"))
    try:
        custom = _call("mcp__external__operation", {"command": "ls"}, "custom")
        assert k._recovery_tool_effect(custom) == "UNKNOWN"
    finally:
        k._PHASE4_EXECUTOR_REQUEST_CONTEXT.reset(context_token)
    # New work after an actual recovery marker is not part of the
    # interrupted prefix. Unrelated reported success cannot release it.
    new_call = _call("write", {"path": "later.txt", "content": "new"}, "later")
    new_result = {"role": "tool", "tool_call_id": "later", "content": "written",
                  "_jack_internal_tool_exchange": True, "_jack_tool_outcome": k.TOOL_SUCCESS}
    history.extend([
        {"role": "assistant", "content": "", "tool_calls": [new_call],
         "_jack_internal_tool_exchange": True, "_jack_stage_key": "extended_initial"},
        new_result,
    ])
    history[2]["_jack_tool_outcome"] = k.TOOL_SUCCESS
    pending = SimpleNamespace(interrupted_inference=False, in_flight=True,
                              stage_key="extended_initial", history=history[:-1],
                              accepted_tool_results=[new_result], expected_tool_call_ids=("later",))
    token = k._TOOL_RECOVERY_PENDING.set(pending)
    try:
        assert k._recovery_repeats_completed_mutation(
            history, [duplicate], stage_key="extended_initial")
        assert not k._recovery_repeats_completed_mutation(
            history, [new_call], stage_key="extended_initial")
        assert k._recovery_replay_keys(
            history, [new_call], stage_key="extended_initial", fresh_empty_retry=True)
    finally:
        k._TOOL_RECOVERY_PENDING.reset(token)
    # A subsequent real crash brings the newly interrupted operation into
    # scope. This is a new boundary, not a stage-wide mutation blacklist.
    history.append({"role": "user", "content": "New recovery advisory",
                    "_jack_internal_tool_validation_rejection": True,
                    "_jack_internal_abrupt_inference_recovery": "extended_initial"})
    assert k._recovery_repeats_completed_mutation(
        history, [new_call], stage_key="extended_initial")
    # No earlier user turn may cause a duplicate suppression in this one.
    history.extend([{"role": "user", "content": "New independent request"}])
    assert not k._recovery_repeats_completed_mutation(history, [duplicate])


def test_runtime_activity_reports_only_backend_prompt_usage(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path)
        tracker = k.RuntimeActivityTracker()
        async with tracker.request_scope("stream"):
            await tracker.update(stage_key="extended_initial", stage_name="Agentic Stage 1",
                                 backend_request_active=True)
            initial = await tracker.snapshot()
            assert initial["requests"][0]["backend_prompt_tokens"] is None
            await tracker.update(
                backend_stream_phase="tool_arguments",
                backend_stream_bytes={"reasoning": 24, "content": 7, "tool_arguments": 130},
                backend_prompt_tokens=12345,
                backend_total_tokens=12389,
                backend_last_recognized_at_unix=__import__("time").time(),
            )
            observed = (await tracker.snapshot())["requests"][0]
            assert observed["backend_prompt_tokens"] == 12345
            assert observed["backend_total_tokens"] == 12389
            assert observed["backend_stream_phase"] == "tool_arguments"
            assert observed["backend_stream_bytes"]["tool_arguments"] == 130
            await tracker.update(backend_request_active=False)
            await tracker.update(backend_request_active=True)
            again = (await tracker.snapshot())["requests"][0]
            assert again["backend_prompt_tokens"] is None
            assert again["last_backend_prompt_tokens"] == 12345
            assert again["backend_total_tokens"] is None
            assert again["last_backend_total_tokens"] == 12389
    asyncio.run(run())


def test_empty_stream_recovery_can_release_a_new_read_only_tool(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path)
        calls = []
        proposed = _call("bash", {"command": "ls -R newly-created-project"}, "fresh-tool-id")

        class Backend:
            async def chat_stream(self, **kwargs):
                calls.append(kwargs)
                if len(calls) == 1:
                    yield response()
                else:
                    yield {
                        "choices": [{"index": 0, "delta": {"tool_calls": [
                            {**proposed, "index": 0}
                        ]}, "finish_reason": "tool_calls"}],
                        "usage": {},
                    }

        tools = [{"type": "function", "function": {"name": "bash",
                  "parameters": {"type": "object", "properties": {
                      "command": {"type": "string"}
                  }}}}]
        history = [
            {"role": "user", "content": "Inspect both locations"},
            {"role": "assistant", "tool_calls": [
                _call("bash", {"command": "ls -R previous-location"}, "old-id")],
                "_jack_internal_tool_exchange": True, "_jack_stage_key": "extended_initial"},
            {"role": "tool", "tool_call_id": "old-id", "content": "Existing files",
             "_jack_internal_tool_exchange": True},
        ]
        kernel = k.JackQwenKernel(Backend(), k.CFG)
        packets = [packet async for packet in kernel._run_stage_streamed(
            history, "", "extended_initial", {}, tools=tools,
            tool_choice="auto", same_stage_resume=True, append=False)]
        assert len(calls) == 2
        assert calls[1]["tools"] == tools
        result = [packet["data"] for packet in packets if packet["kind"] == "result"]
        assert len(result) == 1
        assert result[0]["choices"][0]["message"]["tool_calls"][0]["function"]["name"] == "bash"
        assert sum(item.get("role") == "tool" for item in history) == 1
    asyncio.run(run())



def test_stage2_streamed_reasoning_only_empty_degrades_without_tool_recovery_notice(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path)
        calls = []

        class Backend:
            async def chat_stream(self, **kwargs):
                calls.append(kwargs)
                if len(calls) == 1:
                    yield {"choices": [{"index": 0, "delta": {"reasoning_content": "Stage 1 work"}, "finish_reason": None}], "usage": {}}
                    yield {"choices": [{"index": 0, "delta": {"content": "Frozen A1"}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 10, "completion_tokens": 5}}
                else:
                    yield {"choices": [{"index": 0, "delta": {"reasoning_content": "Stage 2 thought only"}, "finish_reason": None}], "usage": {}}
                    yield {"choices": [{"index": 0, "delta": {"content": ""}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 10, "completion_tokens": 3}}

        kernel = k.JackQwenKernel(Backend(), k.CFG)
        req = {"model": "jack-kernel", "stream": True, "messages": [{"role": "user", "content": "Hello"}]}
        chunks = [c async for c in kernel.stream(req)]
        assert len(calls) == 2, f"Expected 1 Stage-1 + 1 Stage-2 call, got {len(calls)}"
        s2_serialized = str(calls[1].get("messages") or "")
        assert "If a tool is needed" not in s2_serialized
        out_text = "".join(str(c) for c in chunks)
        assert "Frozen A1" in out_text
        journal = k._agentic_forensic_journal()
        import sqlite3
        con = sqlite3.connect(str(journal.path))
        rows = con.execute("SELECT status, retirement_manifest FROM turns").fetchall()
        con.close()
        assert rows and rows[-1][0] == "memory_failed"
        assert rows[-1][1] is None
    asyncio.run(run())


def test_stage2_nonstream_empty_degrades_without_tool_recovery_notice(monkeypatch, tmp_path):
    async def run():
        k = load(monkeypatch, tmp_path)
        calls = []

        class Backend:
            async def chat(self, **kwargs):
                calls.append(kwargs)
                if len(calls) == 1:
                    return {
                        "choices": [{"index": 0, "message": {"role": "assistant", "content": "Frozen A1", "reasoning_content": "Stage 1 work"}, "finish_reason": "stop"}],
                        "usage": {"prompt_tokens": 10, "completion_tokens": 5},
                    }
                return {
                    "choices": [{"index": 0, "message": {"role": "assistant", "content": "", "reasoning_content": "Stage 2 thought only"}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 3},
                }

        kernel = k.JackQwenKernel(Backend(), k.CFG)
        req = {"model": "jack-kernel", "stream": False, "messages": [{"role": "user", "content": "Hello"}]}
        resp = await kernel.run(req)
        assert len(calls) == 2, f"Expected 1 Stage-1 + 1 Stage-2 call, got {len(calls)}"
        s2_serialized = str(calls[1].get("messages") or "")
        assert "If a tool is needed" not in s2_serialized
        assert "Frozen A1" in str(resp.content or "")
        journal = k._agentic_forensic_journal()
        import sqlite3
        con = sqlite3.connect(str(journal.path))
        rows = con.execute("SELECT status FROM turns").fetchall()
        con.close()
        assert rows and rows[-1][0] == "memory_failed"
    asyncio.run(run())
