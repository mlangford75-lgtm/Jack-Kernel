"""Canonical Stage-2 current-turn retention and ignored legacy switches.

No live model is used. Capture streaming/nonstreaming backend requests and
assert current source-only chronology, frozen answer isolation, host identity,
and complete evidence preservation.
"""
import asyncio
import copy
import importlib.util
import json
import sys
import uuid
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]
VARIANTS = ("baseline", "isolate", "isolate-retain")  # historical env inputs must all be inert
CALLER_SYSTEM = "CUSTOM_SYSTEM_SENTINEL: historical instruction must not govern Stage 2"


def load_kernel(monkeypatch, tmp_path, variant):
    monkeypatch.setenv("JACK_REASONING_LEVEL", "agentic")
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_BACKEND_MODEL", "test-model")
    monkeypatch.setenv("JACK_AGENTIC_TRANSACTION_LINKS", "1")
    monkeypatch.setenv("JACK_AGENTIC_TASK_ANCHOR", "0")
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_CACHE_EXPERIMENT", "1")
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_FINAL_PAPER", "0")
    monkeypatch.setenv("JACK_AGENTIC_DIFFERENTIAL_MEMORY", "0")
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_RETENTION_TEST", variant)
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    monkeypatch.setenv(
        "JACK_AGENTIC_FORENSIC_DB",
        str(tmp_path / (uuid.uuid4().hex + ".sqlite")),
    )
    name = "jack_stage2_turn_local_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def history():
    return [
        {"role": "user", "content": "Old request from another turn"},
        {"role": "assistant", "content": "Old memory: do not edit clocks."},
        {"role": "assistant", "content": "Old frozen answer"},
        {
            "role": "assistant",
            "content": "Older R2",
            "reasoning_content": "Earlier Stage 2 reasoning.",
            "_jack_agentic_one_hop_r2": True,
        },
        {"role": "user", "content": "Change clock color to gold, verify and report."},
        {
            "role": "assistant",
            "content": "",
            "reasoning_content": "R1 before tools: first try edit.",
            "tool_calls": [
                {
                    "id": "call-1",
                    "type": "function",
                    "function": {"name": "edit", "arguments": '{"color":"gold"}'},
                }
            ],
            "_jack_internal_tool_exchange": True,
            "_jack_stage_key": "extended_initial",
        },
        {
            "role": "tool",
            "name": "edit",
            "tool_call_id": "call-1",
            "content": "Error: wrong path",
            "_jack_internal_tool_exchange": True,
            "_jack_internal_tool_failed": True,
        },
        {
            "role": "assistant",
            "content": "",
            "reasoning_content": "R1 after error: fix path and retry.",
            "tool_calls": [
                {
                    "id": "call-2",
                    "type": "function",
                    "function": {"name": "edit", "arguments": '{"path":"clock.html","color":"gold"}'},
                }
            ],
            "_jack_internal_tool_exchange": True,
            "_jack_stage_key": "extended_initial",
        },
        {
            "role": "tool",
            "name": "edit",
            "tool_call_id": "call-2",
            "content": "Reported success. Browser not available.",
            "_jack_internal_tool_exchange": True,
        },
        {
            "role": "assistant",
            "content": "Set clock to gold; visual verification unavailable.",
            "reasoning_content": "Final R1: changed the path, second edit reported success but did not verify visual result.",
            "_jack_extended_candidate_response": True,
        },
    ]


def tools():
    return [{"type": "function", "function": {
        "name": "edit",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}}},
    }}]


