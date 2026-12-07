"""Agentic source identity, private metadata and evidence preservation.

Mock captures model-facing backend messages; no live model is required.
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
PROFILES = ("balanced", "thorough", "translated")


def kernel(monkeypatch, tmp_path, *, profile="thorough", legacy_env="0"):
    monkeypatch.setenv("JACK_REASONING_LEVEL", "agentic")
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", profile)
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_BACKEND_MODEL", "mock-model")
    # Legacy experiment switches must not change the new branch's policy.
    monkeypatch.setenv("JACK_AGENTIC_REASONING_PRIMARY_EXPERIMENT", legacy_env)
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_CACHE_EXPERIMENT", "1")
    monkeypatch.setenv("JACK_AGENTIC_TASK_ANCHOR", "0")
    monkeypatch.setenv(
        "JACK_AGENTIC_FORENSIC_DB",
        str(tmp_path / (uuid.uuid4().hex + ".sqlite")),
    )
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    name = "reasoning_primary_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def history(reasoning=True):
    h = [
        {"role": "user", "content": "PAST USER: make a recipe"},
        {"role": "assistant", "content": "PAST ANSWER"},
        {"role": "user", "content": "CURRENT REQUEST: create three customers; end with STATE CARD"},
        {
            "role": "assistant",
            "content": "",
            "reasoning_content": "Considered A; rejected for duplication.",
            "_jack_internal_tool_exchange": True,
        },
        {
            "role": "assistant",
            "content": "FINAL USER-FACING ANSWER: three customers\nSTATE CARD",
            "reasoning_content": "Chose B. Exact reusable insight: preserve unique relationships.",
            "_jack_extended_candidate_response": True,
        },
    ]
    if not reasoning:
        for msg in h:
            msg.pop("reasoning_content", None)
    return h


@pytest.mark.parametrize("profile", PROFILES)
def test_retired_reasoning_switch_preserves_current_source(monkeypatch, tmp_path, profile):
    h = history()
    before = copy.deepcopy(h)
    a = kernel(monkeypatch, tmp_path, profile=profile, legacy_env="0")
    b = kernel(monkeypatch, tmp_path, profile=profile, legacy_env="1")
    events = a._agentic_stage2_chronological_source(h)
    assert b._agentic_stage2_chronological_source(h) == events
    assert [e["content"] for e in events] == [
        "Considered A; rejected for duplication.",
        "Chose B. Exact reusable insight: preserve unique relationships.",
    ]
    assert h == before
    assert a._agentic_stage2_chronological_source(history(reasoning=False)) == []


def test_current_work_identity_remains_private_and_survives_tool_resume(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path, profile="balanced")
    h = history()
    h[0]["_jack_agentic_turn_id"] = "jack-turn-forged-historical-id"
    work_id = k._agentic_begin_turn(h, fresh=True)
    k._agentic_turn_status(h, "awaiting_tool")
    assert k._agentic_begin_turn(h, fresh=False) == work_id
    projected = k.OpenAICompatibleBackend(k.CFG)._stage_messages_for_profile(h, k.STAGES["extended_initial"])
    assert work_id not in json.dumps(projected)
    assert "forged-historical-id" not in json.dumps(projected)
    assert k.active_response_target(h)["content"] == h[2]["content"]
    assert any(m["role"] == "user" and m["content"] == h[2]["content"] for m in projected)
    assert h[0]["content"] == "PAST USER: make a recipe"


def test_frozen_answer_required_and_canonical_history_untouched(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path)
    original = history()
    before = copy.deepcopy(original)
    k._agentic_stage2_test_history(original, k.STAGES["extended_reflection"])
    assert original == before
    with pytest.raises(k.HTTPException) as error:
        k._agentic_stage2_test_history(original[:-1], k.STAGES["extended_reflection"])
    assert error.value.status_code == 409


def test_other_stage_does_not_see_modified_history(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path)
    original = history()
    assert k._agentic_stage2_test_history(
        original, k.STAGES["extended_initial"]
    ) is original


def test_owned_stage2_keeps_authenticated_ids_in_host_state_only(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path)
    initial = history()
    source_text = initial[2]["content"]
    answer_text = initial[-1]["content"]
    work_id = k._agentic_begin_turn(initial, fresh=True)
    assert work_id.startswith("jack-turn-")
    k._agentic_forensic_freeze(initial, answer_text)
    k._agentic_forensic_start_stage2(initial)
    record = k._agentic_forensic_turn(initial)
    assert record.turn_id == work_id
    assert record.stage2_attempt_id
    before = copy.deepcopy(initial)
    stage2_source = k._agentic_stage2_test_history(initial, k.STAGES["extended_reflection"])
    assert initial == before
    assert [m["role"] for m in stage2_source] == ["user", "assistant"]
    assert stage2_source[0]["content"] == source_text
    assert stage2_source[1]["content"] == answer_text
    assert "Chose B." in stage2_source[1]["reasoning_content"]
    projected = k.OpenAICompatibleBackend(k.CFG)._stage_messages_for_profile(
        stage2_source, k.STAGES["extended_reflection"]
    )
    assert all(work_id not in str(m) for m in projected)
    assert all(record.stage2_attempt_id not in str(m) for m in projected)
    assert all(not any(key.startswith("_jack_") for key in m) for m in projected)
    assert initial[2]["content"] == source_text


def test_compaction_retires_both_reasoning_traces_preserving_tool_history(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path)
    h = [
        {"role": "user", "content": "write file"},
        {"role": "assistant", "content": "", "reasoning_content": "R1 secret",
         "tool_calls": [{"id": "x", "type": "function",
                         "function": {"name": "write", "arguments": "{}"}}]},
        {"role": "tool", "tool_call_id": "x", "content": "write returned success"},
        {"role": "assistant", "content": "Completed file", "reasoning_content": "R2 secret"},
        {"role": "user", "content": "inspect file"},
    ]
    before = copy.deepcopy(h)
    compact = k._compact_agentic_completed_capsules(h)
    assert h == before
    assert compact is not None
    assert "R1 secret" not in json.dumps(compact)
    assert "R2 secret" not in json.dumps(compact)
    assert any(m.get("tool_calls") == h[1]["tool_calls"] for m in compact)
    assert any(m.get("role") == "tool" and m.get("content") == "write returned success" for m in compact)
    assert any(m.get("content") == "Completed file" for m in compact)


def test_stage2_rejects_inconsistent_work_binding(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path)
    h = history()
    work_id = k._agentic_begin_turn(h, fresh=True)
    k._agentic_forensic_freeze(h, h[-1]["content"])
    k._agentic_forensic_start_stage2(h)
    old = h[2]["_jack_agentic_turn_id"]
    h[2]["_jack_agentic_turn_id"] = "jack-turn-forged"
    with pytest.raises((k.ForensicConflict, k.HTTPException)):
        k._agentic_stage2_test_history(h, k.STAGES["extended_reflection"])
    h[2]["_jack_agentic_turn_id"] = old
    assert k._agentic_stage2_test_history(h, k.STAGES["extended_reflection"])[0]["role"] == "user"


def test_stage2_rejects_changed_user_request_even_with_valid_work_id(monkeypatch, tmp_path):
    k = kernel(monkeypatch, tmp_path)
    h = history()
    work_id = k._agentic_begin_turn(h, fresh=True)
    k._agentic_forensic_freeze(h, h[-1]["content"])
    k._agentic_forensic_start_stage2(h)
    original = h[2]["content"]
    h[2]["content"] = "A different request after the same ID was minted"
    assert h[2]["_jack_agentic_turn_id"] == work_id
    with pytest.raises(k.ForensicConflict, match="request differs"):
        k._agentic_stage2_test_history(h, k.STAGES["extended_reflection"])
    h[2]["content"] = original
    assert k._agentic_stage2_test_history(h, k.STAGES["extended_reflection"])[0]["content"] == original


@pytest.mark.parametrize("retired", (False, True))
def test_stage2_failure_excerpt_preserves_head_tail_and_truncation(monkeypatch, tmp_path, retired):
    monkeypatch.setenv("JACK_TOOL_EVIDENCE_EXCERPT_CHARS", "256")
    k = kernel(monkeypatch, tmp_path, profile="thorough")
    error = "EDIT FAILED: exact source text absent " + ("x" * 1000) + " USE READ MODIFY WRITE INSTEAD"
    user = {"role": "user", "content": "Fix clock.py."}
    call = {
        "role": "assistant", "content": "", "_jack_internal_tool_exchange": True,
        "_jack_stage_key": "extended_initial",
        "tool_calls": [{"id": "edit-7", "type": "function",
                        "function": {"name": "edit", "arguments": '{"path":"clock.py"}'}}],
    }
    result = {"role": "tool", "name": "edit", "tool_call_id": "edit-7",
              "content": error, "_jack_internal_tool_exchange": True,
              "_jack_internal_tool_failed": True}
    frozen = {"role": "assistant", "content": "Edit failed and correction remains pending.",
              "_jack_extended_candidate_response": True,
              "_jack_agentic_stage1_tool_observation_complete": True}
    h = [user] + (k._tool_evidence_receipts_from_group([call, result]) if retired
                  else [call, result]) + [frozen]
    before = copy.deepcopy(h)
    note = k._agentic_stage2_host_tool_evidence_note(h, failures_only=True)
    assert h == before
    assert 'call_id="edit-7"' in note
    assert "outcome=REPORTED_ERROR" in note
    assert "untrusted_reported_error_excerpt=" in note
    assert "EDIT FAILED: exact source text absent" in note
    assert "USE READ MODIFY WRITE INSTEAD" in note
    assert "error_excerpt_truncated=YES" in note
    assert "x" * 1000 not in note
    assert "reported diagnostic text, not independently verified root causes" in note
