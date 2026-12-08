"""Focused qualification of Inspector's inherited topology and authority."""
import asyncio
import json

import pytest

from test_agentic_coder_planner_executor import load


def tool(name, props, required=()):
    return {"type": "function", "function": {"name": name, "parameters": {
        "type": "object", "properties": {key: {"type": value} for key, value in props.items()},
        "required": list(required),
    }}}


def call(name, args, ident="read-1"):
    return {"id": ident, "type": "function",
            "function": {"name": name, "arguments": json.dumps(args)}}


READ = tool("read", {"path": "string", "limit": "number"}, ["path"])
WRITE = tool("write", {"path": "string", "content": "string"}, ["path", "content"])
SHELL = tool("bash", {"command": "string"}, ["command"])


def inspector(monkeypatch, tmp_path, profile="balanced"):
    k = load(monkeypatch, tmp_path, profile=profile, reasoning_level="inspector")
    k._bind_runtime_path_policy()
    return k


def test_inspector_profiles_inherit_agentic(monkeypatch, tmp_path):
    for profile in ("flash", "balanced", "thorough"):
        k = inspector(monkeypatch, tmp_path, profile)
        assert k._inspector_enabled() and k.AGENTIC_MODE and not k.AGENTIC_CODER_MODE
        assert k.STAGES["extended_initial"].allow_tools
        assert k.STAGES["extended_initial"].thinking is (profile != "flash")
        assert not k.STAGES["extended_reflection"].allow_tools
        assert k.STAGES["extended_reflection"].thinking is (profile == "thorough")
        # Only the three mutation/execution references change in the inherited prompt.
        original = k.AGENTIC_STAGE1_PROMPT
        expected = original.replace("searching, running tests, inspecting results",
                                    "searching, inspecting results")
        expected = "\n".join(line for line in expected.split("\n") if not line.startswith(
            ("- For state-changing actions", "- Whenever you use a write or edit tool")
        ))
        assert k.STAGES["extended_initial"].prompt == expected
        assert "running tests" in original
        assert k.STAGES["extended_reflection"].prompt == k.AGENTIC_36_STAGE2_PROMPT
    with pytest.raises(RuntimeError, match="Inspector requires"):
        load(monkeypatch, tmp_path, profile="translated", reasoning_level="inspector")
    ordinary = load(monkeypatch, tmp_path, profile="balanced")
    assert not ordinary._inspector_enabled()
    assert ordinary.STAGES["extended_initial"].prompt == ordinary.AGENTIC_STAGE1_PROMPT
    ordinary._bind_runtime_path_policy()
    assert not any(c.tool_name == "glob" for c in ordinary._runtime_path_policy().custom_tool_contracts)


def test_inspector_catalog_and_mixed_release(monkeypatch, tmp_path):
    k = inspector(monkeypatch, tmp_path)
    masquerading = tool("read", {"path": "string", "command": "string"}, ["path"])
    unknown = tool("delegate", {"path": "string"}, ["path"])
    chosen = {"type": "function", "function": {"name": "write"}}
    assert k._inspector_project_tools([READ, WRITE, SHELL, unknown], chosen) == ([READ], "auto")
    assert k._inspector_project_tools([SHELL], "required") == ([], "none")
    assert k._inspector_project_tools([masquerading], "auto") == ([], "none")
    assert k._inspector_project_tools([READ, READ], "auto") == ([], "none")
    assert k._inspector_project_tools([READ], "none") == ([], "none")
    valid = call("read", {"path": str(tmp_path / "source.txt")})
    forbidden = call("write", {"path": str(tmp_path / "changed.txt"), "content": "x"}, "write-1")
    shell = call("bash", {"command": "ls"}, "shell-1")
    extra = call("read", {"path": "a.txt", "command": "execute"}, "extra-1")
    assert k._inspector_call_allowed(valid)
    assert not any(k._inspector_call_allowed(c) for c in (forbidden, shell, extra))
    ambiguous = call("read", {"path": "a.txt"})
    ambiguous["function"]["arguments"] = '{"path":"first.txt","path":"second.txt"}'
    assert not k._inspector_call_allowed(ambiguous)
    malformed = call("read", {"path": "a.txt"})
    malformed["function"]["arguments"] = '{"path":"a.txt",}'
    assert "JSONDecodeError" in k._tool_call_validation_errors([malformed], [READ])[0]
    assert "missing required property path" in k._tool_call_validation_errors([call("read", {})], [READ])[0]
    assert k._recoverable_schema_siblings([valid, forbidden, shell, extra], [READ]) == [valid]
    allowed, errors = k._phase4_partition_structured_tool_calls([valid, forbidden, shell, extra])
    assert [c["id"] for c in allowed] == ["read-1"]
    assert len(errors) == 3
    assert not (tmp_path / "changed.txt").exists()

    # Native Codex local image inspection retains its exact schema, but an
    # unbound environment or unresolved path cannot be granted authority.
    image = tool("view_image", {"path": "string", "detail": "string",
                               "environment_id": "string"}, ["path"])
    assert k._inspector_project_tools([image], "auto") == ([image], "auto")
    assert k._inspector_project_tools([
        tool("view_image", {"path": "string", "environment_id": "string"},
             ["path", "environment_id"])
    ], "auto") == ([], "none")
    local = call("view_image", {"path": str(tmp_path / "source.png")}, "image")
    remote = call("view_image", {"path": str(tmp_path / "source.png"),
                                 "environment_id": "remote"}, "remote")
    relative = call("view_image", {"path": "source.png"}, "relative")
    assert k._inspector_call_allowed(local)
    assert not k._inspector_call_allowed(remote)
    allowed, errors = k._phase4_partition_structured_tool_calls([local, remote, relative])
    assert [c["id"] for c in allowed] == ["image"]
    assert len(errors) == 2

    # Native OpenCode and Jan schemas, not renamed Pi tools.
    op_glob = tool("glob", {"pattern": "string", "path": "string", "hidden": "boolean",
                            "limit": "integer"}, ["pattern"])
    op_grep = tool("grep", {"pattern": "string", "path": "string", "include": "string",
                            "literal": "boolean", "caseSensitive": "boolean",
                            "limit": "integer"}, ["pattern"])
    jan_grep = tool("grep", {"pattern": "string", "path": "string", "glob": "string",
                             "literal": "boolean", "ignore_case": "boolean",
                             "context": "integer", "limit": "integer"}, ["pattern"])
    mixed_grep = tool("grep", {"pattern": "string", "include": "string",
                               "ignore_case": "boolean"}, ["pattern"])
    op_fetch = tool("webfetch", {"url": "string", "format": "string",
                                 "timeout": "number"}, ["url"])
    jan_fetch = tool("web_fetch", {"url": "string"}, ["url"])
    jan_search = tool("web_search", {"query": "string", "count": "integer"}, ["query"])
    for offered in (op_glob, op_grep, jan_grep, op_fetch, jan_fetch, jan_search):
        assert k._inspector_project_tools([offered], "auto") == ([offered], "auto")
    assert k._inspector_project_tools([mixed_grep], "auto") == ([], "none")
    glob_call = call("glob", {"pattern": "*.txt", "path": str(tmp_path)}, "glob-1")
    jan_call = call("grep", {"pattern": "test", "path": str(tmp_path),
                             "ignore_case": True}, "jan-1")
    assert k._inspector_call_allowed(glob_call)
    assert k._inspector_call_allowed(jan_call)
    assert k._tool_call_validation_errors([jan_call], [op_grep])
    assert not k._tool_call_validation_errors([jan_call], [jan_grep])
    allowed, errors = k._phase4_partition_structured_tool_calls([glob_call, jan_call])
    assert [c["id"] for c in allowed] == ["glob-1", "jan-1"]
    assert not errors
    assert k._inspector_call_allowed(call("webfetch", {"url": "https://example.com", "format": "text"}))
    assert not k._inspector_call_allowed(call("webfetch", {"url": "file:///tmp/x"}))
    assert not k._inspector_call_allowed(call("web_fetch", {"url": "https://u:p@example.com"}))
    assert not k._inspector_call_allowed(call("web_fetch", {"url": "https://example.com", "method": "POST"}))
    assert k._inspector_call_allowed(call("web_search", {"query": "documentation", "count": 5}))
    for name in ("memory", "memory_write", "skill_write", "screenshot", "websearch",
                 "skill_list", "skill_read", "task", "execute", "todowrite", "browser"):
        assert k._inspector_project_tools([tool(name, {}, [])], "auto") == ([], "none")
        assert not k._inspector_call_allowed(call(name, {}))