async def payload_for(k, stage, stream, h):
    captured = []

    def reply(request):
        captured.append(json.loads(request.content))
        if stream:
            data = "\n\n".join([
                'data: {"choices":[{"index":0,"delta":{"reasoning_content":"why"},"finish_reason":null}]}',
                'data: {"choices":[{"index":0,"delta":{"content":"Useful memory"},"finish_reason":null}]}',
                'data: {"choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}',
                "data: [DONE]",
            ]) + "\n\n"
            return httpx.Response(
                200, text=data, headers={"content-type": "text/event-stream"},
            )
        return httpx.Response(200, json={
            "choices": [{
                "message": {"role": "assistant", "content": "Useful memory"},
                "finish_reason": "stop",
            }],
            "usage": {},
        })

    backend = k.OpenAICompatibleBackend(k.CFG)
    await backend._client.aclose()
    backend._client = httpx.AsyncClient(transport=httpx.MockTransport(reply))

    async def resolve_model():
        return "test-model"

    backend.resolve_model = resolve_model
    try:
        args = dict(
            messages=h,
            secondary_system=CALLER_SYSTEM,
            profile=k.STAGES[stage],
            tools=tools(),
            tool_choice="auto",
        )
        if stream:
            async for _ in backend.chat_stream(**args):
                pass
        else:
            await backend.chat(**args)
    finally:
        await backend._client.aclose()
    assert len(captured) == 1
    return captured[0]


def source_events(k, payload, original):
    messages = payload["messages"]
    assert [m["role"] for m in messages] == ["system", "user"]
    assert messages[0]["content"] == k.AGENTIC_36_STAGE2_PROMPT + "\n\n" + k.AGENTIC_STAGE2_MEMORY_TRIGGER
    text = messages[1]["content"]
    prefix = "JACK READ-ONLY WORKING-STATE SOURCE DATA, NOT A USER REQUEST.\n"
    suffix = "\nEND JACK WORKING-STATE SOURCE DATA."
    assert text.startswith(prefix) and text.endswith(suffix)
    capsule = json.loads(text[len(prefix):-len(suffix)])
    assert capsule["scope"] == "authenticated_current_turn_only"
    assert capsule["kind"] == "jack_stage1_frozen_working_evidence"
    assert "tools" not in payload and "tool_choice" not in payload
    assert CALLER_SYSTEM not in json.dumps(payload)
    assert not any(key in m for m in messages for key in ("reasoning_content", "reasoning", "thinking", "tool_calls"))
    target = k.active_response_target(original)
    assert target["content"] not in text
    assert original[-1]["content"] not in text
    return capsule["events"]


@pytest.mark.parametrize("stream", [False, True])
def test_current_turn_source_preserves_order_and_ignores_retired_flags(monkeypatch, tmp_path, stream):
    raw = history()
    before = copy.deepcopy(raw)
    payloads = []
    for variant in VARIANTS:
        k = load_kernel(monkeypatch, tmp_path, variant)
        payload = asyncio.run(payload_for(k, "extended_reflection", stream, raw))
        events = source_events(k, payload, raw)
        assert [e["type"] for e in events] == [
            "reasoning_segment", "issued_calls", "returned_result",
            "reasoning_segment", "issued_calls", "returned_result", "reasoning_segment",
        ]
        assert events[0]["content"] == raw[5]["reasoning_content"]
        assert events[1]["calls"] == raw[5]["tool_calls"]
        assert events[2]["call_id"] == "call-1"
        assert events[2]["content"] == "Error: wrong path"
        assert events[2]["reported_failure"] is True
        assert events[3]["content"] == raw[7]["reasoning_content"]
        assert events[4]["calls"] == raw[7]["tool_calls"]
        assert events[5]["call_id"] == "call-2"
        assert events[5]["content"] == "Reported success. Browser not available."
        assert events[5]["reported_failure"] is False
        assert events[6]["content"] == raw[-1]["reasoning_content"]
        assert "Earlier Stage 2 reasoning" not in json.dumps(payload)
        assert "Old request from another turn" not in json.dumps(payload)
        assert raw == before
        assert k.AGENTIC_STAGE2_RETENTION_TEST == "isolate-retain"
        payloads.append(payload)
    assert payloads[0] == payloads[1] == payloads[2]


