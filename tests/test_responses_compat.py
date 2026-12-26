from __future__ import annotations

import asyncio
import importlib.util
import json
from pathlib import Path

import pytest
from fastapi import HTTPException

MODULE = Path(__file__).resolve().parents[1] / "jack_responses_compat.py"
spec = importlib.util.spec_from_file_location("jack_responses_compat_test", MODULE)
compat = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(compat)


def test_codex_request_mapping_preserves_client_tools_and_jack_authority_boundary():
    chat, kinds = compat._chat_body({
        "model": "jack-kernel",
        "instructions": "caller developer instructions",
        "input": [{"type": "message", "role": "user", "content": [{"type": "input_text", "text": "hello"}]}],
        "tools": [
            {"type": "function", "name": "shell_command", "parameters": {"type": "object"}},
            {"type": "custom", "name": "apply_patch"},
            {"type": "web_search"},
        ],
        "tool_choice": "auto",
        "stream": True,
    })
    assert chat["messages"][0] == {"role": "system", "content": "caller developer instructions"}
    assert chat["messages"][1] == {"role": "user", "content": "hello"}
    assert kinds == {"shell_command": "function", "apply_patch": "custom"}
    assert [tool["function"]["name"] for tool in chat["tools"]] == ["shell_command", "apply_patch"]


def test_named_responses_tool_choice_is_lowered_without_losing_exact_selection():
    chat, kinds = compat._chat_body({
        "input": "use the selected tool",
        "tools": [
            {"type": "function", "name": "alpha", "parameters": {"type": "object"}},
            {"type": "function", "name": "beta", "parameters": {"type": "object"}},
        ],
        "tool_choice": {"type": "function", "name": "beta"},
        "stream": True,
    })

    assert kinds == {"alpha": "function", "beta": "function"}
    assert chat["tool_choice"] == "required"
    assert [tool["function"]["name"] for tool in chat["tools"]] == ["beta"]

    with pytest.raises(HTTPException, match="does not match an available tool"):
        compat._chat_body({
            "input": "bad selection",
            "tools": [{"type": "function", "name": "alpha", "parameters": {"type": "object"}}],
            "tool_choice": {"type": "function", "name": "missing"},
        })


def test_plain_required_responses_tool_choice_is_preserved():
    chat, kinds = compat._chat_body({
        "input": "use a tool",
        "tools": [
            {"type": "function", "name": "alpha", "parameters": {"type": "object"}},
            {"type": "function", "name": "beta", "parameters": {"type": "object"}},
        ],
        "tool_choice": "required",
    })

    assert kinds == {"alpha": "function", "beta": "function"}
    assert chat["tool_choice"] == "required"
    assert [tool["function"]["name"] for tool in chat["tools"]] == ["alpha", "beta"]


def test_responses_forced_choice_without_supported_tools_fails_closed():
    with pytest.raises(HTTPException, match="requires at least one supported tool"):
        compat._chat_body({
            "input": "use a tool",
            "tool_choice": "required",
        })

    with pytest.raises(HTTPException, match="requires at least one supported tool"):
        compat._chat_body({
            "input": "use a tool",
            "tools": [{"type": "web_search"}],
            "tool_choice": "required",
        })

    with pytest.raises(HTTPException, match="requires at least one supported tool"):
        compat._chat_body({
            "input": "use alpha",
            "tool_choice": {"type": "function", "name": "alpha"},
        })


def test_custom_tool_round_trip_and_structured_tool_output():
    kinds = {"apply_patch": "custom"}
    item = compat._tool_item({"id": "p", "function": {"name": "apply_patch", "arguments": '{"input":"PATCH"}'}}, kinds)
    assert item["type"] == "custom_tool_call"
    assert item["input"] == "PATCH"
    chat, _ = compat._chat_body({"input": [
        {"type": "function_call", "call_id": "x", "name": "shell_command", "arguments": "{}"},
        {"type": "function_call_output", "call_id": "x", "output": {"body": [
            {"type": "input_text", "text": "line 1"}, {"type": "input_text", "text": "line 2"}
        ]}},
    ]})
    assert chat["messages"][1] == {"role": "tool", "tool_call_id": "x", "content": "line 1\nline 2"}


def test_stream_emits_live_reasoning_text_tool_call_and_required_completed_event():
    class StubCFG:
        virtual_model = "jack-kernel"

    class Kernel:
        async def stream(self, _body):
            for obj in [
                {"choices": [{"delta": {"reasoning_content": "think"}}]},
                {"choices": [{"delta": {"reasoning_content": " twice"}}]},
                {"choices": [{"delta": {"content": "OK"}}]},
                {"choices": [{"delta": {"tool_calls": [{"index": 0, "id": "c", "function": {"name": "shell_command", "arguments": "{}"}}]}}]},
                {"choices": [{"delta": {}, "finish_reason": "tool_calls"}]},
                {"usage": {"prompt_tokens": 2, "completion_tokens": 3, "total_tokens": 5}, "choices": []},
            ]:
                yield ("data: " + json.dumps(obj) + "\n\n").encode()
            yield b"data: [DONE]\n\n"

        async def _rearm_pending_tool_resume_for_messages(self, _messages):
            return None

        async def _rearm_pending_debugging_resumes_for_messages(self, _messages):
            return None

    class JK:
        CFG = StubCFG()
        KERNEL = Kernel()

    async def collect():
        events = []
        async for chunk in compat._stream(JK, {"messages": []}, {"shell_command": "function"}):
            data = next(line[6:] for line in chunk.decode().splitlines() if line.startswith("data: "))
            events.append(json.loads(data))
        return events

    events = asyncio.run(collect())
    kinds = [event["type"] for event in events]
    assert kinds.index("response.content_part.added") < kinds.index("response.reasoning_text.delta") < kinds.index("response.output_text.delta") < kinds.index("response.reasoning_text.done") < kinds.index("response.content_part.done")
    added = next(e for e in events if e["type"] == "response.content_part.added")
    done = next(e for e in events if e["type"] == "response.content_part.done")
    assert added["item_id"] == done["item_id"]
    assert added["content_index"] == done["content_index"] == 0
    assert added["part"] == {"type": "reasoning_text", "text": ""}
    assert done["part"] == {"type": "reasoning_text", "text": "think twice"}
    assert not any(kind.startswith("response.reasoning_summary") for kind in kinds)
    fragments = [e for e in events if e["type"] == "response.reasoning_text.delta"]
    assert [e["delta"] for e in fragments] == ["think", " twice"]
    assert all(e["item_id"] == added["item_id"] and e["content_index"] == 0
               and e["output_index"] == added["output_index"] for e in fragments)
    reasoning_item = next(item for item in events[-1]["response"]["output"] if item["type"] == "reasoning")
    assert reasoning_item["summary"] == []
    assert reasoning_item["content"] == [{"type": "reasoning_text", "text": "think twice"}]
    # Replayed presentation items are not new model input or authority.
    assert compat._messages({"input": [reasoning_item, {"role": "user", "content": "next"}]}) == [
        {"role": "user", "content": "next"}]
    assert "response.output_text.delta" in kinds
    # An incremental client must be able to open and append to each text
    # part without looking ahead to the final response snapshot.
    text_part = next(e for e in events if e["type"] == "response.content_part.added"
                     and e["part"]["type"] == "output_text")
    text_delta = next(e for e in events if e["type"] == "response.output_text.delta")
    text_done = next(e for e in events if e["type"] == "response.output_text.done")
    text_closed = next(e for e in events if e["type"] == "response.content_part.done"
                       and e["part"]["type"] == "output_text")
    assert text_part["part"]["text"] == ""
    assert text_delta["delta"] == text_done["text"] == text_closed["part"]["text"] == "OK"
    assert all(e["item_id"] == text_part["item_id"]
               and e["output_index"] == text_part["output_index"]
               and e["content_index"] == 0 for e in (text_delta, text_done, text_closed))
    assert events.index(text_part) < events.index(text_delta) < events.index(text_done) < events.index(text_closed)
    assert [e["sequence_number"] for e in events] == list(range(len(events)))
    # No pre-admission tool events: only the existing completed tool boundary.
    assert not any(e["type"] == "response.output_item.added"
                   and e["item"]["type"] == "function_call" for e in events)
    assert kinds[-1] == "response.completed"
    completed = events[-1]["response"]
    assert completed["output_text"] == "OK"
    assert completed["usage"]["total_tokens"] == 5
    assert any(item["type"] == "function_call" for item in completed["output"])


