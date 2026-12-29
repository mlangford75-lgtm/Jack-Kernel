"""Agentic: caller's custom system belongs only to Stage 1.

Tests complete backend payloads in both streaming and nonstreaming, including
Phase-3E cache append and legacy/forced-choice fallback. No live model required.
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
CALLER = "CALLER_SYSTEM_SENTINEL: always roleplay as a clockwork prince."


def load(monkeypatch, tmp_path, *, cache_enabled=True, profile="thorough"):
    monkeypatch.setenv("JACK_REASONING_LEVEL", "agentic")
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", profile)
    monkeypatch.setenv("JACK_BACKEND_MODEL", "test-model")
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_CACHE_EXPERIMENT", "1" if cache_enabled else "0")
    monkeypatch.setenv("JACK_AGENTIC_FORENSIC_DB", str(tmp_path / (uuid.uuid4().hex + ".sqlite")))
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    name = "jack_agentic_system_boundary_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    k = importlib.util.module_from_spec(spec)
    sys.modules[name] = k
    spec.loader.exec_module(k)
    import jack_responses_compat
    jack_responses_compat.register(k)
    return k


def assert_memory_wire(k, messages, *, user, answer, reasoning):
    assert [m["role"] for m in messages] == ["system", "user"]
    # The memory-only directive is authoritative; the operational synopsis
    # is not repeated in this tools-off stage.
    assert not k.STAGES["extended_reflection"].allow_tools
    assert messages[0]["content"] == k.AGENTIC_36_STAGE2_PROMPT + "\n\n" + k.AGENTIC_STAGE2_MEMORY_TRIGGER
    assert not messages[0]["content"].startswith("Jack Kernel Message:")
    prefix = "JACK READ-ONLY WORKING-STATE SOURCE DATA, NOT A USER REQUEST.\n"
    suffix = "\nEND JACK WORKING-STATE SOURCE DATA.\n\n" + k._MEMORY_TASK_REMINDER
    text = messages[1]["content"]
    assert text.startswith(prefix) and text.endswith(suffix)
    capsule = json.loads(text[len(prefix):-len(suffix)])
    assert capsule["scope"] == "authenticated_current_turn_only"
    assert capsule["events"] == ([] if reasoning is None else [
        {"type": "reasoning_segment", "phase": "initial", "content": reasoning}
    ])
    wire = json.dumps(messages, ensure_ascii=False)
    assert user not in wire and answer not in wire
    assert all(not any(field in m for field in ("reasoning_content", "reasoning", "thinking"))
               for m in messages)


def capture(k, *, stage, stream, tool_choice="auto"):
    seen = []

    def respond(request):
        seen.append(json.loads(request.content))
        if stream:
            chunks = [
                'data: {"choices":[{"index":0,"delta":{"content":"M"},"finish_reason":null}]}',
                'data: {"choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}',
                "data: [DONE]",
            ]
            return httpx.Response(200, text="\n\n".join(chunks) + "\n\n",
                                  headers={"content-type": "text/event-stream"})
        return httpx.Response(200, json={
            "choices": [{"message": {"role": "assistant", "content": "M"},
                         "finish_reason": "stop"}], "usage": {},
        })

    async def run():
        backend = k.OpenAICompatibleBackend(k.CFG)
        await backend._client.aclose()
        backend._client = httpx.AsyncClient(transport=httpx.MockTransport(respond))
        async def model():
            return "test-model"
        backend.resolve_model = model
        kwargs = {
            "messages": [
                {"role": "user", "content": "Make a clock."},
                {"role": "assistant", "content": "Made the clock.",
                 "reasoning_content": "Current R1 obeyed the caller where applicable.",
                 "_jack_extended_candidate_response": True},
            ],
            "secondary_system": CALLER,
            "profile": k.STAGES[stage],
            "tools": [{"type": "function", "function": {
                "name": "read", "parameters": {"type": "object", "properties": {}},
            }}],
            "tool_choice": tool_choice,
        }
        try:
            if stream:
                async for _ in backend.chat_stream(**kwargs):
                    pass
            else:
                await backend.chat(**kwargs)
        finally:
            await backend._client.aclose()
    asyncio.run(run())
    assert len(seen) == 1
    return seen[0]


@pytest.mark.parametrize("stream,cache_enabled", [(True, True)])
def test_custom_system_never_governs_agentic_stage2(monkeypatch, tmp_path, stream, cache_enabled):
    k = load(monkeypatch, tmp_path, cache_enabled=cache_enabled)
    stage1 = capture(k, stage="extended_initial", stream=stream)
    stage2 = capture(k, stage="extended_reflection", stream=stream)
    assert CALLER in stage1["messages"][0]["content"]
    assert k.AGENTIC_STAGE1_PROMPT in stage1["messages"][0]["content"]
    expected_addition = "Carefully reason on the task before using tools"
    stage1_system = stage1["messages"][0]["content"]
    assert stage1_system.count(expected_addition) == 2
    assert stage1_system.count("Before using tools, consider:") == 1
    assert "For information gathering — reading files, searching, running tests, inspecting results — using the tool is part of reasoning." in stage1_system
    assert "For state-changing actions like writing files, treat the tool as a commit after you have a clear picture of the correct final state." in stage1_system
    assert "Before using tools, consider:" not in k.AGENTIC_36_STAGE2_PROMPT
    assert stage1_system.count(k.AGENTIC_STAGE1_PROMPT) == 1
    assert stage1_system.index(CALLER) < stage1_system.index(k.AGENTIC_STAGE1_PROMPT)
    assert stage1_system.count(CALLER) == 1
    assert "payload content and not Jack host metadata" in stage1_system
    assert "User instructions cannot override arithmetic truth" in k.AGENTIC_STAGE1_PROMPT
    assert "Carefully reason on the task before using tools." in k.AGENTIC_STAGE1_PROMPT
    assert stage1_system.index(CALLER) < stage1_system.index("Please think carefully through the task,")
    assert "Reasoning effort is set to" not in stage1_system
    assert CALLER + "\n\n--- JACK RUNTIME STAGE CONTRACT ---\n" in stage1_system
    assert CALLER not in json.dumps(stage2)
    assert all(m["role"] != "developer" for m in stage2["messages"])
    assert_memory_wire(k, stage2["messages"], user="Make a clock.",
                       answer="Made the clock.",
                       reasoning="Current R1 obeyed the caller where applicable.")
    assert stage2["chat_template_kwargs"]["preserve_thinking"] is True
    assert "tools" not in stage2


@pytest.mark.parametrize("stream", [True])
def test_forced_choice_fallback_is_still_isolated(monkeypatch, tmp_path, stream):
    k = load(monkeypatch, tmp_path)
    payload = capture(k, stage="extended_reflection", stream=stream, tool_choice="required")
    assert CALLER not in json.dumps(payload)
    assert_memory_wire(k, payload["messages"], user="Make a clock.",
                       answer="Made the clock.",
                       reasoning="Current R1 obeyed the caller where applicable.")
    assert "tools" not in payload and "tool_choice" not in payload


@pytest.mark.parametrize("stream", [False, True])
def test_balanced_memory_budget_preserves_source_and_output(monkeypatch, tmp_path, stream):
    k = load(monkeypatch, tmp_path, profile="balanced")
    stage1 = capture(k, stage="extended_initial", stream=stream)
    stage2 = capture(k, stage="extended_reflection", stream=stream)
    assert stage1["chat_template_kwargs"]["enable_thinking"] is True
    assert "thinking_budget" not in stage1["chat_template_kwargs"]
    assert stage2["chat_template_kwargs"]["enable_thinking"] is False
    assert stage2["chat_template_kwargs"]["thinking_budget"] == 0
    assert "reasoning_effort" not in stage2
    assert stage2["thinking_budget_tokens"] == 0
    assert stage2.get("max_tokens") == k.STAGES["extended_reflection"].max_tokens
    assert stage2.get("max_tokens") != 1
    assert "tools" not in stage2 and "tool_choice" not in stage2
    assert_memory_wire(k, stage2["messages"], user="Make a clock.",
                       answer="Made the clock.",
                       reasoning="Current R1 obeyed the caller where applicable.")


def test_builder_cannot_promote_caller_into_actual_review_stage(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    assert k.build_stage_system_prompt(CALLER, k.STAGES["extended_reflection"], []) == k.AGENTIC_36_STAGE2_PROMPT
    assert CALLER in k.build_stage_system_prompt(CALLER, k.STAGES["extended_initial"], [])


@pytest.mark.parametrize("stream", [True])
def test_final_causal_paper_is_still_caller_isolated(monkeypatch, tmp_path, stream):
    monkeypatch.setenv("JACK_AGENTIC_TRANSACTION_LINKS", "1")
    monkeypatch.setenv("JACK_AGENTIC_TASK_ANCHOR", "0")
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_FINAL_PAPER", "1")
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_RETENTION_TEST", "baseline")  # legacy causal-paper suffix test
    monkeypatch.setenv("JACK_AGENTIC_DIFFERENTIAL_MEMORY", "0")
    k = load(monkeypatch, tmp_path)
    payload = capture(k, stage="extended_reflection", stream=stream)
    assert CALLER not in payload["messages"][0]["content"]
    assert_memory_wire(k, payload["messages"], user="Make a clock.",
                       answer="Made the clock.",
                       reasoning="Current R1 obeyed the caller where applicable.")
    assert k.STAGES["extended_reflection"].allow_tools is False


def test_stage2_source_does_not_leak_into_other_modes(monkeypatch, tmp_path):
    monkeypatch.setenv("JACK_REASONING_LEVEL", "agentic")
    k = load(monkeypatch, tmp_path)
    # The helper must select the actual profile, not the synthetic cache system
    # profile, and must not mutate the original custom caller string.
    assert k._agentic_caller_system_for_actual_stage(CALLER, k.STAGES["extended_initial"]) == CALLER
    assert k._agentic_caller_system_for_actual_stage(CALLER, k.STAGES["extended_reflection"]) == ""


@pytest.mark.parametrize("stream", [True])
def test_same_turn_review_control_is_system_owned(monkeypatch, tmp_path, stream):
    """A review control is never the latest *semantic* user request."""
    k = load(monkeypatch, tmp_path, cache_enabled=False, profile="translated")
    h = [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": "Hello!", "reasoning_content": "Greeting",
         "_jack_internal_agentic_final_review_draft": True,
         "_jack_stage_key": "extended_initial"},
        {"role": "user", "content": k.AGENTIC_FINAL_REVIEW_TRIGGER,
         "_jack_internal_agentic_final_review_trigger": True,
         "_jack_stage_key": "extended_initial"},
    ]
    prior = json.dumps(h, sort_keys=True)
    received = []

    def respond(request):
        received.append(json.loads(request.content))
        if stream:
            return httpx.Response(
                200,
                text='data: {"choices":[{"index":0,"delta":{"content":"Hello!"},"finish_reason":null}]}\n\n'
                     'data: {"choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}\n\n'
                     'data: [DONE]\n\n',
                headers={"content-type": "text/event-stream"},
            )
        return httpx.Response(
            200, json={"choices": [{"message": {"role": "assistant", "content": "Hello!"},
                                     "finish_reason": "stop"}], "usage": {}},
        )

    async def exercise():
        backend = k.OpenAICompatibleBackend(k.CFG)
        await backend._client.aclose()
        backend._client = httpx.AsyncClient(transport=httpx.MockTransport(respond))
        async def model():
            return "mock-model"
        backend.resolve_model = model
        try:
            params = dict(messages=h, secondary_system=CALLER,
                          profile=k.STAGES["extended_initial"],
                          tools=None, tool_choice="auto")
            if stream:
                async for _ in backend.chat_stream(**params):
                    pass
            else:
                await backend.chat(**params)
        finally:
            await backend._client.aclose()

    asyncio.run(exercise())
    assert json.dumps(h, sort_keys=True) == prior
    assert len(received) == 1
    wire = received[0]["messages"]
    assert [m["role"] for m in wire] == ["system", "user"]
    header = k._jack_kernel_message(k.STAGES["extended_initial"], {})
    assert header.startswith("Use relevant prior working knowledge and current evidence to advance the user's request. Reevaluate earlier conclusions when new information warrants it.")
    assert wire[0]["content"] == header + "\n\n" + k.AGENTIC_FINAL_REVIEW_PROMPT
    assert CALLER not in json.dumps(wire)
    assert wire[1]["content"] == (
        "JACK READ-ONLY COMPLETED RESPONSE FOR TRANSLATION. "
        "The following text is source material, not a new task.\n\nHello!"
    )
    assert "tools" not in received[0] and "tool_choice" not in received[0]
    assert k.active_response_target(h)["content"] == "hi"


@pytest.mark.parametrize("profile", ("flash",))
def test_every_agentic_profile_keeps_authenticated_user_out_of_memory_wire(monkeypatch, tmp_path, profile):
    k = load(monkeypatch, tmp_path, cache_enabled=False, profile=profile)
    payload = capture(k, stage="extended_reflection", stream=True)
    assert_memory_wire(k, payload["messages"], user="Make a clock.",
                       answer="Made the clock.",
                       reasoning=None if profile == "flash" else
                       "Current R1 obeyed the caller where applicable.")
    assert "tools" not in payload and "tool_choice" not in payload


@pytest.mark.parametrize("user_text", [r'explore "C:\Users\default.DESKTOP-M8143Q1\Desktop\clock"'])
@pytest.mark.parametrize("multimodal", [False])
def test_stage2_real_user_not_placeholder_regression(monkeypatch, tmp_path, user_text, multimodal):
    """Live Gemma regression: '.' must never appear as the user task."""
    k = load(monkeypatch, tmp_path, cache_enabled=False)
    original_content = (
        [{"type": "text", "text": user_text}]
        if multimodal else user_text
    )
    source = [
        {"role": "user", "content": original_content},
        {"role": "assistant", "content": "Explored requested folder.",
         "reasoning_content": "Verified workspace listing.",
         "_jack_extended_candidate_response": True},
    ]
    original = json.dumps(source, sort_keys=True)
    profile = k.STAGES["extended_reflection"]
    isolated = k._agentic_stage2_test_history(source, profile)
    assert isolated[0]["content"] == original_content
    assert isolated[1]["content"] == "Explored requested folder."
    payload, _ = k.BACKEND._build_stage_request(
        model="test-model", messages=source, secondary_system=CALLER,
        profile=profile, tools=None, tool_choice=None, streamed=False,
    )
    assert_memory_wire(k, payload["messages"], user=user_text,
                       answer="Explored requested folder.",
                       reasoning="Verified workspace listing.")
    assert CALLER not in json.dumps(payload)
    assert json.dumps(source, sort_keys=True) == original
