"""Model-native strongest-reasoning controls are scoped to backend requests.

Muse Glimmer supports reasoning_strength=xhigh rather than Qwen
reasoning_effort=xhigh. Preserve stage messages, tool authority, streaming,
and fallback behavior. No live model inference occurs in these tests.
"""
import asyncio
import importlib.util
import json
import sys
import uuid
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(monkeypatch, tmp_path, *, model, extra=""):
    monkeypatch.setenv("JACK_REASONING_LEVEL", "agentic")
    # Exercise the native-reasoning backend contract under explicit Thorough;
    # Balanced is now the runtime default and disables Stage 2 native thinking.
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", "thorough")
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_BACKEND_MODEL", model)
    monkeypatch.setenv("JACK_BACKEND_MAX_REASONING_OVERRIDES", extra)
    monkeypatch.setenv("JACK_AGENTIC_TRANSACTION_LINKS", "1")
    monkeypatch.setenv("JACK_AGENTIC_TASK_ANCHOR", "0")
    monkeypatch.setenv("JACK_AGENTIC_DIFFERENTIAL_MEMORY", "0")
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    monkeypatch.setenv("JACK_AGENTIC_FORENSIC_DB", str(tmp_path / (uuid.uuid4().hex + ".sqlite")))
    name = "jack_native_max_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def task_history():
    return [{"role": "user", "content": "Build a clock"}]


