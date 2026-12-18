"""Task-adjacent reminders are wire-only and preserve existing stage authority."""
import asyncio
import copy

import pytest

from test_agentic_coder_planner_executor import load


def build(backend, k, key, history, streamed):
    payload, _ = backend._build_stage_request(
        model="test-model", messages=history, secondary_system="",
        profile=k.STAGES[key], tools=None, tool_choice=None, streamed=streamed)
    return [m for m in payload["messages"] if m.get("role") == "user"]


@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("effort", ["off", "medium", "high", "x-high"])
def test_native_unmodified(monkeypatch, tmp_path, streamed, effort):
    k = load(monkeypatch, tmp_path, profile="balanced", reasoning_level=effort)
    backend = k.OpenAICompatibleBackend(k.CFG)
    history = [{"role": "user", "content": "User task"}]
    try:
        assert build(backend, k, "thesis", history, streamed) == history
    finally:
        asyncio.run(backend.close())


@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("mode", ["agentic", "inspector"])
def test_general_and_inspector(monkeypatch, tmp_path, streamed, mode):
    k = load(monkeypatch, tmp_path, profile="balanced", reasoning_level=mode)
    backend = k.OpenAICompatibleBackend(k.CFG)
    history = [{"role": "user", "content": "Old request"},
               {"role": "assistant", "content": "Old answer"},
               {"role": "user", "content": "Current request"}]
    original = copy.deepcopy(history)
    try:
        users = build(backend, k, "extended_initial", history, streamed)
        expected = "Current request"
        if mode == "inspector":
            expected += "\n\nTask: INVESTIGATE AND REPORT FINDINGS"
        assert users == [history[0], {"role": "user", "content": expected}]
        assert build(backend, k, "extended_initial", history, streamed) == users
        assert history == original
    finally:
        asyncio.run(backend.close())


@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("mode", ["code-debugging", "code-debugging-deep"])
def test_debugger_all_stages(monkeypatch, tmp_path, streamed, mode):
    k = load(monkeypatch, tmp_path, profile="balanced", reasoning_level=mode)
    backend = k.OpenAICompatibleBackend(k.CFG)
    try:
        cases = [("debug_intake", "Task: ESTABLISH THE DIAGNOSTIC OBJECTIVE"),
                 ("debug_summary", "Task: RETURN A CONSOLIDATED REPAIR SPECIFICATION")]
        for key, reminder in cases:
            history = [{"role": "user", "content": "Exact stage source"}]
            assert build(backend, k, key, history, streamed) == [
                {"role": "user", "content": "Exact stage source\n\n" + reminder}]
            assert history[0]["content"] == "Exact stage source"
        for n in range(1, 6):
            history = [{"role": "user", "content": "Exact Pass 0"}]
            if n > 1:
                history.append({"role": "user", "content": "Prior registry"})
            original = copy.deepcopy(history)
            users = build(backend, k, f"debug_pass_{n}", history, streamed)
            assert users[0]["content"] == (
                "Exact Pass 0\n\nTask: INVESTIGATE ONE PROBLEM AND RETURN A DIAGNOSTIC HANDOFF")
            assert users[1:] == history[1:]
            assert build(backend, k, f"debug_pass_{n}", history, streamed) == users
            assert history == original
            history.extend([{"role": "assistant", "content": "Clarify symptom?"},
                            {"role": "user", "content": "Observed symptom"}])
            resumed = build(backend, k, f"debug_pass_{n}", history, streamed)
            assert resumed[:-1] == users
            assert resumed[-1]["content"] == "Observed symptom"
    finally:
        asyncio.run(backend.close())


def test_multimodal_suffix_preserves_original_blocks(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    message = {"role": "user", "content": [
        {"type": "image_url", "image_url": {"url": "example"}},
        {"type": "text", "text": "Original request"},
    ]}
    original = copy.deepcopy(message)
    assert k._CODER_EXECUTOR_TASK_REMINDER == "Task: REVIEW THE architectural PLAN AND  VERIFY YOUR WORK AGAINST THE USER'S REQUEST BEFORE RESPONDING."
    wire = k._task_adjacent_user_message(message, k._CODER_EXECUTOR_TASK_REMINDER)
    assert wire["role"] == "user"
    assert wire["content"][:-1] == original["content"]
    assert wire["content"][-1] == {"type": "text", "text": "\n\n" + k._CODER_EXECUTOR_TASK_REMINDER}
    assert message == original
    assert k._task_adjacent_user_message(message, k._CODER_EXECUTOR_TASK_REMINDER) == wire