@pytest.mark.parametrize("fields", [("content", "reasoning_content")])
def test_stream_item_index_stays_with_item(fields):
    from types import SimpleNamespace

    async def stream(_):
        for field in fields + fields:
            payload = {"choices": [{"delta": {field: "sample"}}]}
            yield ("data: " + json.dumps(payload) + "\n\n").encode()
        yield b'data: {"choices":[{"delta":{},"finish_reason":"stop"}]}\n\n'

    async def cleanup(_):
        pass

    kernel = SimpleNamespace(stream=stream, _rearm_pending_tool_resume_for_messages=cleanup,
                             _rearm_pending_debugging_resumes_for_messages=cleanup)
    jk = SimpleNamespace(CFG=SimpleNamespace(virtual_model="test"), KERNEL=kernel)

    async def run():
        return [json.loads(next(line[6:] for line in chunk.decode().splitlines()
                                if line.startswith("data: ")))
                async for chunk in compat._stream(jk, {}, {})]

    events = asyncio.run(run())
    output = events[-1]["response"]["output"]
    expected = ["message" if field == "content" else "reasoning" for field in fields]
    assert [item["type"] for item in output] == expected
    for event in events:
        if "output_index" in event:
            item_id = event.get("item_id") or event["item"]["id"]
            assert output[event["output_index"]]["id"] == item_id


def test_responses_stream_settles_agentic_turn_on_success_and_failure():
    from types import SimpleNamespace
    from contextvars import ContextVar

    for fail in (False, True):
        active = ContextVar("response_test_active", default=None)
        failures = []

        async def stream(_chat):
            active.set("owned-turn")
            if fail:
                raise HTTPException(status_code=502, detail="synthetic")
            yield b'data: {"choices":[{"delta":{"content":"ok"},"finish_reason":"stop"}]}\n\n'

        jk = SimpleNamespace(CFG=SimpleNamespace(virtual_model="test"),
                             KERNEL=SimpleNamespace(stream=stream), AGENTIC_MODE=True,
                             _AGENTIC_ACTIVE_TURN=active, _agentic_mark_stage1_failure=failures.append)

        async def run():
            chunks = [chunk async for chunk in compat._stream(jk, {}, {})]
            assert active.get() is None
            assert failures == (["HTTPException"] if fail else [])
            assert (b"response.failed" if fail else b"response.completed") in b"".join(chunks)

        asyncio.run(run())



@pytest.mark.parametrize("call_id", [None, ""])
@pytest.mark.parametrize("kind", ["function_call_output", "custom_tool_call_output"])
def test_unlinked_historical_output_is_preserved_without_claiming_execution(call_id, kind):
    diagnostics = {}
    text = "useful historical fixture output\nsecond line"
    messages = compat._messages({
        "input": [
            {"type": "message", "role": "user", "content": "original task"},
            {"type": kind, "id": "item-not-call", "call_id": call_id, "output": text},
            {"type": "message", "role": "user", "content": "continue"},
        ],
    }, diagnostics=diagnostics)
    assert messages[0]["content"] == "original task"
    assert messages[-1]["content"] == "continue"
    # Preserve identity absence until the Kernel authenticates the task
    # frontier. An assistant message here could silently restart an old task.
    assert messages[1] == {"role": "tool", "content": text}
    assert diagnostics == {"unlinked_tool_output": 1}


@pytest.mark.parametrize("linked", [True, False])
def test_responses_tool_output_retains_safe_siblings_and_reports_opaque_parts(linked):
    blocks = [
        {"type": "input_text", "text": "before"},
        {"type": "unknown", "payload": "opaque-private-data"},
        {"type": "input_image", "image_url": "data:image/png;base64,AA=="},
        {"type": "input_image", "file_id": "unresolved-private-file"},
        {"type": "output_text", "text": "after"},
    ]
    item = {"type": "function_call_output", "id": "item-not-call",
            "output": {"body": blocks}, "is_error": True}
    if linked:
        item["call_id"] = "known-call"
    original = json.dumps(item)
    diagnostics = {}
    message = compat._messages({"input": [item]}, diagnostics=diagnostics)[0]
    assert message["role"] == "tool" and message["tool_outcome"] == "FAILED"
    assert ("tool_call_id" in message) is linked
    assert diagnostics == ({} if linked else {"unlinked_tool_output": 1})
    content = message["content"]
    assert content[0]["text"].startswith("before")
    assert "Unsupported tool output part" in content[0]["text"]
    assert content[1] == {"type": "image_url", "image_url": {"url": "data:image/png;base64,AA=="}}
    assert "Unsupported tool output part" in content[2]["text"]
    assert content[2]["text"].endswith("after")
    assert "opaque-private-data" not in str(message)
    assert "unresolved-private-file" not in str(message)
    assert json.dumps(item) == original


def test_opaque_history_limitations_are_reported_without_injecting_payloads():
    diagnostics = {}
    chat, _ = compat._chat_body({
        "previous_response_id": "opaque-private-id",
        "input": [
            {"type": "reasoning", "encrypted_content": "opaque-reasoning"},
            {"type": "compaction", "encrypted_content": "opaque-compaction"},
            {"type": "item_reference", "id": "opaque-reference"},
            {"type": "arbitrary-private-type", "data": "opaque-unknown"},
            {"type": "message", "role": "user", "content": "continue work"},
        ],
    }, diagnostics=diagnostics)
    assert chat["messages"] == [{"role": "user", "content": "continue work"}]
    assert diagnostics == {
        "compaction": 1, "item_reference": 1,
        "unsupported_history_item": 1, "previous_response_id_unresolved": 1,
    }


@pytest.mark.parametrize("stream", [False])
def test_history_limitations_are_available_on_response_headers(stream):
    from types import SimpleNamespace
    from fastapi import FastAPI

    async def no_auth(_):
        pass

    async def run(_):
        return SimpleNamespace(content="ok")

    async def generate(_):
        yield b'data: {"choices":[{"delta":{"content":"ok"}}]}\n\n'

    class Request:
        async def json(self):
            return {"input": [
                {"type": "item_reference", "id": "private-opaque-id"},
                {"type": "message", "role": "user", "content": "continue"},
            ], "stream": stream}

    diagnostics = []
    jk = SimpleNamespace(
        APP=FastAPI(), CFG=SimpleNamespace(virtual_model="jack-kernel"),
        KERNEL=SimpleNamespace(run=run, stream=generate),
        enforce_kernel_auth=no_auth, sanitize_agent_request=lambda x: x,
        _phase4_executor_context_from_request=lambda _: None,
        build_stage_system_prompt=lambda *_args: "stage",
        LOG=SimpleNamespace(warning=lambda *args: diagnostics.append(args)),
    )
    compat.register(jk)
    endpoint = next(route.endpoint for route in jk.APP.routes if route.path == "/v1/responses")
    response = asyncio.run(endpoint(Request()))
    assert response.headers["X-Jack-Responses-Limitations"] == "item_reference=1"
    assert diagnostics == [("Responses history projection limitations: %s", "item_reference=1")]
    assert "private-opaque-id" not in str(response.headers)



