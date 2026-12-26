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


def test_native_auto_catalog_does_not_expand_system_prefix(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, reasoning_level="x-high")
    backend = k.OpenAICompatibleBackend(k.CFG)
    tools = [{"type": "function", "function": {
        "name": f"jack_ns_connector_tool_{index:020x}",
        "description": f"Connector capability {index}",
        "parameters": {"type": "object", "properties": {}},
    }} for index in range(227)]
    history = [{"role": "user", "content": "Use the relevant capability."}]

    def build(catalog, choice):
        payload, _ = backend._build_stage_request(
            model="test-model", messages=history, secondary_system="",
            profile=k.STAGES["thesis"], tools=catalog, tool_choice=choice, streamed=False)
        return payload

    try:
        small, large = build(tools[:1], "auto"), build(tools, "auto")
        assert small["messages"] == large["messages"]
        assert large["tools"] == tools and large["tool_choice"] == "auto"
        assert tools[0]["function"]["name"] not in large["messages"][0]["content"]
        # Do not change the synopsis or wire restrictions for explicit selection.
        chosen = tools[-1]["function"]["name"]
        forced = {"type": "function", "function": {"name": chosen}}
        selected = build(tools, forced)
        assert chosen in selected["messages"][0]["content"]
        assert tools[0]["function"]["name"] not in selected["messages"][0]["content"]
        if selected["tool_choice"] == "required":
            assert selected["tools"] == [tools[-1]]  # LM Studio's existing representation
        else:
            assert selected["tool_choice"] == forced and selected["tools"] == tools
    finally:
        asyncio.run(backend.close())


def test_native_discovery_projection_reaches_both_backend_transports(monkeypatch, tmp_path):
    import jack_responses_compat as compat
    k = load(monkeypatch, tmp_path, reasoning_level="x-high")
    backend = k.OpenAICompatibleBackend(k.CFG)
    schema = {"type": "object", "properties": {"query": {"type": "string"}}}
    chat, kinds = compat._chat_body({"tools": [
        {"type": "tool_search", "execution": "client", "parameters": schema}],
        "input": [{"role": "user", "content": "Find the calendar"},
                  {"type": "tool_search_call", "execution": "client", "call_id": "lookup",
                   "arguments": {"query": "calendar"}},
                  {"type": "tool_search_output", "execution": "client", "call_id": "lookup",
                   "status": "completed", "tools": [{"type": "namespace", "name": "calendar",
                       "tools": [{"type": "function", "name": "list", "parameters": schema}]}]}]})
    token = compat._RESPONSE_TOOL_KINDS.set(kinds)
    try:
        bound = compat.bind_tool_catalog(chat["tools"])
        history = copy.deepcopy(chat["messages"])
        alias, _ = compat._generic_namespace_identity("calendar", "list")
        for streamed in (True, False):
            payload, _ = backend._build_stage_request(
                model="test-model", messages=chat["messages"], secondary_system="",
                profile=k.STAGES["thesis"], tools=bound, tool_choice="auto", streamed=streamed)
            result = next(m for m in payload["messages"] if m.get("role") == "tool")
            definition = json.loads(result["content"])["tools"][0]["tools"][0]
            assert definition["jack_callable_name"] == alias and "parameters" not in definition
            assert payload["tools"] == compat.backend_tool_catalog(bound)
            assert chat["messages"] == history
    finally:
        compat._RESPONSE_TOOL_KINDS.reset(token)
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