def test_inspector_executor_rejects_forbidden_call(monkeypatch, tmp_path):
    k = inspector(monkeypatch, tmp_path)
    args = {"path": str(tmp_path / "changed.txt"), "content": "x"}
    payload = {"protocol_version": 1, "runtime_id": k.RUNTIME_ID, "lane_id": k.LANE_ID,
               "tool_call_id": "write-1", "tool_name": "write", "arguments": args,
               "executor_cwd": str(tmp_path), "executor_platform": "windows"}
    decision = k._phase4_executor_admission_decision(payload, expected_call=call("write", args, "write-1"))
    assert decision["outcome"] == "DENY_AND_CONTINUE"
    assert decision["reason_code"] == "INSPECTOR_READ_ONLY"
    # A stale or unbound call cannot receive fresh authority merely because
    # its operation would otherwise be eligible for inspection.
    payload.update(tool_call_id="read-1", tool_name="read",
                   arguments={"path": str(tmp_path / "source.txt")})
    decision = k._phase4_executor_admission_decision(payload)
    assert decision["outcome"] == "DENY_AND_CONTINUE"


@pytest.mark.parametrize("streamed", [False, True])
def test_inspector_stage_catalog_and_direct_answer(monkeypatch, tmp_path, streamed):
    k = inspector(monkeypatch, tmp_path, "flash")
    seen = []

    class Backend:
        async def chat(self, *, profile, tools=None, tool_choice=None, **kw):
            seen.append((tools, tool_choice))
            return {"choices": [{"message": {"role": "assistant", "content": "Answer directly."},
                                 "finish_reason": "stop"}], "usage": {}}

        async def chat_stream(self, *, profile, tools=None, tool_choice=None, **kw):
            seen.append((tools, tool_choice))
            yield {"choices": [{"delta": {"content": "Answer directly."}, "finish_reason": None}]}
            yield {"choices": [{"delta": {}, "finish_reason": "stop"}]}

    async def run():
        kernel = k.JackQwenKernel(Backend(), k.CFG)
        for offered, expected in (([READ, WRITE, SHELL], [READ]), ([SHELL], [])):
            h = [{"role": "user", "content": "Explain the design."}]
            kwargs = dict(tools=offered, tool_choice="auto", append=False)
            if streamed:
                packets = [p async for p in kernel._run_stage_streamed(h, "", "extended_initial", {}, **kwargs)]
                assert any(p["kind"] == "result" for p in packets)
            else:
                result = await kernel._run_stage(h, "", "extended_initial", {}, **kwargs)
                assert result["choices"][0]["message"]["content"] == "Answer directly."
            assert seen[-1] == (expected, "auto" if expected else "none")
    asyncio.run(run())