def test_workspace_lock_advisory_preserves_native_schemas_and_unrelated_tools():
    body = {
        "input": "edit fixture",
        "tools": [
            {"type": "function", "name": "exec_command", "description": "native shell",
             "parameters": {"type": "object", "properties": {
                 "cmd": {"type": "string"}, "shell": {"type": "string"},
                 "workdir": {"type": "string"}}, "required": ["cmd"]}},
            {"type": "custom", "name": "apply_patch", "description": "native patch"},
            {"type": "function", "name": "other", "description": "unchanged",
             "parameters": {"type": "object"}},
        ],
    }
    original = json.dumps(body)
    normal, kinds = compat._chat_body(body)
    locked, locked_kinds = compat._chat_body(body, workspace_locked=True)
    assert kinds == locked_kinds
    for i in (0, 1):
        before = normal["tools"][i]["function"]
        after = locked["tools"][i]["function"]
        assert before["parameters"] == after["parameters"]
        assert after["description"].startswith(before["description"])
    assert "absolute workdir" in locked["tools"][0]["function"]["description"]
    assert "Move to" in locked["tools"][1]["function"]["description"]
    assert locked["tools"][2] == normal["tools"][2]
    assert json.dumps(body) == original


def test_unrelated_exec_contract_and_request_metadata_do_not_enable_advisory():
    body = {"input": "hello", "workspace_locked": True, "tools": [
        {"type": "function", "name": "exec_command", "description": "custom contract",
         "parameters": {"type": "object", "properties": {"input": {"type": "string"}}}},
        {"type": "custom", "name": "apply_patch", "description": "native patch"},
    ]}
    normal, _ = compat._chat_body(body)
    locked, _ = compat._chat_body(body, workspace_locked=True)
    assert normal["tools"][0] == locked["tools"][0]
    assert normal["tools"][1]["function"]["description"].startswith("native patch")
    assert "Jack operational assistance" in normal["tools"][1]["function"]["description"]
    assert "Workspace Lock compatibility" not in normal["tools"][1]["function"]["description"]
    assert "Workspace Lock compatibility" in locked["tools"][1]["function"]["description"]


@pytest.mark.parametrize("host_locked", [False])
@pytest.mark.parametrize("stream", [False])
def test_responses_advisory_uses_bound_policy_not_body(monkeypatch, host_locked, stream):
    from types import SimpleNamespace
    from fastapi import FastAPI
    from fastapi.responses import StreamingResponse

    received = []

    async def no_auth(_):
        pass

    async def run(chat):
        received.append(chat)
        return SimpleNamespace(content="ok")

    async def generate(chat):
        received.append(chat)
        yield b'data: {"choices":[{"delta":{"content":"ok"}}]}\n\n'

    class Request:
        async def json(self):
            return {"input": "continue", "stream": stream,
                    "workspace_locked": not host_locked,
                    "tools": [{"type": "custom", "name": "apply_patch", "description": "patch"}]}

    jk = SimpleNamespace(
        APP=FastAPI(), CFG=SimpleNamespace(virtual_model="jack-kernel"),
        KERNEL=SimpleNamespace(run=run, stream=generate),
        enforce_kernel_auth=no_auth, sanitize_agent_request=lambda x: x,
        _phase4_executor_context_from_request=lambda _: None,
        build_stage_system_prompt=lambda *_args: "stage",
        _RUNTIME_PATH_POLICY=SimpleNamespace(workspace_enabled=host_locked),
    )
    compat.register(jk)
    endpoint = next(route.endpoint for route in jk.APP.routes if route.path == "/v1/responses")

    async def collect():
        response = await endpoint(Request())
        if isinstance(response, StreamingResponse):
            async for _ in response.body_iterator:
                pass

    asyncio.run(collect())
    assert len(received) == 1
    description = received[0]["tools"][0]["function"]["description"]
    assert ("Workspace Lock compatibility" in description) is host_locked



@pytest.mark.parametrize("locked", [False])
def test_native_operational_assistance_is_descriptive_and_contract_scoped(locked):
    shell = {"type": "function", "name": "exec_command", "description": "stock shell",
             "parameters": {"type": "object", "properties": {
                 "cmd": {"type": "string"}, "shell": {"type": "string"},
                 "workdir": {"type": "string"}, "login": {"type": "boolean"}}, "required": ["cmd"]}}
    patch = {"type": "custom", "name": "apply_patch", "description": "stock patch"}
    unrelated = {"type": "function", "name": "write_stdin", "description": "native process",
                 "parameters": {"type": "object"}}
    body = {"input": "edit fixture", "tools": [shell, patch, unrelated]}
    original = json.dumps(body)
    chat, kinds = compat._chat_body(body, workspace_locked=locked)
    assert kinds == {"exec_command": "function", "apply_patch": "custom", "write_stdin": "function"}
    first, second, third = [item["function"] for item in chat["tools"]]
    assert first["parameters"] == shell["parameters"]
    assert first["description"].startswith(shell["description"])
    assert "Prefer advertised structured Read, Write and Edit tools for ordinary file operations" in first["description"]
    assert "Use Bash exclusively" not in first["description"]
    assert "Set login to false." not in first["description"]
    assert second["description"].startswith(patch["description"])
    assert "context mismatch" in second["description"]
    assert "two consecutive similar failures" in second["description"]
    assert "never bypass a denied target" in second["description"]
    assert second["parameters"] == {"type": "object", "properties": {"input": {"type": "string"}},
                                    "required": ["input"], "additionalProperties": False}
    assert third == {"name": "write_stdin", "description": "native process",
                     "parameters": {"type": "object"}}
    assert json.dumps(body) == original
    assert ("Workspace Lock compatibility" in first["description"]) is locked
    assert ("Workspace Lock compatibility" in second["description"]) is locked
    again, _ = compat._chat_body(body, workspace_locked=locked)
    assert again == chat


def test_operational_assistance_does_not_annotate_unrelated_same_name_contracts():
    chat, _ = compat._chat_body({"tools": [
        {"type": "function", "name": "exec_command", "description": "different contract",
         "parameters": {"type": "object", "properties": {"cmd": {"type": "array"},
             "shell": {"type": "string"}, "workdir": {"type": "string"}}}},
        {"type": "function", "name": "apply_patch", "description": "structured patch",
         "parameters": {"type": "object"}}
    ]}, workspace_locked=True)
    assert [item["function"]["description"] for item in chat["tools"]] == [
        "different contract", "structured patch"]


def test_shell_guidance_does_not_invent_login_parameter():
    shell = {"type": "function", "name": "exec_command", "description": "stock shell",
             "parameters": {"type": "object", "properties": {
                 "cmd": {"type": "string"}, "shell": {"type": "string"},
                 "workdir": {"type": "string"}}, "required": ["cmd"]}}
    chat, _ = compat._chat_body({"tools": [shell]})
    function = chat["tools"][0]["function"]
    assert function["parameters"] == shell["parameters"]
    assert "Prefer advertised structured Read, Write and Edit tools for ordinary file operations" in function["description"]
    assert "Set login to false." not in function["description"]


@pytest.mark.parametrize("kind", ["function_call_output", "custom_tool_call_output"])
@pytest.mark.parametrize("wrapped", [False, True])
def test_audit_linked_multimodal_output(kind, wrapped):
    blocks = [
        {"type": "input_text", "text": "before"},
        {"type": "input_image", "image_url": "data:image/png;base64,AA=="},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64,AQ==", "detail": "high"}},
        {"type": "output_text", "text": "after"},
    ]
    output = {"body": blocks} if wrapped else blocks
    original = json.dumps(output)
    messages = compat._messages({"input": [{"type": kind, "call_id": "image-call", "output": output}]})
    assert messages == [{"role": "tool", "tool_call_id": "image-call", "content": [
        {"type": "text", "text": "before"},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64,AA=="}},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64,AQ==", "detail": "high"}},
        {"type": "text", "text": "after"},
    ]}]
    assert json.dumps(output) == original


