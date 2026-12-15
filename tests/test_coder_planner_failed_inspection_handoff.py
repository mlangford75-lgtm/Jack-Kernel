"""Regressions for failing Planner read-only inspections and Coder handoff.

Only host-authenticated returned tool evidence may trigger the guard. This
does not compare model prose and does not restrict Executor tool authority.
"""
import json

from test_agentic_coder_planner_executor import load


def _call(call_id, path):
    return {
        "id": call_id, "type": "function",
        "function": {"name": "read", "arguments": json.dumps({"path": path})},
    }


def _history(first_result, *, outcome=None):
    history = [{"role": "user", "content": "Build an analog clock webpage"}]
    history.append({
        "role": "assistant", "content": "",
        "_jack_internal_tool_exchange": True, "_jack_stage_key": "coder_planner",
        "tool_calls": [_call("initial", "index.html")],
    })
    result = {
        "role": "tool", "tool_call_id": "initial",
        "_jack_internal_tool_exchange": True, "_jack_stage_key": "coder_planner",
        "content": first_result,
    }
    if outcome is not None:
        result["_jack_tool_outcome"] = outcome
    history.append(result)
    return history


def _append_read(history, call_id, path, result, outcome=None):
    history.extend([
        {"role": "assistant", "content": "", "_jack_internal_tool_exchange": True,
         "_jack_stage_key": "coder_planner", "tool_calls": [_call(call_id, path)]},
        {"role": "tool", "tool_call_id": call_id, "content": result,
         "_jack_internal_tool_exchange": True, "_jack_stage_key": "coder_planner",
         **({"_jack_tool_outcome": outcome} if outcome is not None else {})},
    ])


def test_repeated_enoent_read_guided_only_after_stable_failure(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, planner="flash")
    result = "ENOENT: no such file or directory, access 'index.html'"
    history = _history(result)
    assert not k._coder_planner_repeated_failed_inspection(
        history, [_call("another-id", "index.html")]
    )
    _append_read(history, "retry", "index.html", result)
    assert k._coder_planner_repeated_failed_inspection(
        history, [_call("third-id", "index.html")]
    )
    _append_read(history, "alternate", "style.css", "Independent observation")
    assert not k._coder_planner_repeated_failed_inspection(
        history, [_call("verify-again", "index.html")]
    )
    assert not k._coder_planner_repeated_failed_inspection(
        history, [_call("new-id", "style.css")]
    )


def test_repeated_failed_read_with_explicit_tool_outcome(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, planner="thorough")
    history = _history("tool failed", outcome=k.TOOL_FAILED)
    assert not k._coder_planner_repeated_failed_inspection(
        history, [_call("different-id", "index.html")]
    )
    _append_read(history, "retry", "index.html", "different error", k.TOOL_FAILED)
    assert not k._coder_planner_repeated_failed_inspection(
        history, [_call("different-id", "index.html")]
    )
    _append_read(history, "retry2", "index.html", "different error", k.TOOL_FAILED)
    assert k._coder_planner_repeated_failed_inspection(
        history, [_call("different-id", "index.html")]
    )


def test_successful_inspection_and_unrelated_prose_cannot_trigger_guard(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, planner="flash")
    history = _history("file exists")
    history.append({"role": "assistant",
                    "content": "ENOENT: this phrase is not a tool result"})
    assert not k._coder_planner_repeated_failed_inspection(
        history, [_call("new-id", "index.html")]
    )


def test_compacted_failed_planner_receipt_requires_positive_repetition(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, planner="thorough")
    history = _history("tool failed", outcome=k.TOOL_FAILED)
    _append_read(history, "second", "index.html", "tool failed", k.TOOL_FAILED)
    compact = [history[0], *k._tool_evidence_receipts_from_group(history[1:3]),
               *k._tool_evidence_receipts_from_group(history[3:5])]
    assert k._coder_planner_repeated_failed_inspection(
        compact, [_call("new-id", "index.html")]
    )
    compact[-1]["_jack_tool_singleton_exchange"] = False
    assert not k._coder_planner_repeated_failed_inspection(
        compact, [_call("new-id", "index.html")]
    )
    compact[-1]["_jack_tool_singleton_exchange"] = True
    compact[-1]["_jack_stage_key"] = "extended_initial"
    assert not k._coder_planner_repeated_failed_inspection(
        compact, [_call("new-id", "index.html")]
    )


def test_host_handoff_preserves_authentic_task_without_claiming_written_files(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, planner="flash")
    history = _history("ENOENT: no such file or directory, access 'index.html'")
    fallback = k._coder_planner_host_handoff_result(history)
    message = fallback["choices"][0]["message"]
    assert message["_jack_coder_planner_host_fallback"] is True
    assert "Build an analog clock webpage" in message["content"]
    assert "No mutation was executed" in message["content"]
    assert not message["tool_calls"] if "tool_calls" in message else True


def test_failed_read_guidance_is_scoped_to_the_observed_failure(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, planner="flash")
    history = _history("ENOENT: missing first file")
    _append_read(history, "retry-first", "index.html", "ENOENT: missing first file")
    key = k._coder_planner_failed_inspection_key(history, [_call("retry", "index.html")])
    assert key
    marker = "_jack_internal_failed_read_recovery"
    history.append({"role": "user", "content": "Host correction",
                    "_jack_internal_protocol_recovery": True, marker: key})
    assert k._stage_recovery_notice_seen(history, key, marker)

    def exchange(call_id, path, content, status):
        history.extend([
            {"role": "assistant", "content": "", "_jack_internal_tool_exchange": True,
             "_jack_stage_key": "coder_planner", "tool_calls": [_call(call_id, path)]},
            {"role": "tool", "tool_call_id": call_id, "content": content,
             "_jack_internal_tool_exchange": True, "_jack_stage_key": "coder_planner",
             "_jack_tool_outcome": status},
        ])

    exchange("second", "style.css", "ENOENT: missing second file", k.TOOL_FAILED)
    assert not k._coder_planner_failed_inspection_key(history, [_call("retry", "index.html")])
    exchange("second-retry", "style.css", "ENOENT: missing second file", k.TOOL_FAILED)
    second_key = k._coder_planner_failed_inspection_key(history, [_call("retry2", "style.css")])
    assert second_key and second_key != key
    assert not k._stage_recovery_notice_seen(history, second_key, marker)
    exchange("success", "index.html", "file now exists", k.TOOL_SUCCESS)
    assert not k._coder_planner_repeated_failed_inspection(history, [_call("again", "index.html")])
    exchange("later", "index.html", "ENOENT: file removed", k.TOOL_FAILED)
    assert not k._coder_planner_failed_inspection_key(history, [_call("retry3", "index.html")])
    exchange("later-retry", "index.html", "ENOENT: file removed", k.TOOL_FAILED)
    later_key = k._coder_planner_failed_inspection_key(history, [_call("retry3", "index.html")])
    assert later_key and later_key != key
    assert not k._stage_recovery_notice_seen(history, later_key, marker)


def test_compaction_does_not_renew_failed_read_guidance(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, planner="flash")
    history = _history("ENOENT: missing first file", outcome=k.TOOL_FAILED)
    _append_read(history, "retry-first", "index.html", "ENOENT: missing first file", k.TOOL_FAILED)
    proposed = [_call("retry", "index.html")]
    key = k._coder_planner_failed_inspection_key(history, proposed)
    assert key
    compact = [history[0], *k._tool_evidence_receipts_from_group(history[1:3]),
               *k._tool_evidence_receipts_from_group(history[3:5])]
    assert k._coder_planner_failed_inspection_key(compact, proposed) == key
