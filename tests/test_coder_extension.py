"""Experimental bounded Coder Extension and preserved tool evidence."""
import asyncio
import copy
import json

import pytest

from test_agentic_coder_planner_executor import load, response


def result(text, *, reason="stop", reasoning="R1", calls=None):
    message = {"role": "assistant", "content": text, "reasoning_content": reasoning}
    if calls is not None:
        message["tool_calls"] = calls
    return {"choices": [{"message": message, "finish_reason": reason}],
            "usage": {"prompt_tokens": 20, "completion_tokens": 5, "total_tokens": 25}}


class ScriptedBackend:
    def __init__(self, k, steps):
        self.k = k
        self.steps = list(steps)
        self.seen = []
        self.projector = k.OpenAICompatibleBackend(k.CFG)

    async def chat(self, *, messages, secondary_system, profile, tools=None, tool_choice=None):
        wire, _ = self.projector._build_stage_request(
            model="test-model", messages=messages, secondary_system=secondary_system,
            profile=profile, tools=tools, tool_choice=tool_choice, streamed=False)
        self.seen.append((profile.name, copy.deepcopy(messages), wire))
        stage, reply = self.steps.pop(0)
        assert stage == profile.name
        return copy.deepcopy(reply)

    async def chat_stream(self, **kwargs):
        data = await self.chat(**kwargs)
        choice = data["choices"][0]
        message = choice["message"]
        delta = {"content": message.get("content", ""),
                 "reasoning_content": message.get("reasoning_content", "")}
        if message.get("tool_calls"):
            delta["tool_calls"] = [dict(c, index=i) for i, c in enumerate(message["tool_calls"])]
        yield {"choices": [{"index": 0, "delta": delta, "finish_reason": None}]}
        yield {"choices": [{"index": 0, "delta": {}, "finish_reason": choice["finish_reason"]}],
               "usage": data["usage"]}


async def dispatch(kernel, messages, streamed, tools=None):
    body = {"messages": messages, "stream": streamed}
    if tools is not None:
        body.update(tools=tools, tool_choice="auto")
    if not streamed:
        reply = await kernel.run(body)
        return reply.finish_reason, reply.content or "", reply.tool_calls or []
    chunks = [b.decode() async for b in kernel.stream(body)]
    finish = None
    content = []
    calls = []
    for chunk in chunks:
        for line in chunk.splitlines():
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            for choice in json.loads(line[6:]).get("choices", []):
                finish = choice.get("finish_reason") or finish
                delta = choice.get("delta") or {}
                content.append(delta.get("content") or "")
                calls.extend(delta.get("tool_calls") or [])
    return finish, "".join(content), calls


PLANNER = "Agentic Coder Planner"
CODER = "Agentic native pass 1"
MEMORY = "Agentic native pass 2"


@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("enabled,second_exhausted", [(False, False), (True, False), (True, True)])
def test_extension_exactly_once(monkeypatch, tmp_path, streamed, enabled, second_exhausted):
    monkeypatch.setenv("JACK_CODER_EXTENSION", "1" if enabled else "0")
    k = load(monkeypatch, tmp_path, planner="balanced")
    monkeypatch.setattr(k, "_config_dir", lambda: tmp_path)
    steps = [(PLANNER, result("Original plan")),
             (CODER, result("Partial result", reason="length", reasoning="OLD_COGNITION"))]
    if enabled:
        steps.extend([(PLANNER, result("Updated plan")),
                      (CODER, result("Continued result", reason="length" if second_exhausted else "stop"))])
        if not second_exhausted:
            steps.append((MEMORY, result("Durable working knowledge")))
    backend = ScriptedBackend(k, steps)
    kernel = k.JackQwenKernel(backend, k.CFG)
    monkeypatch.setattr(k, "KERNEL", kernel)
    user = {"role": "user", "content": "Original task"}
    async def exercise():
        try:
            finish, content, calls = await dispatch(kernel, [user], streamed)
            assert not calls
            assert not backend.steps
            if not enabled or second_exhausted:
                assert finish == "length" and k.MAX_OUTPUT in content
            else:
                assert finish == "stop" and "Continued result" in content
            if enabled:
                planner = backend.seen[2]
                executor = backend.seen[3]
                assert "Original task" in json.dumps(planner[2]["messages"])
                assert k._CODER_EXTENSION_NOTICE in json.dumps(planner[2]["messages"])
                assert "OLD_COGNITION" not in json.dumps(planner[2]["messages"])
                assert k._CODER_EXTENSION_PLAN_TASK in json.dumps(planner[2]["messages"])
                assert "Updated plan" in json.dumps(executor[2]["messages"])
                assert "Original plan" not in json.dumps(executor[2]["messages"])
                assert k._coder_extension_boundary(executor[1]) is not None
                assert sum(m.get("_jack_coder_plan") is True for m in executor[1]) == 2
                assert backend.seen[0][1][0]["_jack_agentic_turn_id"] == executor[1][0]["_jack_agentic_turn_id"]
            assert user == {"role": "user", "content": "Original task"}
        finally:
            await backend.projector.close()
    asyncio.run(exercise())