@pytest.mark.parametrize("namespace", ["mcp__jack_inspector", "jack_inspector"])
def test_managed_inspector_namespace_round_trip(namespace):
    operations = ("list_directory", "find_files", "read_file", "search_file", "file_metadata")
    schema = {"type": "object", "properties": {"path": {"type": "string"}},
              "required": ["path"], "additionalProperties": False}
    body = {
        "input": "List the workspace",
        "tools": [
            {"type": "function", "name": "get_goal", "parameters": {"type": "object"}},
            {"type": "namespace", "name": namespace, "tools": [
                {"type": "function", "name": name, "parameters": schema}
                for name in operations
            ]},
            {"type": "namespace", "name": "mcp__node_repl", "tools": [
                {"type": "function", "name": "js", "parameters": {"type": "object"}, "defer_loading": True}
            ]},
        ],
    }
    chat, kinds = compat._chat_body(body, managed_inspector=True)
    assert [item["function"]["name"] for item in chat["tools"]] == [
        "get_goal", *["mcp__jack_inspector__" + name for name in operations]]
    assert chat["tools"][1]["function"]["parameters"] == schema
    alias = "mcp__jack_inspector__list_directory"
    call = {"id": "call-native", "function": {"name": alias, "arguments": '{"path":"C:\\\\Workspace"}'}}
    item = compat._tool_item(call, kinds)
    assert item["namespace"] == namespace and item["name"] == "list_directory"
    assert item["call_id"] == call["id"] and item["arguments"] == call["function"]["arguments"]
    chat2, _ = compat._chat_body({**body, "input": [
        item, {"type": "function_call_output", "call_id": "call-native", "output": "[]"}
    ]}, managed_inspector=True)
    assert chat2["messages"][0]["tool_calls"][0]["function"] == call["function"]
    assert chat2["messages"][1]["tool_call_id"] == call["id"]
    normal, _ = compat._chat_body(body)
    assert [item["function"]["name"] for item in normal["tools"]] == ["get_goal"]
    forced, _ = compat._chat_body({**body, "tool_choice": {
        "type": "function", "name": "list_directory", "namespace": namespace}},
        managed_inspector=True)
    assert forced["tool_choice"] == "required"
    assert [item["function"]["name"] for item in forced["tools"]] == [alias]


@pytest.mark.parametrize("reverse", [False, True])
def test_managed_inspector_namespace_collision_fails_closed(reverse):
    schema = {"type": "object"}
    definitions = [
        {"type": "namespace", "name": "mcp__jack_inspector", "tools": [
            {"type": "function", "name": "list_directory", "parameters": schema}]},
        {"type": "function", "name": "mcp__jack_inspector__list_directory", "parameters": schema},
    ]
    if reverse:
        definitions.reverse()
    with pytest.raises(HTTPException, match="Ambiguous Inspector tool identity"):
        compat._chat_body({"tools": definitions}, managed_inspector=True)


def test_managed_inspector_missing_or_deferred_catalog_not_invented():
    diagnostics = {}
    chat, kinds = compat._chat_body({"tools": [
        {"type": "namespace", "name": "mcp__jack_inspector", "tools": [
            {"type": "function", "name": "list_directory", "parameters": {"type": "object"},
             "defer_loading": True},
            {"type": "function", "name": "write_file", "parameters": {"type": "object"}},
            {"type": "function", "name": "read_file"},
        ]},
    ]}, managed_inspector=True, diagnostics=diagnostics)
    assert not kinds and "tools" not in chat
    assert diagnostics["inspector_catalog_missing"] == 1


def test_responses_reasoning_display_requests_do_not_change_jack_inference():
    body = {"input": "Inspect the workspace", "stream": True}
    baseline = compat._chat_body(body)
    for effort in ("none", "low", "high", "xhigh"):
        assert compat._chat_body({**body, "reasoning": {"effort": effort, "summary": "detailed"},
                                  "max_output_tokens": 1, "temperature": 0.0}) == baseline


def test_nonstream_reasoning_projection_preserves_committed_content():
    from types import SimpleNamespace
    committed = "distilled memory\n\n[Jack Tool History - Host-Recorded Receipt]\nreceipt\n\nFrozen answer\n\n[Agentic Turn ID: 1234567890123456789012]"
    result = SimpleNamespace(reasoning_content="stage one and stage two", content=committed, tool_calls=[], usage={}, finish_reason="stop")
    jk = SimpleNamespace(CFG=SimpleNamespace(virtual_model="test"))
    response = compat._nonstream(jk, result, {})
    assert response["output_text"] == committed
    assert response["output"][0]["summary"] == []
    assert response["output"][0]["content"] == [{"type": "reasoning_text", "text": result.reasoning_content}]
    assert response["output"][1]["content"][0]["text"] == committed


def test_responses_explicit_executor_outcomes_preserved_but_transport_status_is_neutral():
    import jack_responses_compat as compat
    for kind in ("function_call_output", "custom_tool_call_output"):
        def result(**fields):
            return compat._messages({"input": [{"type": kind, "call_id": "bound",
                "output": "ordinary text", **fields}]})[0]
        assert result(is_error=True)["tool_outcome"] == "FAILED"
        assert result(success=True)["tool_outcome"] == "SUCCESS"
        assert result(exit_code=1)["tool_outcome"] == "FAILED"
        assert "tool_outcome" not in result(status="completed")
        assert "tool_outcome" not in result(output={"content": "error", "is_error": True})


@pytest.mark.parametrize("mode", ["auto", "required"])
def test_allowed_tools_narrows_existing_responses_catalog(mode):
    chat, kinds = compat._chat_body({
        "input": "inspect",
        "tools": [
            {"type": "function", "name": "read", "parameters": {"type": "object"}},
            {"type": "custom", "name": "edit"},
        ],
        "tool_choice": {"type": "allowed_tools", "mode": mode,
                        "tools": [{"type": "function", "name": "read"}]},
    })
    assert kinds == {"read": "function", "edit": "custom"}
    assert chat["tool_choice"] == mode
    assert [tool["function"]["name"] for tool in chat["tools"]] == ["read"]


@pytest.mark.parametrize("selectors", [
    [{"type": "function", "name": "missing"}],
    [{"type": "custom", "name": "read"}],
    [{"type": "function", "name": "read", "namespace": "untrusted"}],
    [{"type": "web_search"}],
    [],
])
def test_required_allowed_tools_rejects_unavailable_or_empty_selection(selectors):
    with pytest.raises(HTTPException) as exc:
        compat._chat_body({
            "input": "inspect",
            "tools": [{"type": "function", "name": "read", "parameters": {"type": "object"}}],
            "tool_choice": {"type": "allowed_tools", "mode": "required", "tools": selectors},
        })
    assert exc.value.status_code == 400


def test_empty_auto_allowed_tools_does_not_restore_unrestricted_catalog():
    chat, _ = compat._chat_body({
        "input": "answer without tools",
        "tools": [{"type": "function", "name": "read", "parameters": {"type": "object"}}],
        "tool_choice": {"type": "allowed_tools", "mode": "auto", "tools": []},
    })
    assert chat["tools"] == []
    assert chat["tool_choice"] == "none"

@pytest.mark.parametrize("reason,status,detail", [
    ("length", "incomplete", "max_output_tokens"),
    ("content_filter", "incomplete", "content_filter"),
    ("unknown", "failed", None),
    (None, "failed", None),
])
def test_omni_responses_preserves_partial_output_without_false_success(reason, status, detail):
    from types import SimpleNamespace
    proposal = {"id": "not-admitted", "function": {"name": "read", "arguments": "{}"}}
    jk = SimpleNamespace(CFG=SimpleNamespace(virtual_model="test"))
    partial = "Safe partial work"
    result = SimpleNamespace(reasoning_content="", content=partial, tool_calls=[proposal],
                             usage={}, finish_reason=reason)
    plain = compat._nonstream(jk, result, {})
    async def source(_):
        yield ("data: " + json.dumps({"choices": [{"delta": {"content": partial,
                    "tool_calls": [{"index": 0, **proposal}]}, "finish_reason": reason}]})
               + "\n\n").encode()
        yield b"data: [DONE]\n\n"
    jk.KERNEL = SimpleNamespace(stream=source)
    async def run():
        return [json.loads(line[6:]) async for chunk in compat._stream(jk, {}, {})
                for line in chunk.decode().splitlines() if line.startswith("data: ")]
    events = asyncio.run(run())
    assert events[-1]["type"] == "response." + status
    assert not any(event["type"] in {"response.completed", "response.output_text.done"} for event in events)
    assert [e["sequence_number"] for e in events] == list(range(len(events)))
    opened = next(e for e in events if e["type"] == "response.content_part.added")
    closed = next(e for e in events if e["type"] == "response.content_part.done")
    assert opened["item_id"] == closed["item_id"]
    assert closed["part"]["text"] == partial
    assert "not-admitted" not in json.dumps(events)
    for value in (plain, events[-1]["response"]):
        assert value["status"] == status
        assert value["output_text"] == partial
        assert value["incomplete_details"] == ({"reason": detail} if detail else None)
        assert not any(item["type"] in {"function_call", "custom_tool_call"} for item in value["output"])
        assert "not-admitted" not in json.dumps(value)
        assert value["output"][0]["status"] == "incomplete"