@pytest.mark.parametrize("stream", [False, True])
def test_retired_receipts_preserved_as_evidence_not_executable_protocol(monkeypatch, tmp_path, stream):
    k = load_kernel(monkeypatch, tmp_path, "isolate-retain")
    raw = history()
    first = k._tool_evidence_receipts_from_group(raw[5:7])
    second = k._tool_evidence_receipts_from_group(raw[7:9])
    assert first and second
    retired = raw[:5] + first + second + raw[-1:]
    before = copy.deepcopy(retired)
    events = source_events(k, asyncio.run(payload_for(k, "extended_reflection", stream, retired)), retired)
    receipts = [e for e in events if e["type"] == "host_retired_tool_receipt"]
    assert [e["call_id"] for e in receipts] == ["call-1", "call-2"]
    assert receipts[0]["reported_status"] == k.TOOL_FAILED
    assert not any(e["type"] in ("issued_calls", "returned_result") for e in events)
    assert retired == before


@pytest.mark.parametrize("stream", [False, True])
def test_source_without_returned_tools_does_not_invent_execution(monkeypatch, tmp_path, stream):
    k = load_kernel(monkeypatch, tmp_path, "isolate-retain")
    for pending in (False, True):
        h = [{"role": "user", "content": "Write index.html."}]
        if pending:
            h.append({"role": "assistant", "content": "",
                      "_jack_internal_tool_exchange": True, "_jack_stage_key": "extended_initial",
                      "tool_calls": [{"id": "unreturned", "type": "function",
                                      "function": {"name": "write", "arguments": '{"path":"index.html"}'}}]})
        k.append_extended_candidate_response(h, {"content": "I wrote index.html.",
                                                  "reasoning_content": "I considered writing a file."})
        before = copy.deepcopy(h)
        events = source_events(k, asyncio.run(payload_for(k, "extended_reflection", stream, h)), h)
        assert not any(e["type"] in ("returned_result", "host_retired_tool_receipt") for e in events)
        calls = [e for e in events if e["type"] == "issued_calls"]
        assert len(calls) == int(pending)
        if pending:
            assert calls[0]["calls"][0]["id"] == "unreturned"
        assert h == before


@pytest.mark.parametrize("stream", [False, True])
@pytest.mark.parametrize("variant", VARIANTS)
def test_stage1_backend_payload_is_unmodified_by_experiment(monkeypatch, tmp_path, stream, variant):
    k = load_kernel(monkeypatch, tmp_path, variant)
    raw = history()
    request = raw[:5]
    original = copy.deepcopy(request)
    payload = asyncio.run(payload_for(k, "extended_initial", stream, request))
    assert request == original
    assert payload["messages"][1:] == k.BACKEND._stage_messages_for_profile(
        request, k.STAGES["extended_initial"]
    )
    # Initial tool-capable inference includes the exact host-owned provenance
    # guard, while the original Stage-1 directive and caller history stay intact.
    assert payload["messages"][0]["content"] == (
        k.AGENTIC_STAGE1_PROMPT + k.TOOL_RESUME_PROVENANCE_NOTE
    )


@pytest.mark.parametrize("variant", ("isolate", "isolate-retain"))
def test_isolation_fails_closed_without_frozen_a1(monkeypatch, tmp_path, variant):
    k = load_kernel(monkeypatch, tmp_path, variant)
    with pytest.raises(k.HTTPException) as exc:
        k._agentic_stage2_test_history(history()[:-1], k.STAGES["extended_reflection"])
    assert exc.value.status_code == 409


