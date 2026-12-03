"""Offline tests for Codex qualification evidence, not live agent certification."""
import json

from Codex.qualify_cli import cases, exact_line, summarize_events, save_report


def test_event_summary_distinguishes_reply_and_shell(tmp_path):
    path = tmp_path / "events.jsonl"
    marker = "JACK_TEST"
    events = [
        {"type": "item.completed", "item": {"type": "agent_message", "text": marker}},
        {"type": "item.completed", "item": {"type": "command_execution",
          "exit_code": 1, "aggregated_output": marker, "status": "failed"}},
        {"type": "turn.completed"},
    ]
    path.write_text("\n".join(map(json.dumps, events)) + "\nnot json\n", encoding="utf-8")
    result = summarize_events(path, marker)
    assert result["marker_in_reply"]
    assert not result["marker_in_successful_shell"]
    assert result["turn_completed"]
    assert result["malformed_lines"] == 1
    assert result["completed_items"] == {"command_execution:failed": 1}


def test_successful_shell_output_observed(tmp_path):
    path = tmp_path / "events.jsonl"
    path.write_text(json.dumps({"type": "item.completed", "item": {
        "type": "command_execution", "exit_code": 0,
        "aggregated_output": "MARK", "status": "completed"}}), encoding="utf-8")
    result = summarize_events(path, "MARK")
    assert result["marker_in_successful_shell"]
    assert not result["turn_completed"]


def test_exact_output_rejects_extra_content(tmp_path):
    path = tmp_path / "result.txt"
    assert not exact_line(path, "MARK")
    for payload in (b"MARK\n", b"MARK\r\n"):
        path.write_bytes(payload)
        assert exact_line(path, "MARK")
    for payload in (b"MARK", b"MARK\nextra", b" MARK\n"):
        path.write_bytes(payload)
        assert not exact_line(path, "MARK")


def test_cases_keep_native_sandbox():
    entries = {name: sandbox for name, sandbox, _ in cases("MARK")}
    assert entries == {
        "inference": "read-only", "shell_read": "read-only",
        "workspace_write": "workspace-write", "native_patch": "workspace-write",
        "read_only_probe": "read-only",
    }


def test_report_replacement(tmp_path):
    save_report(tmp_path, {"status": "incomplete"})
    save_report(tmp_path, {"status": "observations_collected"})
    assert json.loads((tmp_path / "report.json").read_text()) == {
        "status": "observations_collected"}
    assert not (tmp_path / "report.tmp").exists()