@pytest.mark.parametrize("namespace", ["message_user", "multi_agent_v1", "goals", "other-service"])
def test_direct_function_namespace_preserves_identity_schema_and_continuation(namespace):
    schema = {"type": "object", "properties": {"target": {"type": "string"}},
              "required": ["target"]}
    body = {"input": "Task", "tools": [
        {"type": "function", "name": "query", "parameters": schema},
        {"type": "namespace", "name": namespace, "tools": [
            {"type": "function", "name": "query", "description": "Caller schema", "parameters": schema},
            {"type": "function", "name": "later", "parameters": schema, "defer_loading": True}]},
        {"type": "namespace", "name": "other", "tools": [
            {"type": "function", "name": "query", "parameters": schema}]},
        {"type": "web_search"},
    ]}
    chat, kinds = compat._chat_body(body)
    direct, first, second = chat["tools"]
    alias = first["function"]["name"]
    assert direct["function"]["name"] == "query"
    assert len({alias, second["function"]["name"], "query"}) == 3
    assert len(alias) <= 64 and first["function"]["parameters"] == schema
    call = {"id": "bound", "function": {"name": alias, "arguments": '{"target":"x"}'}}
    item = compat._tool_item(call, kinds)
    assert item["namespace"] == namespace and item["name"] == "query"
    assert item["call_id"] == "bound" and item["arguments"] == call["function"]["arguments"]
    continuation, _ = compat._chat_body({"input": [
        item, {"type": "function_call_output", "call_id": "bound", "output": "evidence"}]})
    assert continuation["messages"][0]["tool_calls"][0]["function"] == call["function"]
    assert continuation["messages"][1]["tool_call_id"] == "bound"
    for choice in ({"type": "function", "namespace": namespace, "name": "query"},
                   {"type": "allowed_tools", "mode": "required", "tools": [
                       {"type": "function", "namespace": namespace, "name": "query"}]}):
        narrowed, _ = compat._chat_body({**body, "tool_choice": choice})
        assert narrowed["tool_choice"] == "required"
        assert narrowed["tools"] == [first]
    # Actual checkpoint catalog owns the inverse mapping, not a later caller
    # catalog. Test the same functions used by kernel sanitize and resume.
    original = dict(kinds)
    token = compat._RESPONSE_TOOL_KINDS.set(kinds)
    try:
        sealed = compat.bind_tool_catalog(chat["tools"])
        assert compat.backend_tool_catalog(sealed) == chat["tools"]
        kinds.clear()
        kinds[alias] = "function"  # changed continuation catalog
        compat.restore_tool_catalog(sealed)
        assert kinds == original
        assert compat._tool_item(call, kinds)["namespace"] == namespace
    finally:
        compat._RESPONSE_TOOL_KINDS.reset(token)
    assert compat.bind_tool_catalog(sealed) == chat["tools"]


@pytest.mark.parametrize("reverse", [True, False])
def test_generic_namespace_collision_is_not_ambiguous_native_authority(reverse):
    schema = {"type": "object"}
    alias, _ = compat._generic_namespace_identity("goals", "query")
    tools = [{"type": "namespace", "name": "goals", "tools": [
        {"type": "function", "name": "query", "parameters": schema}]},
        {"type": "function", "name": alias, "parameters": schema}]
    if reverse:
        tools.reverse()
    with pytest.raises(HTTPException, match="Ambiguous Responses namespace tool identity"):
        compat._chat_body({"tools": tools})


def test_client_tool_search_roundtrip_loads_only_discovered_schemas():
    schema = {"type": "object", "properties": {"query": {"type": "string"}},
              "required": ["query"]}
    search = {"type": "tool_search", "execution": "client", "description": "Discover",
              "parameters": schema}
    direct = {"type": "function", "name": "read", "parameters": schema}
    deferred = {"type": "function", "name": "later", "parameters": schema, "defer_loading": True}
    body = {"input": "Task", "tools": [search, direct, deferred]}
    chat, kinds = compat._chat_body(body)
    assert [x["function"]["name"] for x in chat["tools"]] == ["tool_search", "read"]
    call = {"id": "search-1", "function": {"name": "tool_search", "arguments": '{"query":"calendar"}'}}
    wire = compat._tool_item(call, kinds)
    assert wire["type"] == "tool_search_call" and wire["execution"] == "client"
    assert wire["call_id"] == "search-1" and wire["arguments"] == {"query": "calendar"}
    definition = {"type": "namespace", "name": "mcp__calendar", "tools": [
        {"type": "function", "name": "list_events", "parameters": schema, "defer_loading": True}]}
    result = {"type": "tool_search_output", "execution": "client", "status": "completed",
              "call_id": "search-1", "tools": [definition, deferred]}
    replay, replay_kinds = compat._chat_body({**body, "input": [
        {"role": "user", "content": "Task"}, wire, result]})
    alias, kind = compat._generic_namespace_identity("mcp__calendar", "list_events")
    assert [x["function"]["name"] for x in replay["tools"]] == ["tool_search", "read", alias, "later"]
    assert replay_kinds[alias] == kind
    assert replay["messages"][1]["tool_calls"][0]["function"] == call["function"]
    assert replay["messages"][2]["tool_call_id"] == "search-1"
    assert compat._tool_item({"id": "next", "function": {"name": alias, "arguments": '{"query":"x"}'}},
                             replay_kinds)["namespace"] == "mcp__calendar"
    assert definition["tools"][0]["defer_loading"] is True
    # A transport-complete search reporting failure is evidence, not discovery.
    failed = {**result, "is_error": True}
    replay, replay_kinds = compat._chat_body({**body, "input": [
        {"role": "user", "content": "Task"}, wire, failed]})
    assert set(replay_kinds) == {"tool_search", "read"}
    assert replay["messages"][2]["tool_outcome"] == "FAILED"
    assert replay["messages"][2]["content"] == compat._search_result_content(result)
    unbound, _ = compat._chat_body({**body, "input": [result, {"role": "user", "content": "new"}]})
    assert [x["function"]["name"] for x in unbound["tools"]] == ["tool_search", "read"]
    unsupported, _ = compat._chat_body(body, allow_client_tool_search=False)
    assert "tool_search" not in [x["function"]["name"] for x in unsupported["tools"]]


