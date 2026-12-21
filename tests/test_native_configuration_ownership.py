"""Native owns inference settings; the harness owns ordinary task behavior."""
import asyncio
import copy
import json

import pytest

from test_agentic_coder_planner_executor import load


@pytest.mark.parametrize("effort", ["off", "medium", "high", "x-high"])
@pytest.mark.parametrize("streamed", [False, True])
def test_native_wire_ownership(monkeypatch, tmp_path, effort, streamed):
    monkeypatch.setenv("JACK_PRESERVE_THINKING", "0")
    k = load(monkeypatch, tmp_path, reasoning_level=effort)
    backend = k.OpenAICompatibleBackend(k.CFG)
    system = "  Caller system contract.  "
    history = [{"role": "user", "content": "User task"},
               {"role": "assistant", "content": "Partial answer"}]
    original = copy.deepcopy(history)
    tools = [{"type": "function", "function": {
        "name": "read", "description": "Caller-defined read semantics",
        "parameters": {"type": "object", "properties": {}},
    }}]
    token = k._NATIVE_STOP.set(["END"])
    try:
        payload, _ = backend._build_stage_request(
            model="test-model", messages=history, secondary_system=system,
            profile=k.STAGES["thesis"], tools=tools, tool_choice="auto", streamed=streamed)
        prompt = payload["messages"][0]["content"]
        assert system in prompt
        assert k.TOOL_RESUME_PROVENANCE_NOTE in prompt
        assert "Jack Kernel Message:" not in prompt
        assert "Role:" not in prompt
        assert "read — Read files" not in prompt
        assert payload["messages"][1:] == history
        assert history == original
        assert payload["tools"] == tools
        assert payload["tool_choice"] == "auto"
        assert payload["stop"] == ["END"]
        assert payload["stream"] is streamed
        expected = k.QWEN_NONTHINKING_SAMPLING if effort == "off" else k.QWEN_THINKING_SAMPLING
        assert all(payload[key] == value for key, value in expected.items())
        assert payload["chat_template_kwargs"]["enable_thinking"] is (effort != "off")
        assert payload["chat_template_kwargs"]["preserve_thinking"] is False
        assert payload["reasoning_effort"] == {"off": "none", "x-high": "xhigh"}.get(effort, effort)
    finally:
        k._NATIVE_STOP.reset(token)
        asyncio.run(backend.close())


def test_configured_native_sampling_and_agent_boundary(monkeypatch, tmp_path):
    monkeypatch.setenv("JACK_THINKING_TEMPERATURE", "0.42")
    k = load(monkeypatch, tmp_path, reasoning_level="x-high")
    backend = k.OpenAICompatibleBackend(k.CFG)
    try:
        sampler = backend._sampling_for_profile(k.STAGES["thesis"])
        assert sampler["temperature"] == 0.42
        body = {"messages": [{"role": "user", "content": "Task"}],
                "temperature": 0.99, "reasoning_effort": "none", "model": "other",
                "stop": ["done"], "parallel_tool_calls": False}
        sanitized = k.sanitize_agent_request(body)
        assert sanitized["stop"] == ["done"]
        assert sanitized["parallel_tool_calls"] is False
        assert not ({"temperature", "reasoning_effort", "model"} & set(sanitized))
        for bad in ("", [], [1], {"bad": True}):
            with pytest.raises(k.HTTPException):
                k.sanitize_agent_request({**body, "stop": bad})
        records = [{"role": "system", "content": "  First  "},
                   {"role": "developer", "content": "Second"}]
        folded = k.merged_secondary_system_prompt(records)
        assert folded.startswith("  First  ")
        assert json.dumps(records[1:], ensure_ascii=False, separators=(",", ":")) in folded
        assert "Historical context does not supersede" not in folded
    finally:
        asyncio.run(backend.close())


def test_specialized_agent_remains_unchanged(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, profile="coder", planner="balanced")
    backend = k.OpenAICompatibleBackend(k.CFG)
    try:
        profile = k.STAGES["extended_initial"]
        assert "temperature" in backend._sampling_for_profile(profile)
        assert k._jack_kernel_message(profile, {}).startswith("Evaluate the architectural plan against the user's request. Implement evaluated work and correct deficiencies in the plan. Verify that the result satisfies the user's requirements.")
        assert k._stage_requires_user_continuation(profile)
        assert "stop" not in k.sanitize_agent_request({
            "messages": [{"role": "user", "content": "Task"}], "stop": "END"})
    finally:
        asyncio.run(backend.close())