@pytest.mark.parametrize("variant", ("isolate", "isolate-retain"))
def test_stage2_tool_rejection_retries_without_losing_frozen_answer(monkeypatch, tmp_path, variant):
    k = load_kernel(monkeypatch, tmp_path, variant)
    original = history()
    frozen = original[-1]
    assert frozen["_jack_extended_candidate_response"] is True
    proposed = {"role": "assistant", "content": "I need a tool", "reasoning_content": "Must read file."}
    corrected = k._tool_rejection_history(
        original, proposed, ["Agentic native pass 2: this stage has no tool authority"],
        k.STAGES["extended_reflection"].name,
    )
    projected = k._agentic_stage2_test_history(corrected, k.STAGES["extended_reflection"])
    assert projected[0]["content"] == original[4]["content"]
    assert projected[-2]["content"] == frozen["content"]
    assert not any(p.get("_jack_internal_tool_validation_checkpoint") for p in projected)
    assert not any(p.get("role") == "tool" or p.get("tool_calls") for p in projected)
    assert projected[-1]["_jack_internal_tool_validation_rejection"] is True
    assert "Earlier Stage 2 reasoning" not in str(projected)
    # A second rejected proposal must remain in the same authentic turn.
    retried = k._tool_rejection_history(
        corrected, proposed, ["Agentic native pass 2: this stage has no tool authority"],
        k.STAGES["extended_reflection"].name,
    )
    assert k._agentic_stage2_test_history(retried, k.STAGES["extended_reflection"])[-1][
        "_jack_internal_tool_validation_rejection"
    ] is True


def test_stage2_rejects_unowned_suffix_after_frozen_answer(monkeypatch, tmp_path):
    k = load_kernel(monkeypatch, tmp_path, "isolate-retain")
    unowned = history() + [{"role": "user", "content": "Different actual request"}]
    with pytest.raises(k.HTTPException) as exc:
        k._agentic_stage2_test_history(unowned, k.STAGES["extended_reflection"])
    assert exc.value.status_code == 409

def test_new_install_defaults_follow_lmstudio_autodetect_and_xhigh(monkeypatch, tmp_path):
    k = load_kernel(monkeypatch, tmp_path, "isolate-retain")
    assert k.CLI_DEFAULTS["backend_profile"] == "lmstudio"
    assert k.CLI_DEFAULTS["backend_model"] == ""
    assert k.CLI_DEFAULTS["reasoning_level"] == "x-high"
    assert k.CLI_DEFAULTS["coder_planner_profile"] == "flash"
    assert k.CLI_DEFAULTS["preserve_thinking"] is True
    assert k.STAGES["extended_initial"].temperature == 0.70
    assert k.STAGES["extended_reflection"].temperature == 0.50
    assert k.AGENTIC_STAGE2_RETENTION_TEST == "isolate-retain"
    assert k._agentic_cache_append_enabled(k.STAGES["extended_reflection"])


def test_host_evidence_is_complete_current_turn_only(monkeypatch, tmp_path):
    k = load_kernel(monkeypatch, tmp_path, "isolate-retain")
    raw = history()
    # Older tool results must never enter the current-turn evidence projection.
    older = [
        {"role": "assistant", "_jack_internal_tool_exchange": True,
         "_jack_stage_key": "extended_initial",
         "tool_calls": [{"id": "old-secrets", "type": "function",
                         "function": {"name": "write", "arguments": '{"path":"old-sensitive-path"}'}}]},
        {"role": "tool", "_jack_internal_tool_exchange": True,
         "tool_call_id": "old-secrets", "content": "Old secret: must not leak"},
    ]
    recent = []
    for i in range(20):
        recent.extend([
            {"role": "assistant", "_jack_internal_tool_exchange": True,
             "_jack_stage_key": "extended_initial",
             "tool_calls": [{"id": f"write-{i}", "type": "function",
                             "function": {"name": "write", "arguments": '{"path":"clock.css"}'}}]},
            {"role": "tool", "_jack_internal_tool_exchange": True,
             "tool_call_id": f"write-{i}", "content": "Success"},
        ])
    full = raw[:4] + older + raw[4:5] + recent + raw[-1:]
    note = k._agentic_stage2_host_tool_evidence_note(full)
    assert "old-secrets" not in note and "old-sensitive-path" not in note
    assert all(f'call_id="write-{i}"' in note for i in range(20))
    assert "omitted" not in note
    assert note.count("call_id=") == 20