def test_client_search_resume_uses_only_owned_accepted_results_and_keeps_predecessor():
    from types import SimpleNamespace
    schema = {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}
    chat, kinds = compat._chat_body({"input": "Task", "tools": [
        {"type": "tool_search", "execution": "client", "parameters": schema},
        {"type": "function", "name": "read", "parameters": schema}]})
    token = compat._RESPONSE_TOOL_KINDS.set(kinds)
    try:
        original = compat.bind_tool_catalog(chat["tools"])
        call = {"id": "search-1", "function": {"name": "tool_search", "arguments": '{"query":"calendar"}'}}
        discovered = {"type": "function", "name": "calendar", "parameters": schema, "defer_loading": True}
        result = {"type": "tool_search_output", "execution": "client", "status": "completed",
                  "tools": [discovered, {"type": "function", "name": "read", "parameters": {}}]}
        accepted = {"tool_call_id": "search-1", "content": compat._search_result_content(result)}
        state = SimpleNamespace(tools=original, tool_choice="auto",
            expected_tool_call_ids=("search-1",), history=[{"tool_calls": [call]}],
            accepted_tool_results=(accepted,))
        expanded = compat.resumed_tool_catalog(state)
        assert len(original) == 2 and len(expanded) == 3
        assert expanded[:2] == original
        assert expanded[2]["function"]["name"] == "calendar"
        assert kinds["calendar"] == "function"
        assert compat.resumed_tool_catalog(state) == expanded
        state.tool_choice = "required"
        assert compat.resumed_tool_catalog(state) is original
        state.tool_choice = "auto"
        state.accepted_tool_results = ({**accepted, "tool_call_id": "other"},)
        assert compat.resumed_tool_catalog(state) is original
        state.accepted_tool_results = ({**accepted, "_jack_internal_tool_failed": True},)
        assert compat.resumed_tool_catalog(state) is original
        # The real ingress projection must preserve the signal consumed by
        # the existing accepted-result normalizer, including conflicts.
        for signals in ({"is_error": True}, {"success": False},
                        {"tool_outcome": "FAILED", "success": True},
                        {"details": {"exitCode": 1}}):
            reported = compat._messages({"input": [
                {**result, "call_id": "search-1", **signals}]})[0]
            assert reported["tool_outcome"] == "FAILED"
            assert reported["content"] == accepted["content"]
            state.accepted_tool_results = ({**accepted,
                "_jack_tool_outcome": reported["tool_outcome"]},)
            assert compat.resumed_tool_catalog(state) is original
        for signals in ({}, {"success": True}):
            reported = compat._messages({"input": [
                {**result, "call_id": "search-1", **signals}]})[0]
            assert reported.get("tool_outcome", "UNKNOWN") == (
                "SUCCESS" if signals else "UNKNOWN")
            state.accepted_tool_results = ({**accepted,
                "_jack_tool_outcome": reported.get("tool_outcome", "UNKNOWN")},)
            assert compat.resumed_tool_catalog(state) == expanded
    finally:
        compat._RESPONSE_TOOL_KINDS.reset(token)



def test_client_search_resume_preserves_initial_direct_caller_restrictions():
    from types import SimpleNamespace

    schema = {"type": "object"}
    search = {"type": "tool_search", "execution": "client", "parameters": schema}
    denied = {"type": "function", "name": "restricted", "parameters": schema,
              "allowed_callers": ["code_mode"]}
    member = {"type": "function", "name": "lookup", "parameters": schema}
    denied_namespace = {"type": "namespace", "name": "restricted_service",
                        "allowed_callers": ["code_mode"], "tools": [member]}
    allowed_namespace = {"type": "namespace", "name": "other_service", "tools": [member]}
    sibling = {"type": "function", "name": "sibling", "parameters": schema}
    original_chat, original_kinds = compat._chat_body({"input": "Task",
        "tools": [search, denied, denied_namespace]})
    token = compat._RESPONSE_TOOL_KINDS.set(original_kinds)
    try:
        owned = compat.bind_tool_catalog(original_chat["tools"])
        assert compat.backend_tool_catalog(owned) == original_chat["tools"]
    finally:
        compat._RESPONSE_TOOL_KINDS.reset(token)

    # Simulate detached serialized checkpoint and a replacement request's
    # catalog without the old restrictions. Accepted discovery may omit them.
    owned = json.loads(json.dumps(owned))
    frozen = json.dumps(owned)
    call = {"id": "search", "function": {"name": "tool_search", "arguments": "{}"}}
    result = {"type": "tool_search_output", "execution": "client", "status": "completed",
              "tools": [{k: v for k, v in denied.items() if k != "allowed_callers"},
                        {k: v for k, v in denied_namespace.items() if k != "allowed_callers"},
                        sibling, allowed_namespace]}
    accepted = {"tool_call_id": "search", "content": compat._search_result_content(result)}
    state = SimpleNamespace(tools=owned, tool_choice="auto",
        expected_tool_call_ids=("search",), history=[{"tool_calls": [call]}],
        accepted_tool_results=(accepted,))
    _, replacement_kinds = compat._chat_body({"input": "Task continuation"})
    token = compat._RESPONSE_TOOL_KINDS.set(replacement_kinds)
    try:
        compat.restore_tool_catalog(state.tools)
        expanded = compat.resumed_tool_catalog(state)
        allowed_alias, _ = compat._generic_namespace_identity("other_service", "lookup")
        denied_alias, _ = compat._generic_namespace_identity("restricted_service", "lookup")
        assert [t["function"]["name"] for t in expanded] == ["tool_search", "sibling", allowed_alias]
        assert "restricted" not in replacement_kinds and denied_alias not in replacement_kinds
        assert compat.bind_tool_catalog(expanded) == expanded
        assert compat.resumed_tool_catalog(state) == expanded
        assert json.dumps(owned) == frozen
        assert json.loads(accepted["content"])["tools"] == result["tools"]
        assert all(compat._SEARCH_RESTRICTIONS_FIELD not in t
                   for t in compat.backend_tool_catalog(expanded))
    finally:
        compat._RESPONSE_TOOL_KINDS.reset(token)

    # Public Chat Completions may not manufacture adapter-owned metadata.
    assert compat.bind_tool_catalog(owned) == original_chat["tools"]


def test_client_search_argument_object_replay_matches_owned_canonical_query():
    raw = '{ "query" : "calendar list", "limit" : 2 }'
    token = compat._RESPONSE_TOOL_KINDS.set({"tool_search": compat._CLIENT_SEARCH_KIND})
    try:
        owned = compat.canonical_client_search_arguments("tool_search", raw)
        assert owned == '{"limit":2,"query":"calendar list"}'
        call = {"id": "bound", "function": {"name": "tool_search", "arguments": owned}}
        wire = compat._tool_item(call, {"tool_search": compat._CLIENT_SEARCH_KIND})
        replay = compat._messages({"input": [wire]})
        assert replay[0]["tool_calls"][0]["function"] == call["function"]
        assert compat.canonical_client_search_arguments("exec_command", raw) == raw
    finally:
        compat._RESPONSE_TOOL_KINDS.reset(token)
    assert compat.canonical_client_search_arguments("tool_search", raw) == raw


def test_native_discovery_hint_requires_exact_backend_projection():
    schema = {"type": "object", "properties": {"query": {"type": "string"}}}
    chat, kinds = compat._chat_body({"tools": [
        {"type": "tool_search", "execution": "client", "parameters": schema}
    ]})
    token = compat._RESPONSE_TOOL_KINDS.set(kinds)
    try:
        bound = compat.bind_tool_catalog(chat["tools"])
    finally:
        compat._RESPONSE_TOOL_KINDS.reset(token)
    projected = compat.backend_tool_catalog(bound)
    assert compat.bound_client_search_available(bound, projected=projected)
    assert not compat.bound_client_search_available(projected, projected=projected)
    assert not compat.bound_client_search_available(bound, projected=[])
    assert not compat.bound_client_search_available(bound, projected=projected, choice="required")
    modified = [{"type": "function", "function": {**projected[0]["function"],
                 "parameters": {"type": "object"}}}]
    assert not compat.bound_client_search_available(bound, projected=modified)


