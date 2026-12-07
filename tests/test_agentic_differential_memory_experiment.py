"""Retired Agentic memory flags cannot change the current isolated Stage-2 payload."""
import asyncio
import importlib.util
import json
import sys
import uuid
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(monkeypatch, tmp_path, *, differential=False, final_paper=False):
    monkeypatch.setenv("JACK_REASONING_LEVEL", "agentic")
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", "balanced")
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_BACKEND_MODEL", "test-model")
    monkeypatch.setenv("JACK_AGENTIC_TRANSACTION_LINKS", "1")
    monkeypatch.setenv("JACK_AGENTIC_TASK_ANCHOR", "0")
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_CACHE_EXPERIMENT", "1")
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_FINAL_PAPER", "1" if final_paper else "0")
    monkeypatch.setenv("JACK_AGENTIC_DIFFERENTIAL_MEMORY", "1" if differential else "0")
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_RETENTION_TEST", "baseline")
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    monkeypatch.setenv("JACK_AGENTIC_FORENSIC_DB", str(tmp_path / (uuid.uuid4().hex + ".sqlite")))
    name = "jack_differential_retired_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    k = importlib.util.module_from_spec(spec)
    sys.modules[name] = k
    spec.loader.exec_module(k)
    return k


def history():
    return [
        {"role": "user", "content": "Prior work"},
        {"role": "assistant", "content": "Prior memory"},
        {"role": "user", "content": "Make the clock gold."},
        {"role": "assistant", "content": "Edited clock.html; rendering unverified.",
         "reasoning_content": "Used gold CSS; visual check unavailable.",
         "_jack_extended_candidate_response": True},
    ]


async def capture(k, stream):
    seen = []

    def reply(request):
        seen.append(json.loads(request.content))
        if stream:
            return httpx.Response(200, text='data: {"choices":[{"index":0,"delta":{"content":"Memory"},"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n',
                                  headers={"content-type": "text/event-stream"})
        return httpx.Response(200, json={"choices": [{"message": {"content": "Memory"}, "finish_reason": "stop"}], "usage": {}})

    backend = k.OpenAICompatibleBackend(k.CFG)
    await backend._client.aclose()
    backend._client = httpx.AsyncClient(transport=httpx.MockTransport(reply))
    async def model():
        return "test-model"
    backend.resolve_model = model
    try:
        args = dict(messages=history(), secondary_system="", profile=k.STAGES["extended_reflection"],
                    tools=[{"type": "function", "function": {"name": "write", "parameters": {"type": "object"}}}],
                    tool_choice="auto")
        if stream:
            async for _ in backend.chat_stream(**args):
                pass
        else:
            await backend.chat(**args)
    finally:
        await backend._client.aclose()
    assert len(seen) == 1
    return seen[0]


@pytest.mark.parametrize("stream", [False, True])
def test_retired_memory_flags_cannot_change_isolated_stage2(monkeypatch, tmp_path, stream):
    control = load(monkeypatch, tmp_path, differential=False)
    a = asyncio.run(capture(control, stream))
    for differential, final_paper in ((True, False), (False, True)):
        alternate = load(monkeypatch, tmp_path, differential=differential, final_paper=final_paper)
        assert asyncio.run(capture(alternate, stream)) == a
        assert alternate._stage_continuation(alternate.STAGES["extended_reflection"]) == alternate.AGENTIC_36_STAGE2_PROMPT
    messages = a["messages"]
    assert [m["role"] for m in messages] == ["system", "user"]
    assert messages[0]["content"] == control.AGENTIC_36_STAGE2_PROMPT + "\n\n" + control.AGENTIC_STAGE2_MEMORY_TRIGGER
    prefix = "JACK READ-ONLY WORKING-STATE SOURCE DATA, NOT A USER REQUEST.\n"
    suffix = "\nEND JACK WORKING-STATE SOURCE DATA."
    content = messages[1]["content"]
    assert content.startswith(prefix) and content.endswith(suffix)
    assert json.loads(content[len(prefix):-len(suffix)])["events"] == [
        {"type": "reasoning_segment", "phase": "initial", "content": "Used gold CSS; visual check unavailable."}
    ]
    for forbidden in ("Make the clock gold.", "Edited clock.html; rendering unverified.", "Prior memory"):
        assert forbidden not in json.dumps(messages)
    assert "tools" not in a and "tool_choice" not in a
