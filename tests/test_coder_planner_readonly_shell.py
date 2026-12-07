"""Architect inspection authority at its actual host-owned release gate.

Do not test the unused historical shell-command parser as a security boundary.
Architect may inspect via supported structured tools; shell execution belongs
to Coder. The real executor and registered capability tests remain independent.
"""
import json

import pytest

from test_agentic_coder_planner_executor import load


def _tool(name):
    return {"type": "function", "function": {"name": name, "parameters": {"type": "object"}}}


def _call(name, arguments):
    return {"id": "inspection", "type": "function",
            "function": {"name": name, "arguments": json.dumps(arguments)}}


@pytest.mark.parametrize("planner", ("flash", "balanced", "thorough"))
def test_architect_structured_inspection_boundary(monkeypatch, tmp_path, planner):
    k = load(monkeypatch, tmp_path, planner=planner)
    allowed = {
        "read": {"path": "a.py"},
        "ls": {"path": "."},
        "find": {"pattern": "*.py"},
        "glob": {"pattern": "*.py"},
        "grep": {"pattern": "TODO"},
    }
    denied = {
        "write": {"path": "a.py", "content": "x"},
        "edit": {"path": "a.py", "oldText": "a", "newText": "b"},
        "bash": {"command": "ls -la"},
        "powershell": {"command": "Get-ChildItem"},
        "describe_image": {"image_path": "screenshot.png"},
    }
    offered = [_tool(n) for n in (*allowed, *denied)]
    assert [t["function"]["name"] for t in k._coder_planner_tools(offered)] == list(allowed)
    for name, args in allowed.items():
        assert not k._coder_planner_tool_errors([_call(name, args)]), name
    for name, args in denied.items():
        assert k._coder_planner_tool_errors([_call(name, args)]), name
    for command in ("touch changed.txt", "git checkout main", "pwd && ls -la"):
        assert k._coder_planner_tool_errors([_call("bash", {"command": command})])
    assert k.STAGES["coder_planner"].allow_tools
    assert k.STAGES["extended_initial"].allow_tools
    assert not k.STAGES["extended_reflection"].allow_tools