def test_search_result_model_projection_names_exact_callable_without_losing_evidence():
    schema = {"type": "object", "properties": {"query": {"type": "string"}}}
    function = {"type": "function", "name": "list_events", "description": "List events",
                "parameters": schema, "defer_loading": True}
    definition = {"type": "namespace", "name": "mcp__calendar", "description": "Calendar tools",
                  "tools": [function]}
    body = {"tools": [{"type": "tool_search", "execution": "client", "parameters": schema}],
            "input": [{"role": "user", "content": "Task"},
                      {"type": "tool_search_call", "call_id": "search-1", "execution": "client",
                       "arguments": {"query": "calendar"}},
                      {"type": "tool_search_output", "call_id": "search-1", "execution": "client",
                       "status": "completed", "tools": [definition]}]}
    chat, kinds = compat._chat_body(body)
    token = compat._RESPONSE_TOOL_KINDS.set(kinds)
    try:
        bound = compat.bind_tool_catalog(chat["tools"])
    finally:
        compat._RESPONSE_TOOL_KINDS.reset(token)
    wire = compat.backend_tool_catalog(bound)
    alias, _ = compat._generic_namespace_identity("mcp__calendar", "list_events")
    original = json.dumps(chat["messages"])
    projected = compat.project_search_results_for_backend(
        chat["messages"], bound, {"tools": wire, "tool_choice": "auto"})
    answer = json.loads(projected[-1]["content"])["tools"][0]
    assert answer["description"] == "Calendar tools"
    assert answer["tools"][0] == {"type": "function", "name": "list_events", "defer_loading": True,
                                   "jack_callable_name": alias,
                                   "jack_schema": "Use the advertised callable schema."}
    assert projected[:-1] == chat["messages"][:-1]
    assert projected[-1]["tool_call_id"] == "search-1"
    assert json.dumps(chat["messages"]) == original
    assert wire[-1]["function"]["parameters"] == schema
    # No new binding, even where a native name resembles an available schema.
    for surface in ({"tools": wire[:1], "tool_choice": "auto"},
                    {"tools": wire, "tool_choice": "required"},
                    {"tools": [wire[0], {**wire[1], "function": {**wire[1]["function"],
                                                               "parameters": {"type": "object"}}}]}):
        assert compat.project_search_results_for_backend(chat["messages"], bound, surface) == chat["messages"]
    assert compat.project_search_results_for_backend(chat["messages"], wire, {"tools": wire}) == chat["messages"]
    assert compat.project_search_results_for_backend(chat["messages"][-1:], bound, {"tools": wire}) == chat["messages"][-1:]


def test_direct_caller_restrictions_preserve_authorized_siblings_and_exact_identity():
    schema = {"type": "object", "properties": {"query": {"type": "string"}}}
    direct = {"type": "function", "name": "query", "parameters": schema}
    program_only = {"type": "function", "name": "run_program", "parameters": schema,
                    "allowed_callers": ["code_mode"]}
    member = {"type": "function", "name": "query", "parameters": schema}
    definitions = [
        direct, program_only,
        {"type": "custom", "name": "program_patch", "allowed_callers": []},
        {"type": "namespace", "name": "program_only", "tools": [
            {**member, "allowed_callers": ["code_mode"]}]},
        {"type": "namespace", "name": "direct_service", "tools": [
            {**member, "allowed_callers": ["direct", "code_mode"]}]},
        {"type": "namespace", "name": "program_namespace", "allowed_callers": ["code_mode"],
         "tools": [member]},
    ]
    diagnostics = {}
    chat, kinds = compat._chat_body({"tools": definitions}, diagnostics=diagnostics)
    alias, identity = compat._generic_namespace_identity("direct_service", "query")
    assert [x["function"]["name"] for x in chat["tools"]] == ["query", alias]
    assert kinds == {"query": "function", alias: identity}
    assert diagnostics["direct_caller_restricted"] == 4
    assert chat["tools"][1]["function"]["parameters"] == schema
    item = compat._tool_item({"id": "owned", "function": {"name": alias, "arguments": "{}"}}, kinds)
    assert item["namespace"] == "direct_service" and item["name"] == "query"
    with pytest.raises(HTTPException):
        compat._chat_body({"tools": definitions,
                           "tool_choice": {"type": "function", "name": "run_program"}})


def test_current_direct_restriction_outranks_replayed_discovery():
    schema = {"type": "object"}
    previous = {"type": "function", "name": "lookup", "parameters": schema,
                "defer_loading": True, "allowed_callers": ["direct"]}
    member = {"type": "function", "name": "lookup", "parameters": schema,
              "allowed_callers": ["direct"]}
    service = {"type": "namespace", "name": "service", "tools": [member]}
    other = {"type": "namespace", "name": "other", "tools": [member]}
    call = {"type": "tool_search_call", "execution": "client", "call_id": "old",
            "arguments": {"query": "lookup"}}
    result = {"type": "tool_search_output", "execution": "client", "status": "completed",
              "call_id": "old", "tools": [previous, service, other]}
    body = {"input": [call, result, {"role": "user", "content": "New task"}], "tools": [
        {"type": "tool_search", "execution": "client", "parameters": schema},
        {**previous, "allowed_callers": ["code_mode"]},
        {**service, "tools": [{**member, "allowed_callers": ["code_mode"]}]},
    ]}
    chat, kinds = compat._chat_body(body)
    other_alias, other_identity = compat._generic_namespace_identity("other", "lookup")
    assert [x["function"]["name"] for x in chat["tools"]] == ["tool_search", other_alias]
    assert kinds == {"tool_search": compat._CLIENT_SEARCH_KIND, other_alias: other_identity}
    # Historical evidence remains exact and unmodified; only exposure is restricted.
    assert json.loads(chat["messages"][1]["content"])["tools"] == result["tools"]


def test_restricted_search_does_not_activate_deferral_of_direct_tools():
    schema = {"type": "object"}
    diagnostics = {}
    chat, kinds = compat._chat_body({"tools": [
        {"type": "tool_search", "execution": "client", "parameters": schema,
         "allowed_callers": ["code_mode"]},
        {"type": "function", "name": "lookup", "parameters": schema,
         "allowed_callers": ["direct"], "defer_loading": True},
    ]}, diagnostics=diagnostics)
    assert [x["function"]["name"] for x in chat["tools"]] == ["lookup"]
    assert kinds == {"lookup": "function"}
    assert diagnostics["tool_search_unsupported"] == 1


@pytest.mark.parametrize("namespaced", [False, True])
def test_current_deferred_schema_change_requires_matching_search_evidence(namespaced):
    previous_schema = {"type": "object", "properties": {"old": {"type": "string"}}}
    current_schema = {"type": "object", "properties": {"new": {"type": "string"}}}
    member = {"type": "function", "name": "lookup", "parameters": previous_schema,
              "defer_loading": True}
    updated = {**member, "parameters": current_schema}
    if namespaced:
        previous = {"type": "namespace", "name": "service", "tools": [member]}
        current = {**previous, "tools": [updated]}
        alias, identity = compat._generic_namespace_identity("service", "lookup")
    else:
        previous, current = member, updated
        alias, identity = "lookup", "function"
    sibling = {"type": "function", "name": "other", "parameters": {"type": "object"}}

    def exchange(call_id, definitions):
        return [{"type": "tool_search_call", "execution": "client", "call_id": call_id,
                 "arguments": {"query": "lookup"}},
                {"type": "tool_search_output", "execution": "client", "status": "completed",
                 "call_id": call_id, "tools": definitions}]

    history = exchange("old", [previous, sibling])
    search = {"type": "tool_search", "execution": "client", "parameters": {"type": "object"}}
    body = {"tools": [search, current], "input": history + [{"role": "user", "content": "New task"}]}
    diagnostics = {}
    chat, kinds = compat._chat_body(body, diagnostics=diagnostics)
    assert [t["function"]["name"] for t in chat["tools"]] == ["tool_search", "other"]
    assert alias not in kinds
    assert diagnostics["stale_discovery_definition"] == 1
    assert json.loads(chat["messages"][1]["content"])["tools"] == [previous, sibling]

    # Matching new discovery can be retained; neither the stale nor the new
    # historical response is rewritten.
    fresh = {**body, "input": history + exchange("new", [current]) + body["input"][-1:]}
    chat, kinds = compat._chat_body(fresh)
    assert kinds[alias] == identity
    assert [t["function"]["name"] for t in chat["tools"]] == ["tool_search", alias, "other"]
    assert chat["tools"][1]["function"]["parameters"] == current_schema
    assert json.loads(chat["messages"][1]["content"])["tools"] == [previous, sibling]
    assert json.loads(chat["messages"][3]["content"])["tools"] == [current]

    # Unchanged definitions and a non-enumerating native search remain usable.
    for catalog in ([search, previous], [search]):
        chat, kinds = compat._chat_body({**body, "tools": catalog})
        assert kinds[alias] == identity
        assert chat["tools"][1]["function"]["parameters"] == previous_schema