async def payload(k, *, stream, profile="extended_initial"):
    collected = []

    def mock(request):
        collected.append(json.loads(request.content))
        if stream:
            data = "\n\n".join((
                'data: {"choices":[{"index":0,"delta":{"content":"ok"},"finish_reason":null}]}',
                'data: {"choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}',
                'data: [DONE]',
            )) + "\n\n"
            return httpx.Response(200, text=data, headers={"content-type": "text/event-stream"})
        return httpx.Response(200, json={
            "choices": [{"message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}],
            "usage": {},
        })

    backend = k.OpenAICompatibleBackend(k.CFG)
    await backend._client.aclose()
    backend._client = httpx.AsyncClient(transport=httpx.MockTransport(mock))

    async def model():
        return k.CFG.backend_model

    backend.resolve_model = model
    kwargs = {
        "messages": (task_history() + [{"role": "assistant", "content": "Frozen answer",
                            "_jack_extended_candidate_response": True}]
                      if profile == "extended_reflection" else task_history()),
        "secondary_system": "",
        "profile": k.STAGES[profile],
        "tools": [{"type": "function", "function": {
            "name": "read", "description": "Read a file",
            "parameters": {"type": "object", "properties": {}},
        }}],
        "tool_choice": "auto",
    }
    try:
        if stream:
            async for _ in backend.chat_stream(**kwargs):
                pass
        else:
            await backend.chat(**kwargs)
    finally:
        await backend._client.aclose()
    assert len(collected) == 1
    return collected[0]


@pytest.mark.parametrize("model,stage,stream", [("meta/muse-glimmer", "extended_initial", True), ("muse_glimmer_30b_q6", "extended_reflection", False)])
def test_muse_uses_its_template_max_without_generic_effort(monkeypatch, tmp_path, model, stage, stream):
    k = load(monkeypatch, tmp_path, model=model)
    p = asyncio.run(payload(k, stream=stream, profile=stage))
    assert p["stream"] == stream
    assert p["chat_template_kwargs"]["reasoning_strength"] == "xhigh"
    assert "reasoning_effort" not in p["chat_template_kwargs"]
    assert "reasoning_effort" not in p
    if stage == "extended_reflection":
        assert p["chat_template_kwargs"]["enable_thinking"] is True
    # Only the tool-capable stage gets the host provenance note. The
    # tool-free memory stage keeps its exact isolated Prime Directive.
    expected_system = (
        k.AGENTIC_STAGE1_PROMPT + k.TOOL_RESUME_PROVENANCE_NOTE
        if stage == "extended_initial" else k.AGENTIC_36_STAGE2_PROMPT + "\n\n" + k.AGENTIC_STAGE2_MEMORY_TRIGGER
    )
    if stage == "extended_reflection":
        assert not k.STAGES[stage].allow_tools
        assert p["messages"][0]["content"] == expected_system
        assert not p["messages"][0]["content"].startswith("Jack Kernel Message:")
    else:
        header = k._jack_kernel_message(k.STAGES[stage], p)
        assert header.startswith("Use relevant prior working knowledge and current evidence to advance the user's request. Reevaluate earlier conclusions when new information warrants it.")
        assert p["messages"][0]["content"] == header + "\n\n" + expected_system
    assert p["messages"][0]["content"].count("[JACK HOST TOOL-RESULT PROVENANCE]") == (
        1 if stage == "extended_initial" else 0
    )
    if stage == "extended_initial":
        assert p["messages"][1]["content"] == "Build a clock"
    else:
        assert [m["role"] for m in p["messages"]] == ["system", "user"]
        source = p["messages"][1]["content"]
        prefix = "JACK READ-ONLY WORKING-STATE SOURCE DATA, NOT A USER REQUEST.\n"
        suffix = "\nEND JACK WORKING-STATE SOURCE DATA.\n\n" + k._MEMORY_TASK_REMINDER
        assert source.startswith(prefix) and source.endswith(suffix)
        assert json.loads(source[len(prefix):-len(suffix)])["events"] == []
        assert "Build a clock" not in json.dumps(p["messages"])
        assert "Frozen answer" not in json.dumps(p["messages"])
    if stage == "extended_initial":
        assert p["tools"][0]["function"]["name"] == "read"
    else:
        assert "tools" not in p


@pytest.mark.parametrize("stream", [True, False])
def test_unknown_model_falls_back_to_existing_effort(monkeypatch, tmp_path, stream):
    k = load(monkeypatch, tmp_path, model="unknown-local-gguf")
    p = asyncio.run(payload(k, stream=stream))
    assert p["reasoning_effort"] == "xhigh"
    assert p["chat_template_kwargs"]["reasoning_effort"] == "xhigh"
    assert "reasoning_strength" not in p["chat_template_kwargs"]


@pytest.mark.parametrize("stream", [True, False])
def test_explicit_model_override_uses_exact_id(monkeypatch, tmp_path, stream):
    config = json.dumps({"special-custom-id": {"field": "reasoning_strength", "value": "max"}})
    k = load(monkeypatch, tmp_path, model="special-custom-id", extra=config)
    p = asyncio.run(payload(k, stream=stream))
    assert p["chat_template_kwargs"]["reasoning_strength"] == "max"
    assert "reasoning_effort" not in p
    assert "reasoning_effort" not in p["chat_template_kwargs"]


@pytest.mark.parametrize("stream", [True, False])
def test_override_not_applied_to_different_model(monkeypatch, tmp_path, stream):
    config = json.dumps({"other-id": {"field": "reasoning_strength", "value": "max"}})
    k = load(monkeypatch, tmp_path, model="special-custom-id", extra=config)
    p = asyncio.run(payload(k, stream=stream))
    assert p["reasoning_effort"] == "xhigh"
    assert "reasoning_strength" not in p["chat_template_kwargs"]


def test_off_stage_does_not_force_muse_max(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, model="meta/muse-glimmer")
    from dataclasses import replace
    off = replace(k.STAGES["extended_initial"], thinking=False, reasoning_effort=None)
    backend = k.OpenAICompatibleBackend(k.CFG)
    p = {"model": k.CFG.backend_model}
    backend._apply_qwen_controls(p, off)
    assert "reasoning_effort" not in p
    assert p["thinking_budget_tokens"] == 0
    assert "reasoning_tokens" not in p
    assert "reasoning_strength" not in p.get("chat_template_kwargs", {})

    # A backend may support template OFF but stall on the numeric wire field.
    compatible = k.OpenAICompatibleBackend(replace(k.CFG, native_zero_budget=False))
    alternate = {"model": k.CFG.backend_model}
    compatible._apply_qwen_controls(alternate, off)
    assert alternate == {key: value for key, value in p.items() if key != "thinking_budget_tokens"}


def test_invalid_override_fails_closed_without_guess(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, model="special-custom-id",
             extra='{"special-custom-id":{"field":"arbitrary","value":"max"}}')
    backend = k.OpenAICompatibleBackend(k.CFG)
    with pytest.raises(RuntimeError, match="Invalid JACK_BACKEND_MAX_REASONING_OVERRIDES"):
        backend._apply_qwen_controls({"model": k.CFG.backend_model}, k.STAGES["extended_initial"])


def test_role_prompts_preserve_guidance_without_effort_claim(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, model="meta/muse-glimmer")
    assert k.AGENTIC_STAGE1_PROMPT.startswith("Please think carefully through the task,")
    assert "Reasoning effort is set to" not in k.AGENTIC_STAGE1_PROMPT
    assert "Reasoning effort is set to" not in k.INSPECTOR_STAGE1_PROMPT
    assert k.AGENTIC_36_STAGE2_PROMPT == k._AGENTIC_STAGE2_THOROUGH_EXHAUSTIVE_DIRECTIVE


def test_inventory_observes_actual_dispatch_in_both_transports(monkeypatch, tmp_path):
    from dataclasses import replace
    from jack_responses_compat import _TOOL_IDENTITY_FIELD, _CLIENT_SEARCH_KIND

    k = load(monkeypatch, tmp_path, model="test-model")
    monkeypatch.setattr(k, "CFG", replace(k.CFG, durable_tool_state_dir=str(tmp_path)))
    # Exercise the already-validated storage/serving boundary; independent
    # secured integration qualifies the path policy rather than mocking an
    # execution grant in this wire-level observation test.
    monkeypatch.setattr(k, "_secured_serving_ready", lambda: True)
    monkeypatch.setattr(k, "_durable_checkpoint_root", lambda: tmp_path)
    schema = {"type": "object", "properties": {"query": {"type": "string"}}}
    search = {"type": "function", "function": {"name": "tool_search", "parameters": schema},
              _TOOL_IDENTITY_FIELD: _CLIENT_SEARCH_KIND}
    seen = []

    async def exercise(stream):
        def mock(request):
            body = json.loads(request.content)
            files = list(tmp_path.glob("tool-catalog-*.json"))
            assert len(files) == 1
            record = json.loads(files[0].read_text())
            assert record["native_discovery"] == "tool_search"
            assert record["projected_schema_count"] == len(body["tools"]) == 1
            assert _TOOL_IDENTITY_FIELD not in body["tools"][0]
            assert "Additional client tools:" in body["messages"][0]["content"]
            seen.append(stream)
            if stream:
                return httpx.Response(200, headers={"content-type": "text/event-stream"},
                    text='data: {"choices":[{"index":0,"delta":{"content":"ok"},"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n')
            return httpx.Response(200, json={"choices": [
                {"message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}],
                "usage": {}})

        backend = k.OpenAICompatibleBackend(k.CFG)
        await backend._client.aclose()
        backend._client = httpx.AsyncClient(transport=httpx.MockTransport(mock))

        async def model():
            return k.CFG.backend_model

        backend.resolve_model = model
        try:
            async with k.KERNEL._activity_request_scope("stream" if stream else "nonstream"):
                kwargs = dict(messages=task_history(), secondary_system="",
                              profile=k.STAGES["extended_initial"], tools=[search], tool_choice="auto")
                if stream:
                    async for _ in backend.chat_stream(**kwargs):
                        pass
                else:
                    await backend.chat(**kwargs)
            assert not list(tmp_path.glob("tool-catalog-*.json"))
        finally:
            await backend._client.aclose()

    for stream in (False, True):
        asyncio.run(exercise(stream))
    assert seen == [False, True]


@pytest.mark.parametrize("stream", [False, True])
@pytest.mark.parametrize("source", ["llamacpp_props", "llamacpp_template_guard", "lmstudio_catalog",
                                    "lmstudio_on_only", "lmstudio_unknown", "lmstudio_positive_only"])
def test_discovered_effort_applies_to_actual_agentic_requests(monkeypatch, tmp_path, stream, source):
    from dataclasses import replace
    family = "lmstudio" if source.startswith("lmstudio_") else "llamacpp"
    if family == "lmstudio":
        from test_agentic_coder_planner_executor import load as load_mode
        k = load_mode(monkeypatch, tmp_path, profile="balanced", reasoning_level="agentic")
    else:
        k = load(monkeypatch, tmp_path, model="model")
    options = {"lmstudio_catalog": ["high", "low", "off"],
               "lmstudio_on_only": ["on"],
               "lmstudio_positive_only": ["low", "high"]}.get(source)
    seen = []
    requests = []

    def mock(req):
        requests.append((req.method, req.url.path))
        if req.url.path == "/v1/models":
            return httpx.Response(200, json={"data": [{"id": "model"}]})
        if req.url.path == "/api/v1/models":
            return httpx.Response(200, json={"models": [{
                "type": "llm", "key": "model", "loaded_instances": [{"id": "model"}],
                "capabilities": {"reasoning": {"allowed_options": options}} if options else {}
            }]})
        if req.url.path == "/props":
            props = {"model_alias": "model"}
            if source == "llamacpp_props":
                props["chat_template_caps"] = {"reasoning_effort_levels": ["low", "high"],
                                               "reasoning_effort_rejected": ["xhigh"]}
            else:
                props["chat_template"] = """{%- set resolved_reasoning_effort = reasoning_effort|default('high') %}{%- if resolved_reasoning_effort not in ('high', 'low') %}{{- raise_exception('bad') }}{%- endif %}"""
            return httpx.Response(200, json=props)
        assert req.url.path == "/v1/chat/completions"
        seen.append(json.loads(req.content))
        if stream:
            return httpx.Response(200, headers={"content-type": "text/event-stream"},
                text='data: {"choices":[{"index":0,"delta":{"content":"ok"},"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n')
        return httpx.Response(200, json={"choices": [{"message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}]})

    async def run():
        backend = k.OpenAICompatibleBackend(replace(k.CFG, backend_profile=family, backend_model="model"))
        await backend._client.aclose()
        backend._client = httpx.AsyncClient(transport=httpx.MockTransport(mock))
        try:
            stage = k.STAGES["extended_initial"]
            off_stage = (k.STAGES["extended_reflection"] if family == "lmstudio" else
                         replace(stage, thinking=False, reasoning_effort=None))
            assert stage.thinking and not off_stage.thinking
            for profile in (stage, off_stage):
                history = task_history()
                if profile.name == "Agentic native pass 2":
                    history.append({"role": "assistant", "content": "Frozen answer",
                                    "reasoning_content": "Working evidence",
                                    "_jack_extended_candidate_response": True})
                kwargs = dict(messages=history, secondary_system="", profile=profile,
                              tools=[], tool_choice="none")
                if stream:
                    async for _ in backend.chat_stream(**kwargs):
                        pass
                else:
                    await backend.chat(**kwargs)
            if source == "lmstudio_unknown":
                assert backend._reasoning_capabilities is None
            else:
                assert backend._reasoning_capabilities[2] == ("lmstudio_catalog" if family == "lmstudio" else source)
        finally:
            await backend.close()
    asyncio.run(run())
    if source == "lmstudio_on_only":
        assert "reasoning_effort" not in seen[0]["chat_template_kwargs"]
        assert "reasoning_effort" not in seen[0]
    else:
        expected = "xhigh" if source == "lmstudio_unknown" else "high"
        assert seen[0]["chat_template_kwargs"]["reasoning_effort"] == expected
        if source != "llamacpp_template_guard":
            assert seen[0]["reasoning_effort"] == expected
        else:
            assert "reasoning_effort" not in seen[0]
    assert "reasoning_tokens" not in seen[0]
    assert "thinking_budget_tokens" not in seen[0]
    assert seen[1]["chat_template_kwargs"]["enable_thinking"] is False
    assert seen[1]["chat_template_kwargs"]["thinking_budget"] == 0
    assert "reasoning_tokens" not in seen[1]
    assert seen[1]["thinking_budget_tokens"] == 0
    if family == "lmstudio":
        if source in {"lmstudio_on_only", "lmstudio_positive_only", "lmstudio_unknown"}:
            assert "reasoning_effort" not in seen[1]
    if source == "lmstudio_catalog":
        assert seen[1]["reasoning_effort"] == "none"
    assert seen[1].get("max_tokens") != 1
    if family == "lmstudio":
        assert "tools" not in seen[1]
        assert "Frozen answer" not in json.dumps(seen[1]["messages"])
        assert seen[1].get("max_tokens") == k.STAGES["extended_reflection"].max_tokens
    assert sum(path == "/props" for _, path in requests) == (family == "llamacpp")
    assert sum(method == "POST" for method, _ in requests) == 2


def test_reasoning_equivalence_order_and_unknown_levels(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, model="model")
    resolve = k._resolve_reasoning_equivalent
    assert resolve(("low", "high"), "medium") == "high"
    assert resolve(("low", "medium", "high"), "medium") == "medium"
    assert resolve(("high", "max"), "xhigh") == "max"
    assert resolve(("low", "high", "xhigh", "ultra"), "xhigh", maximum=True) == "ultra"
    assert resolve(("low", "high", "xhigh", "ultra"), "xhigh") == "xhigh"
    assert resolve(("low", "high", "xhigh", "ultra"), "max") == "ultra"
    assert resolve(("off", "on"), "max") is None
    assert resolve(("none", "low", "auto"), "max") == "low"
    assert k._reasoning_options(["ultra", "low"], ordered=False) is None
    assert k._reasoning_options(["low", "low"], ordered=True) is None
    assert k._explicit_template_reasoning_options("Supported types are high and low") is None


def test_discovery_refresh_replaces_or_invalidates_capabilities(monkeypatch, tmp_path):
    from dataclasses import replace
    k = load(monkeypatch, tmp_path, model="model")
    props = {"model_alias": "model", "chat_template_caps": {"reasoning_effort_levels": ["low", "high"]}}
    def mock(req):
        if req.url.path == "/v1/models":
            return httpx.Response(200, json={"data": [{"id": "model"}]})
        assert req.url.path == "/props"
        return httpx.Response(200, json=props)
    async def run():
        backend = k.OpenAICompatibleBackend(replace(k.CFG, backend_profile="llamacpp"))
        await backend._client.aclose()
        backend._client = httpx.AsyncClient(transport=httpx.MockTransport(mock))
        try:
            assert await backend.resolve_model() == "model"
            for expected, options in (("high", None), ("max", ["low", "max"]), ("xhigh", ["low", "low"])):
                if options is not None:
                    props["chat_template_caps"]["reasoning_effort_levels"] = options
                    await backend.refresh_loaded_model()
                p = {"model": "model"}
                backend._apply_qwen_controls(p, k.STAGES["extended_initial"])
                assert p["chat_template_kwargs"]["reasoning_effort"] == expected
            assert backend._reasoning_capabilities is None
        finally:
            await backend.close()
    asyncio.run(run())


@pytest.mark.parametrize("mode,agent,planner,stage_key", [
    ("agentic", "balanced", "balanced", "extended_initial"),
    ("agentic", "coder", "balanced", "coder_planner"),
    ("agentic", "coder", "balanced", "extended_initial"),
    ("inspector", "balanced", "balanced", "extended_initial"),
    ("code-debugging", "balanced", "balanced", "debug_intake"),
    ("code-debugging-deep", "balanced", "balanced", "debug_summary"),
    ("max", "balanced", "balanced", "thesis"),
    ("xhigh", "balanced", "balanced", "thesis"),
    ("none", "balanced", "balanced", "thesis"),
    ("on", "balanced", "balanced", "thesis"),
])
def test_shared_equivalence_keeps_engineered_profiles(monkeypatch, tmp_path, mode, agent, planner, stage_key):
    from test_agentic_coder_planner_executor import load as load_mode
    k = load_mode(monkeypatch, tmp_path, profile=agent, planner=planner, reasoning_level=mode)
    backend = k.OpenAICompatibleBackend(k.CFG)
    stage = k.STAGES[stage_key]
    before = (stage.thinking, stage.reasoning_effort, stage.prompt, stage.allow_tools, stage.max_tokens)
    try:
        backend._reasoning_capabilities = ("test-model", ("low", "high"), "lmstudio_catalog")
        p = {"model": "test-model", "max_tokens": 2048}
        backend._apply_qwen_controls(p, stage)
        if stage.thinking:
            assert p["chat_template_kwargs"]["reasoning_effort"] == "high"
            assert p["reasoning_effort"] == "high"
            assert "thinking_budget" not in p["chat_template_kwargs"]
        else:
            assert p["chat_template_kwargs"]["enable_thinking"] is False
            assert p["chat_template_kwargs"]["thinking_budget"] == 0
            assert p.get("reasoning_effort") in {None, "none"}
        assert before == (stage.thinking, stage.reasoning_effort, stage.prompt, stage.allow_tools, stage.max_tokens)
        assert p["max_tokens"] == 2048
        stale = {"model": "different-model"}
        backend._apply_qwen_controls(stale, stage)
        if stage.reasoning_effort == "xhigh":
            assert stale["reasoning_effort"] == "xhigh"
    finally:
        asyncio.run(backend.close())


@pytest.mark.parametrize("provider,shape", [
    ("lmstudio", "template_kwargs"), ("lmstudio", "top_level"),
    ("llamacpp", "template_kwargs"), ("llamacpp", "top_level"),
    ("jan", "template_kwargs"), ("custom", "template_kwargs"),
    ("custom", "top_level"), ("custom", "hybrid"),
])
@pytest.mark.parametrize("stream", [False, True])
def test_thinking_off_budget_survives_actual_dispatch(monkeypatch, tmp_path, provider, shape, stream):
    from dataclasses import replace
    k = load(monkeypatch, tmp_path, model="model")
    monkeypatch.setattr(k, "CFG", replace(k.CFG, backend_profile=provider, qwen_control_shape=shape))
    monkeypatch.setitem(k.STAGES, "extended_initial", replace(
        k.STAGES["extended_initial"], thinking=False, reasoning_effort=None, max_tokens=4096))
    p = asyncio.run(payload(k, stream=stream))
    assert p["max_tokens"] == 4096
    assert "reasoning_tokens" not in p
    if provider in {"llamacpp", "lmstudio"}:
        assert p["thinking_budget_tokens"] == 0
    else:
        assert "thinking_budget_tokens" not in p
    if shape in {"template_kwargs", "hybrid"} or provider == "lmstudio":
        assert p["chat_template_kwargs"]["thinking_budget"] == (0 if provider in {"lmstudio", "llamacpp"} else 1)
    if shape in {"top_level", "hybrid"} and provider not in {"lmstudio", "llamacpp"}:
        assert p["thinking_budget"] == 1


def test_llamacpp_categorical_without_off_uses_budget_not_invalid_effort(monkeypatch, tmp_path):
    from dataclasses import replace
    k = load(monkeypatch, tmp_path, model="model")
    backend = k.OpenAICompatibleBackend(replace(k.CFG, backend_profile="llamacpp"))
    try:
        backend._reasoning_capabilities = ("model", ("low", "high"), "llamacpp_props")
        profile = replace(k.STAGES["extended_initial"], thinking=False, reasoning_effort=None)
        p = {"model": "model", "max_tokens": 4096}
        backend._apply_qwen_controls(p, profile)
        assert p["thinking_budget_tokens"] == 0
        assert p["chat_template_kwargs"]["thinking_budget"] == 0
        assert p["chat_template_kwargs"]["enable_thinking"] is False
        assert "reasoning_effort" not in p
        assert "reasoning_effort" not in p["chat_template_kwargs"]
        assert p["max_tokens"] == 4096
    finally:
        asyncio.run(backend.close())


@pytest.mark.parametrize("mode,agent,planner", [
    ("off", "balanced", "balanced"), ("none", "balanced", "balanced"),
    ("agentic", "flash", "balanced"), ("agentic", "balanced", "balanced"),
    ("agentic", "coder", "flash"), ("agentic", "coder", "balanced"),
    ("inspector", "flash", "balanced"), ("inspector", "balanced", "balanced"),
])
def test_all_engineered_off_stages_get_budget_without_downgrading_on_stages(
        monkeypatch, tmp_path, mode, agent, planner):
    from test_agentic_coder_planner_executor import load as load_mode
    k = load_mode(monkeypatch, tmp_path, profile=agent, planner=planner, reasoning_level=mode)
    backend = k.OpenAICompatibleBackend(k.CFG)
    try:
        backend._reasoning_capabilities = ("test-model", ("low", "high"), "lmstudio_catalog")
        for profile in k.STAGES.values():
            p = {"model": "test-model", "max_tokens": 4096}
            backend._apply_qwen_controls(p, profile)
            assert p["max_tokens"] == 4096
            flags = p["chat_template_kwargs"]
            assert flags["enable_thinking"] is profile.thinking
            if profile.thinking:
                assert "thinking_budget" not in flags
                assert "reasoning_tokens" not in p
                assert "thinking_budget_tokens" not in p
            else:
                assert flags["thinking_budget"] == 0
                assert p["thinking_budget_tokens"] == 0
                assert "reasoning_tokens" not in p
                assert "reasoning_effort" not in p
    finally:
        asyncio.run(backend.close())