@pytest.mark.parametrize("streamed", [False, True])
def test_extension_retains_tool_results_through_new_architect_resume(monkeypatch, tmp_path, streamed):
    monkeypatch.setenv("JACK_CODER_EXTENSION", "1")
    k = load(monkeypatch, tmp_path, planner="balanced")
    monkeypatch.setattr(k, "_config_dir", lambda: tmp_path)
    def call(ident, path):
        return {"id": ident, "type": "function",
                "function": {"name": "read", "arguments": json.dumps({"path": path})}}
    old_call = call("prior-coder-read", "previous.txt")
    new_call = call("extension-architect-read", "current.txt")
    steps = [(PLANNER, result("First plan")),
             (CODER, result("", reason="tool_calls", reasoning="OLD_EXECUTOR_R1", calls=[old_call])),
             (CODER, result("Partial work", reason="length")),
             (PLANNER, result("", reason="tool_calls", calls=[new_call])),
             (PLANNER, result("Revised plan")),
             (CODER, result("Finished after extension")),
             (MEMORY, result("Working knowledge"))]
    backend = ScriptedBackend(k, steps)
    kernel = k.JackQwenKernel(backend, k.CFG)
    monkeypatch.setattr(k, "KERNEL", kernel)
    user = {"role": "user", "content": "Review both files"}
    tools = [{"type": "function", "function": {"name": "read", "parameters": {
        "type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}}]
    prior_result = {"role": "tool", "tool_call_id": old_call["id"], "content": "EXACT_PRIOR_RESULT"}
    new_result = {"role": "tool", "tool_call_id": new_call["id"], "content": "EXACT_NEW_RESULT"}
    async def exercise():
        try:
            finish, _, calls = await dispatch(kernel, [user], streamed, tools)
            assert finish == "tool_calls" and calls[0]["id"] == old_call["id"]
            finish, _, calls = await dispatch(kernel, [user, prior_result], streamed, tools)
            assert finish == "tool_calls" and calls[0]["id"] == new_call["id"]
            assert old_call["id"] not in kernel._pending_tool_resumes
            successor = kernel._pending_tool_resumes[new_call["id"]]
            assert k._coder_extension_boundary(successor.history) is not None
            assert any(m.get("content") == "EXACT_PRIOR_RESULT" for m in successor.history)
            finish, content, calls = await dispatch(kernel, [
                user, {"role": "assistant", "tool_calls": [old_call]}, prior_result,
                {"role": "assistant", "tool_calls": [new_call]}, new_result,
            ], streamed, tools)
            assert finish == "stop" and "Finished after extension" in content and not calls
            assert not backend.steps
            for stage, history, payload in backend.seen[3:6]:
                wire = json.dumps(payload["messages"])
                assert "EXACT_PRIOR_RESULT" in wire
                assert "OLD_EXECUTOR_R1" not in wire
                assert not any(m.get("role") == "tool" and m.get("tool_call_id") == old_call["id"]
                               for m in payload["messages"])
                assert any(m.get("content") == "EXACT_PRIOR_RESULT" for m in history)
            assert "EXACT_NEW_RESULT" in json.dumps(backend.seen[5][2]["messages"])
        finally:
            await backend.projector.close()
    asyncio.run(exercise())


def test_extension_not_admitted_for_other_terminal_or_replayed_marker(monkeypatch, tmp_path):
    monkeypatch.setenv("JACK_CODER_EXTENSION", "1")
    k = load(monkeypatch, tmp_path)
    monkeypatch.setattr(k, "_config_dir", lambda: tmp_path)
    history = [{"role": "user", "content": "Task"}]
    k._agentic_begin_turn(history, fresh=True)
    k._coder_append_plan(history, response("Plan"))
    kernel = k.KERNEL
    async def exercise():
        assert not await kernel._begin_coder_extension(history, k.GenerationBudgetExceeded(
            "admission", message=k.COMPACTION_REQUIRED, stage_key="extended_initial"))
        assert not await kernel._begin_coder_extension(history, k.GenerationBudgetExceeded(
            "output", stage_key="extended_reflection"))
        assert await kernel._begin_coder_extension(history, k.GenerationBudgetExceeded(
            "output", stage_key="extended_initial", partial_content="Incomplete output"))
        assert not await kernel._begin_coder_extension(history, k.GenerationBudgetExceeded(
            "output", stage_key="extended_initial"))
        assert not k._coder_has_plan(history)
        assert k._coder_extension_cycle_history(history) == [history[0]]
        k._coder_append_plan(history, response("Updated plan"))
        assert k._coder_has_plan(history)
        assert not await kernel._begin_coder_extension(history, k.GenerationBudgetExceeded(
            "output", stage_key="extended_initial"))
    asyncio.run(exercise())


@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("limit,final_exhausted", [(2, False), (3, False), (3, True)])
def test_multiple_extensions_roll_only_previous_cycle(monkeypatch, tmp_path, streamed, limit, final_exhausted):
    monkeypatch.setenv("JACK_CODER_EXTENSION", str(limit))
    k = load(monkeypatch, tmp_path, planner="balanced")
    monkeypatch.setattr(k, "_config_dir", lambda: tmp_path)
    calls = [{"id": f"cycle-read-{i}", "type": "function",
              "function": {"name": "read", "arguments": json.dumps({"path": f"cycle-{i}.txt"})}}
             for i in range(limit + 1)]
    steps = []
    for i, call in enumerate(calls):
        steps.extend([
            (PLANNER, result(f"PLAN_CYCLE_{i}")),
            (CODER, result("", reason="tool_calls", calls=[call], reasoning=f"REASONING_CYCLE_{i}")),
            (CODER, result(f"OUTPUT_CYCLE_{i}", reason="length" if i < limit or final_exhausted else "stop")),
        ])
    if not final_exhausted:
        steps.append((MEMORY, result("Working knowledge")))
    backend = ScriptedBackend(k, steps)
    kernel = k.JackQwenKernel(backend, k.CFG)
    monkeypatch.setattr(k, "KERNEL", kernel)
    user = {"role": "user", "content": "Original task across cycles"}
    tools = [{"type": "function", "function": {"name": "read", "parameters": {
        "type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}}]
    async def exercise():
        try:
            transcript = [user]
            finish, _, proposed = await dispatch(kernel, transcript, streamed, tools)
            for i, call in enumerate(calls):
                assert finish == "tool_calls" and proposed[0]["id"] == call["id"]
                state = kernel._pending_tool_resumes[call["id"]]
                assert len(k._coder_extension_boundaries(state.history)) == i
                assert state.history[0]["_jack_agentic_turn_id"] == backend.seen[0][1][0]["_jack_agentic_turn_id"]
                for j in range(i):
                    assert any(m.get("content") == f"RESULT_CYCLE_{j}" for m in state.history)
                if i:
                    for stage, _, payload in backend.seen[3*i:3*i+2]:
                        wire = json.dumps(payload["messages"])
                        assert f"RESULT_CYCLE_{i-1}" in wire
                        for j in range(i-1):
                            assert f"RESULT_CYCLE_{j}" not in wire
                        for j in range(i):
                            assert f"REASONING_CYCLE_{j}" not in wire
                            assert f"PLAN_CYCLE_{j}" not in wire
                transcript.extend([{"role": "assistant", "tool_calls": [call]},
                    {"role": "tool", "tool_call_id": call["id"], "content": f"RESULT_CYCLE_{i}"}])
                finish, content, proposed = await dispatch(kernel, transcript, streamed, tools)
                assert call["id"] not in kernel._pending_tool_resumes
            assert not proposed and not backend.steps
            if final_exhausted:
                assert finish == "length" and k.MAX_OUTPUT in content
            else:
                assert finish == "stop" and f"OUTPUT_CYCLE_{limit}" in content
            assert sum(s == PLANNER for s, _, _ in backend.seen) == limit + 1
            assert sum(s == MEMORY for s, _, _ in backend.seen) == (0 if final_exhausted else 1)
        finally:
            await backend.projector.close()
    asyncio.run(exercise())