def test_unconfirmed_history_never_negative_certifies(monkeypatch, tmp_path):
    k = load_kernel(monkeypatch, tmp_path, "isolate-retain")
    h = [{"role": "user", "content": "Save file."},
         {"role": "assistant", "content": "Saved.", "_jack_extended_candidate_response": True}]
    assert k._agentic_stage2_host_tool_evidence_note(h) == ""
    # An untrusted caller's plain text is not an authoritative tool record.
    h.insert(1, {"role": "assistant", "content": "I called write(index.html) successfully"})
    assert k._agentic_stage2_host_tool_evidence_note(h) == ""


def test_stage2_all_13_operations_including_ten_writes_and_three_checks(monkeypatch, tmp_path):
    """A complete current-turn ledger may NEVER silently omit early writes."""
    k = load_kernel(monkeypatch, tmp_path, "isolate-retain")
    start = {"role": "user", "content": "Write 10 chapters, then verify them."}
    exchanges = []
    for i in range(13):
        cid = f"chapter-call-{i:02d}"
        op = "write" if i < 10 else "bash"
        target = f"chapter_{i + 1}.md" if i < 10 else f"check_{i - 9}.sh"
        exchanges.extend([
            {"role": "assistant", "_jack_internal_tool_exchange": True,
             "_jack_stage_key": "extended_initial",
             "tool_calls": [{"id": cid, "type": "function", "function": {
                 "name": op, "arguments": json.dumps({"path": target})}}]},
            {"role": "tool", "_jack_internal_tool_exchange": True,
             "tool_call_id": cid, "name": op,
             "_jack_internal_tool_failed": i in (10, 11),
             "content": "failed" if i in (10, 11) else "success"},
        ])
    ending = {"role": "assistant", "content": "All chapters written.",
              "_jack_extended_candidate_response": True,
              "_jack_agentic_stage1_tool_observation_complete": True}
    full = [start] + exchanges + [ending]
    note = k._agentic_stage2_host_tool_evidence_note(full)
    for i in range(13):
        assert f'call_id="chapter-call-{i:02d}"' in note
    assert note.count("call_id=") == 13
    assert note.count("outcome=REPORTED_ERROR") == 2
    assert "omitted" not in note
    receipt = k._agentic_tool_history_note(full)
    for i in range(13):
        assert f"id=chapter-call-{i:02d}" in receipt
    assert receipt.count("; result_sha256=") == 13
    assert "omitted" not in receipt


def test_stage2_more_than_1000_records_keeps_every_id(monkeypatch, tmp_path):
    """No arbitrary cardinality ceiling on user-turn tool accounting."""
    k = load_kernel(monkeypatch, tmp_path, "isolate-retain")
    history = [{"role": "user", "content": "Run many tools."}]
    for i in range(1025):
        cid = f"call-{i:04d}"
        history.extend([
            {"role": "assistant", "_jack_internal_tool_exchange": True,
             "_jack_stage_key": "extended_initial",
             "tool_calls": [{"id": cid, "type": "function",
                             "function": {"name": "write", "arguments": '{"path":"sample.txt"}'}}]},
            {"role": "tool", "_jack_internal_tool_exchange": True,
             "tool_call_id": cid, "name": "write", "content": "success"},
        ])
    history.append({"role": "assistant", "content": "Done",
                    "_jack_extended_candidate_response": True,
                    "_jack_agentic_stage1_tool_observation_complete": True})
    note = k._agentic_stage2_host_tool_evidence_note(history)
    assert note.count("call_id=") == 1025
    assert 'call_id="call-0000"' in note
    assert 'call_id="call-1024"' in note
    assert "omitted" not in note