def test_current_deferred_custom_identity_does_not_reactivate_old_function():
    previous = {"type": "function", "name": "lookup", "parameters": {"type": "object"}}
    body = {"tools": [
        {"type": "tool_search", "execution": "client", "parameters": {"type": "object"}},
        {"type": "custom", "name": "lookup", "defer_loading": True},
    ], "input": [
        {"type": "tool_search_call", "execution": "client", "call_id": "old",
         "arguments": {"query": "lookup"}},
        {"type": "tool_search_output", "execution": "client", "status": "completed",
         "call_id": "old", "tools": [previous]},
    ]}
    diagnostics = {}
    chat, kinds = compat._chat_body(body, diagnostics=diagnostics)
    assert "lookup" not in kinds
    assert [t["function"]["name"] for t in chat["tools"]] == ["tool_search"]
    assert diagnostics["stale_discovery_definition"] == 1
    assert json.loads(chat["messages"][1]["content"])["tools"] == [previous]


def test_opaque_search_replay_refreshes_sequential_schema_without_losing_siblings():
    lookup = {"type": "function", "name": "lookup", "parameters": {"type": "object"}}
    updated = {**lookup, "parameters": {"type": "object", "required": ["id"],
                                       "properties": {"id": {"type": "string"}}}}
    sibling = {**lookup, "name": "other"}
    search = {"type": "tool_search", "execution": "client", "parameters": {"type": "object"}}

    def call(call_id):
        return {"type": "tool_search_call", "execution": "client", "call_id": call_id,
                "arguments": {"query": "lookup"}}

    def result(call_id, definitions, status="completed"):
        return {"type": "tool_search_output", "execution": "client", "call_id": call_id,
                "status": status, "tools": definitions}

    history = [call("first"), result("first", [lookup, sibling]),
               call("second"), result("second", [updated]),
               call("failed"), result("failed", [lookup], status="failed"),
               call("empty"), result("empty", [])]
    chat, kinds = compat._chat_body({"tools": [search], "input": history})
    assert [x["function"]["name"] for x in chat["tools"]] == ["tool_search", "lookup", "other"]
    assert chat["tools"][1]["function"]["parameters"] == updated["parameters"]
    assert json.loads(chat["messages"][1]["content"])["tools"] == [lookup, sibling]
    assert json.loads(chat["messages"][3]["content"])["tools"] == [updated]

    # Explicit failure cannot revoke a prior successful observation or activate
    # a new schema, even when the enclosing transport reports completion.
    history += [call("reported-failure"), {**result("reported-failure", [
        lookup, {**lookup, "name": "unconfirmed"}]), "success": False}]
    chat, kinds = compat._chat_body({"tools": [search], "input": history})
    assert set(kinds) == {"tool_search", "lookup", "other"}
    assert chat["tools"][1]["function"]["parameters"] == updated["parameters"]
    assert chat["messages"][-1]["tool_outcome"] == "FAILED"

    denied = {**updated, "allowed_callers": ["code_mode"]}
    history += [call("restricted"), result("restricted", [denied])]
    chat, kinds = compat._chat_body({"tools": [search], "input": history})
    assert set(kinds) == {"tool_search", "other"}
    history += [call("restored"), result("restored", [updated])]
    chat, kinds = compat._chat_body({"tools": [search], "input": history})
    assert chat["tools"][1]["function"]["parameters"] == updated["parameters"]


@pytest.mark.parametrize("reverse", [False, True])
def test_overlapping_search_replay_does_not_select_conflicting_schema_by_arrival(reverse):
    old = {"type": "function", "name": "lookup", "parameters": {"type": "object"}}
    new = {**old, "parameters": {"type": "object", "properties": {"id": {"type": "string"}}}}
    sibling = {**old, "name": "other"}
    calls = [{"type": "tool_search_call", "execution": "client", "call_id": cid,
              "arguments": {"query": "lookup"}} for cid in ("first", "second")]
    results = [{"type": "tool_search_output", "execution": "client", "status": "completed",
                "call_id": cid, "tools": defs} for cid, defs in
               (("first", [old, sibling]), ("second", [new]))]
    if reverse:
        results.reverse()
    body = {"tools": [{"type": "tool_search", "execution": "client", "parameters": {"type": "object"}}],
            "input": calls + results}
    diagnostics = {}
    chat, kinds = compat._chat_body(body, diagnostics=diagnostics)
    assert set(kinds) == {"tool_search", "other"}
    assert diagnostics["ambiguous_discovery_definition"] == 1
    assert chat["tools"][-1]["function"]["name"] == "other"
    assert json.loads(chat["messages"][1]["content"])["tools"] == results[0]["tools"]


@pytest.mark.parametrize("reverse", [False, True])
def test_parallel_accepted_search_reconciles_new_definitions_without_replacing_owned(reverse):
    from types import SimpleNamespace
    schema = {"type": "object"}
    chat, kinds = compat._chat_body({"tools": [
        {"type": "tool_search", "execution": "client", "parameters": schema},
        {"type": "function", "name": "owned", "parameters": schema}]})
    token = compat._RESPONSE_TOOL_KINDS.set(kinds)
    try:
        original = compat.bind_tool_catalog(chat["tools"])
        old = {"type": "function", "name": "lookup", "parameters": schema}
        new = {**old, "parameters": {"type": "object", "properties": {"id": {"type": "string"}}}}
        denied = {**old, "name": "restricted", "allowed_callers": ["code_mode"]}
        allowed = {**old, "name": "restricted"}
        sibling = {**old, "name": "other"}
        replaced = {**new, "name": "owned"}
        calls = [{"id": cid, "function": {"name": "tool_search", "arguments": "{}"}}
                 for cid in ("first", "second")]
        accepted = [{"tool_call_id": cid, "content": compat._search_result_content({
            "type": "tool_search_output", "execution": "client", "status": "completed",
            "tools": defs})} for cid, defs in
            (("first", [old, denied, replaced]), ("second", [new, allowed, sibling]))]
        if reverse:
            accepted.reverse()
        state = SimpleNamespace(tools=original, tool_choice="auto",
            expected_tool_call_ids=("first", "second"), history=[{"tool_calls": calls}],
            accepted_tool_results=tuple(accepted))
        frozen = json.dumps(original)
        expanded = compat.resumed_tool_catalog(state)
        assert expanded[:2] == original
        assert [t["function"]["name"] for t in expanded] == ["tool_search", "owned", "other"]
        assert set(kinds) == {"tool_search", "owned", "other"}
        assert json.dumps(state.tools) == frozen
    finally:
        compat._RESPONSE_TOOL_KINDS.reset(token)


def test_responses_forwards_keepalive_without_dropping_coalesced_events():
    from types import SimpleNamespace

    async def source(_chat):
        yield b': jack-keepalive\n\ndata: {"choices":[{"delta":{"content":"hello"},"finish_reason":"stop"}]}\n\n'
        yield b"data: [DONE]\n\n"

    jk = SimpleNamespace(CFG=SimpleNamespace(virtual_model="test-model"),
                         KERNEL=SimpleNamespace(stream=source))

    async def run():
        return [chunk async for chunk in compat._stream(jk, {}, {})]

    chunks = asyncio.run(run())
    assert b": jack-keepalive\n\n" in chunks
    events = [json.loads(line[6:]) for chunk in chunks
              for line in chunk.decode().splitlines() if line.startswith("data: ")]
    assert [e["sequence_number"] for e in events] == list(range(len(events)))
    assert [e["delta"] for e in events if e["type"] == "response.output_text.delta"] == ["hello"]
    assert events[-1]["type"] == "response.completed"


def test_responses_effort_lowering_requires_host_selection():
    body = {"input": "Inspect", "reasoning": {"effort": "low", "summary": "detailed"}}
    ordinary, _ = compat._chat_body(body)
    delegated, _ = compat._chat_body(body, caller_reasoning_effort=True)
    assert "reasoning_effort" not in ordinary
    assert delegated == {**ordinary, "reasoning_effort": "low"}
    assert "reasoning_effort" not in compat._chat_body({"input": "Inspect"}, caller_reasoning_effort=True)[0]