@pytest.mark.parametrize("streamed", [False, True])
def test_native_harness_effort_reaches_backend_and_does_not_leak(monkeypatch, tmp_path, streamed):
    import httpx
    import jack_responses_compat as compat

    monkeypatch.setenv("JACK_PRESERVE_THINKING", "0")
    k = load(monkeypatch, tmp_path, reasoning_level="native")
    backend = k.KERNEL.backend
    async def resolve_model():
        return "test-model"
    monkeypatch.setattr(backend, "resolve_model", resolve_model)
    wires = []

    async def reply(request):
        if request.url.path.endswith("/chat/completions"):
            body = json.loads(request.content)
            wires.append(body)
            # Model fixture mimics a template that accepts high/low only.
            if body.get("reasoning_effort", "high") not in {"high", "low"}:
                return httpx.Response(400, json={"error": {"message": "Unsupported effort"}})
            if body["stream"]:
                event = {"id": "test", "choices": [{"index": 0, "delta": {"content": "OK"}, "finish_reason": "stop"}]}
                return httpx.Response(200, text="data: " + json.dumps(event) + "\n\ndata: [DONE]\n\n")
            return httpx.Response(200, json={"choices": [{"message": {"role": "assistant", "content": "OK"}, "finish_reason": "stop"}]})
        return httpx.Response(404)

    async def invoke(body):
        if streamed:
            return [part async for part in k.KERNEL.stream(body)]
        return await k.KERNEL.run(body)

    async def run():
        await backend._client.aclose()
        backend._client = httpx.AsyncClient(transport=httpx.MockTransport(reply))
        backend._resolved_model = "test-model"
        backend._model_metadata_checked = True
        try:
            common = {"messages": [{"role": "user", "content": "Return OK"}], "stream": streamed,
                      "temperature": 99, "model": "untrusted-other-model",
                      "chat_template_kwargs": {"enable_thinking": False}, "thinking_budget": 1}
            # Exercise both direct Chat Completions and the Responses lowering.
            response_body, _ = compat._chat_body({"input": "Return OK", "stream": streamed,
                "reasoning": {"effort": "low", "summary": "detailed"}},
                caller_reasoning_effort=k.NATIVE_HARNESS_REASONING)
            await asyncio.gather(invoke({**common, "reasoning_effort": "high"}), invoke(response_body))
            await invoke(common)
            assert len(wires) == 3
            assert {wires[0]["reasoning_effort"], wires[1]["reasoning_effort"]} == {"high", "low"}
            assert "reasoning_effort" not in wires[2]
            for wire in wires:
                assert wire["model"] == "test-model"
                assert wire["temperature"] != 99
                assert "thinking_budget" not in wire
                assert "enable_thinking" not in wire
                assert "enable_thinking" not in wire.get("chat_template_kwargs", {})
                assert "reasoning_effort" not in wire.get("chat_template_kwargs", {})
                assert wire["chat_template_kwargs"]["preserve_thinking"] is False
            assert k._NATIVE_EFFORT.get() is None
        finally:
            await backend.close()

    asyncio.run(run())


def test_native_harness_effort_only_delegates_the_requested_field(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, reasoning_level="native")
    body = {"messages": [{"role": "user", "content": "Task"}]}
    assert k.sanitize_agent_request({**body, "reasoning_effort": "backend-specific-level"})["reasoning_effort"] == "backend-specific-level"
    assert "reasoning_effort" not in k.sanitize_agent_request({**body, "reasoning_effort": None})
    for invalid in ("", [], {"effort": "low"}, 3):
        with pytest.raises(k.HTTPException):
            k.sanitize_agent_request({**body, "reasoning_effort": invalid})
    identity = k._runtime_identity_details()
    assert identity["native_reasoning_control"] == "caller_requested_not_verified"
    assert identity["stage_controls"]["thesis"]["reasoning_effort"] is None

    # Host-owned Coder and existing explicit Native Off/Medium/High/X-High
    # remain protected by the same admission/parameter contract.
    for level in ("off", "medium", "high", "x-high", "Local Agentic (Preserve Thinking)",
                  "inspector", "code-debugging"):
        explicit = load(monkeypatch, tmp_path, profile="balanced", reasoning_level=level)
        assert not explicit.NATIVE_HARNESS_REASONING
        assert "reasoning_effort" not in explicit.sanitize_agent_request({**body, "reasoning_effort": "low"})
