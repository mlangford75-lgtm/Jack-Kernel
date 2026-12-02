from __future__ import annotations

import asyncio
import copy
import json

import pytest

import jack_kernel as kernel
import jack_path_policy as path_policy


HOST_ENV = {
    "SystemRoot": r"C:\Windows",
    "WINDIR": r"C:\Windows",
    "SystemDrive": "C:",
    "USERPROFILE": r"C:\Users\Operator",
}


@pytest.fixture(autouse=True)
def phase4_policy():
    original = kernel._RUNTIME_PATH_POLICY
    kernel._RUNTIME_PATH_POLICY = path_policy.build_runtime_path_policy(
        runtime_id=kernel.RUNTIME_ID,
        lane_id=kernel.LANE_ID,
        raw_json=json.dumps(
            {
                "version": 1,
                "workspace_root": r"D:\Projects\Jack",
                "never_paths": [],
            }
        ),
        host_environment=HOST_ENV,
    )
    yield
    kernel._RUNTIME_PATH_POLICY = original


def call(call_id, name, arguments):
    return {
        "id": call_id,
        "type": "function",
        "function": {
            "name": name,
            "arguments": json.dumps(arguments),
        },
    }


def active_tool_stage():
    if kernel.ULTRA_MODE:
        return "extended_synthesis"
    if kernel.AGENTIC_MODE:
        return "extended_initial"
    if kernel.CODE_DEBUGGING_MODE:
        return kernel._debugging_stage_key(1)
    return "thesis"


def stage_data(calls, *, reasoning="useful batch reasoning"):
    return {
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": "",
                    "reasoning_content": reasoning,
                    "tool_calls": copy.deepcopy(calls),
                },
                "finish_reason": "tool_calls",
            }
        ],
        "usage": {
            "prompt_tokens": 1,
            "completion_tokens": 1,
            "total_tokens": 2,
        },
    }


def tools():
    return [
        {
            "type": "function",
            "function": {
                "name": "read",
                "description": "Read a file",
                "parameters": {
                    "type": "object",
                    "properties": {"path": {"type": "string"}},
                    "required": ["path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "bash",
                "description": "Run a command",
                "parameters": {
                    "type": "object",
                    "properties": {"command": {"type": "string"}},
                    "required": ["command"],
                },
            },
        },
    ]




def executor_context():
    return kernel.Phase4ExecutorRequestContext(
        protocol_version=1,
        runtime_id=kernel.RUNTIME_ID,
        lane_id=kernel.LANE_ID,
        cwd=r"D:\Projects\Jack",
        platform="win32",
        adapter="test",
    )


def test_partition_preserves_safe_sibling_order_and_ids():
    calls = [
        call("call-safe-a", "read", {"path": r"D:\Projects\Jack\a.txt"}),
        call("call-denied", "read", {"path": r"D:\Outside\secret.txt"}),
        call("call-safe-b", "bash", {"command": "git status"}),
    ]

    token = kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.set(executor_context())
    try:
        allowed, errors = kernel._phase4_partition_structured_tool_calls(calls)
    finally:
        kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.reset(token)

    assert [item["id"] for item in allowed] == [
        "call-safe-a",
        "call-safe-b",
    ]
    assert len(errors) == 1
    assert r"D:\Outside" not in errors[0]


def test_positive_never_sibling_hard_interrupts_before_subset_release():
    original = kernel._RUNTIME_PATH_POLICY
    kernel._RUNTIME_PATH_POLICY = path_policy.build_runtime_path_policy(
        runtime_id=kernel.RUNTIME_ID,
        lane_id=kernel.LANE_ID,
        raw_json=json.dumps(
            {
                "version": 1,
                "workspace_root": None,
                "never_paths": [],
            }
        ),
        host_environment=HOST_ENV,
    )
    calls = [
        call("call-safe", "read", {"path": r"D:\Ordinary\a.txt"}),
        call(
            "call-never",
            "read",
            {"path": r"C:\Boot\BCD"},
        ),
    ]

    try:
        with pytest.raises(kernel.Phase4RestrictedPathInterrupt):
            kernel._phase4_partition_structured_tool_calls(calls)
    finally:
        kernel._RUNTIME_PATH_POLICY = original


class FakeBackend:
    def __init__(self, *responses):
        self.responses = list(responses)

    async def chat(self, **kwargs):
        if not self.responses:
            raise AssertionError("FakeBackend ran out of responses")
        return copy.deepcopy(self.responses.pop(0))


def test_nonstream_stage_keeps_safe_sibling_and_defers_denied_notice():
    calls = [
        call(
            "call-safe",
            "read",
            {"path": r"D:\Projects\Jack\README.md"},
        ),
        call(
            "call-denied",
            "read",
            {"path": r"D:\Outside\secret.txt"},
        ),
    ]
    jack = kernel.JackQwenKernel(
        FakeBackend(stage_data(calls)),
        kernel.CFG,
    )
    usage = {
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
    }

    result = asyncio.run(
        jack._run_stage(
            [{"role": "user", "content": "Read both."}],
            "",
            active_tool_stage(),
            usage,
            tools=tools(),
            tool_choice="auto",
            append=False,
        )
    )
    message = result["choices"][0]["message"]

    assert [item["id"] for item in message["tool_calls"]] == ["call-safe"]
    deferred = message["_jack_phase4_deferred_tool_rejection_errors"]
    assert len(deferred) == 1
    assert r"D:\Outside" not in deferred[0]


def test_checkpoint_tracks_only_authorized_ids_and_deferred_denial():
    calls = [
        call(
            "call-safe",
            "read",
            {"path": r"D:\Projects\Jack\README.md"},
        ),
        call(
            "call-denied",
            "read",
            {"path": r"D:\Outside\secret.txt"},
        ),
    ]
    jack = kernel.JackQwenKernel(
        FakeBackend(stage_data(calls)),
        kernel.CFG,
    )
    usage = {
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
    }

    # Exercise the real production sequence: model proposal -> host Phase-4
    # partition -> checkpoint registration. The withheld provenance assertion must
    # therefore be earned by Jack's partitioning, not fabricated by the fixture.
    token = kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.set(executor_context())
    try:
        data = asyncio.run(
            jack._run_stage(
                [{"role": "user", "content": "Read both."}],
                "",
                active_tool_stage(),
                usage,
                tools=tools(),
                tool_choice="auto",
                append=False,
            )
        )
    finally:
        kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.reset(token)

    message = data["choices"][0]["message"]
    assert [item["id"] for item in message["tool_calls"]] == ["call-safe"]
    assert message["_jack_phase4_withheld_tool_call_ids"] == ["call-denied"]
    assert len(message["_jack_phase4_deferred_tool_rejection_errors"]) == 1

    result = asyncio.run(
        jack._register_stage_tool_resume(
            stage_key=active_tool_stage(),
            history=[{"role": "user", "content": "Read both."}],
            secondary_system="",
            usage=usage,
            tools=tools(),
            tool_choice="auto",
            data=data,
        )
    )

    assert [item["id"] for item in result.tool_calls] == ["call-safe"]

    state = jack._pending_tool_resumes["call-safe"]
    assert state.expected_tool_call_ids == ("call-safe",)
    assert state.withheld_tool_call_ids == ("call-denied",)
    assert len(state.deferred_tool_rejection_errors) == 1
    assert set(jack._pending_tool_resumes) == {"call-safe"}


def test_resume_history_orders_safe_result_before_host_denial_notice():
    jack = kernel.JackQwenKernel(FakeBackend(), kernel.CFG)
    state = kernel.PendingToolResume(
        resume_id="resume",
        stage_key=active_tool_stage(),
        history=[
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    call(
                        "call-safe",
                        "read",
                        {"path": r"D:\Projects\Jack\README.md"},
                    )
                ],
            }
        ],
        secondary_system="",
        usage={},
        tools=tools(),
        tool_choice="auto",
        expected_tool_call_ids=("call-safe",),
        created_at=0.0,
        deferred_tool_rejection_errors=(
            "tool call 1: host-owned Phase-4 path policy denied "
            "the represented filesystem target",
        ),
    )

    history = jack._pending_tool_resume_history(
        state,
        [
            {
                "role": "tool",
                "tool_call_id": "call-safe",
                "content": "safe-result",
            }
        ],
    )

    assert history[-2]["role"] == "tool"
    assert history[-2]["tool_call_id"] == "call-safe"
    assert history[-1]["role"] == "user"
    assert history[-1]["_jack_internal_tool_validation_rejection"] is True
    assert "Execution evidence: NONE" in history[-1]["content"]


def test_resume_rejects_extra_result_for_withheld_sibling():
    jack = kernel.JackQwenKernel(FakeBackend(), kernel.CFG)
    state = kernel.PendingToolResume(
        resume_id="resume",
        stage_key=active_tool_stage(),
        history=[],
        secondary_system="",
        usage={},
        tools=tools(),
        tool_choice="auto",
        expected_tool_call_ids=("call-safe",),
        created_at=10**12,
        withheld_tool_call_ids=("call-denied",),
    )
    state.history.append({"role": "assistant", "content": "", "tool_calls": [
        call("call-safe", "read", {"path": r"D:\Projects\Jack\README.md"})
    ]})
    jack._pending_authority.register(state)
    jack._pending_tool_resumes["call-safe"] = state

    messages = [
        {
            "role": "tool",
            "tool_call_id": "call-safe",
            "content": "ok",
        },
        {
            "role": "tool",
            "tool_call_id": "call-denied",
            "content": "should never exist",
        },
    ]

    with pytest.raises(kernel.HTTPException) as caught:
        asyncio.run(jack._consume_pending_tool_resume(messages))

    assert caught.value.status_code == 409
    assert "withheld" in str(caught.value.detail).lower()


def test_complete_mixed_checkpoint_exposes_only_releasable_calls():
    calls = [
        call(
            "call-safe",
            "read",
            {"path": r"D:\Projects\Jack\README.md"},
        ),
        call(
            "call-denied",
            "read",
            {"path": r"D:\Outside\secret.txt"},
        ),
        call(
            "call-shell",
            "bash",
            {"command": "git status"},
        ),
    ]
    jack = kernel.JackQwenKernel(
        FakeBackend(stage_data(calls)),
        kernel.CFG,
    )
    usage = {
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
    }

    token = kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.set(executor_context())
    try:
        data = asyncio.run(
            jack._run_stage(
                [{"role": "user", "content": "Do the independent checks."}],
                "",
                active_tool_stage(),
                usage,
                tools=tools(),
                tool_choice="auto",
                append=False,
            )
        )
    finally:
        kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.reset(token)
    result = asyncio.run(
        jack._register_stage_tool_resume(
            stage_key=active_tool_stage(),
            history=[{"role": "user", "content": "Do the independent checks."}],
            secondary_system="",
            usage=usage,
            tools=tools(),
            tool_choice="auto",
            data=data,
        )
    )

    released_ids = [item["id"] for item in result.tool_calls]

    assert released_ids == ["call-safe", "call-shell"]
    assert "call-denied" not in released_ids

    safe_state = jack._pending_tool_resumes["call-safe"]
    shell_state = jack._pending_tool_resumes["call-shell"]
    assert safe_state is shell_state
    assert safe_state.expected_tool_call_ids == ("call-safe", "call-shell")
    assert safe_state.withheld_tool_call_ids == ("call-denied",)
    assert len(safe_state.deferred_tool_rejection_errors) == 1
    assert set(jack._pending_tool_resumes) == {
        "call-safe",
        "call-shell",
    }


def test_partition_rewrites_relative_structured_call_before_release():
    calls = [
        call(
            "call-relative",
            "read",
            {"path": r"src\engine.py"},
        ),
    ]

    allowed, errors = kernel._phase4_partition_structured_tool_calls(calls)

    assert errors == []
    assert len(allowed) == 1
    args = json.loads(
        allowed[0]["function"]["arguments"]
    )
    assert args["path"] == r"d:\projects\jack\src\engine.py"


def test_partition_materializes_workspace_for_pathless_ls_before_release():
    calls = [
        call(
            "call-ls",
            "ls",
            {},
        ),
    ]

    allowed, errors = kernel._phase4_partition_structured_tool_calls(calls)

    assert errors == []
    args = json.loads(
        allowed[0]["function"]["arguments"]
    )
    assert args["path"] == r"d:\projects\jack"


@pytest.mark.parametrize("outcome,prior_failures,expected_failures", [
    (None, 0, 0),
    (None, 2, 2),
    (kernel.TOOL_SUCCESS, 2, 0),
])
def test_schema_failure_preserves_valid_siblings_and_receipt_ownership(
    outcome, prior_failures, expected_failures,
):
    calls = [
        call("safe-a", "read", {"path": "a.txt"}),
        call("malformed", "read", {"offset": 1}),
        call("safe-b", "read", {"path": "b.txt"}),
    ]
    jack = kernel.JackQwenKernel(FakeBackend(stage_data(calls)), kernel.CFG)
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    history = [{"role": "user", "content": "Read the files."}]
    data = asyncio.run(jack._run_stage(
        history, "", active_tool_stage(), usage, tools=tools(), tool_choice="auto", append=False))
    message = data["choices"][0]["message"]
    assert [item["id"] for item in message["tool_calls"]] == ["safe-a", "safe-b"]
    assert message["_jack_phase4_withheld_tool_call_ids"] == ["malformed"]
    assert "missing required property path" in message["_jack_phase4_deferred_tool_rejection_errors"][0]
    result = asyncio.run(jack._register_stage_tool_resume(
        stage_key=active_tool_stage(), history=history, secondary_system="", usage=usage,
        tools=tools(), tool_choice="auto", data=data))
    assert [item["id"] for item in result.tool_calls] == ["safe-a", "safe-b"]
    state = jack._pending_tool_resumes["safe-a"]
    assert state.expected_tool_call_ids == ("safe-a", "safe-b")
    assert state.withheld_tool_call_ids == ("malformed",)
    tracker = kernel.ToolRecoveryState()
    for _ in range(prior_failures):
        tracker.fail("earlier_operation", "explicit failure")
    # Replace and reseal the synthetic test checkpoint before resumption.
    async def seed_recovery():
        async with jack._pending_tool_resume_lock:
            jack._pending_authority.retire(state)
            state.tool_recovery = tracker
            jack._pending_authority.register(state)
    asyncio.run(seed_recovery())
    status = {"_jack_tool_outcome": outcome} if outcome is not None else {}
    resumed = jack._pending_tool_resume_history(state, [
        {"role": "tool", "tool_call_id": "safe-a", "content": "a evidence", **status},
        {"role": "tool", "tool_call_id": "safe-b", "content": "b evidence", **status},
    ])
    assert [entry["tool_call_id"] for entry in resumed[-3:-1]] == ["safe-a", "safe-b"]
    assert "correct the invocation that failed" in resumed[-1]["content"]
    assert "tool call 1 (read)" in resumed[-1]["content"]
    recovery = kernel._TOOL_RECOVERY_STATE.get()
    assert recovery.consecutive_failures == expected_failures
    assert len(recovery.successful_calls) == (2 if outcome == kernel.TOOL_SUCCESS else 0)
    assert not any(item.get("call_id") == "malformed" for item in recovery.successful_calls)


def test_schema_correction_does_not_authorize_never_sibling():
    calls = [
        call("safe", "read", {"path": "a.txt"}),
        call("malformed", "read", {}),
        call("never", "read", {"path": r"C:\Boot\BCD"}),
    ]
    jack = kernel.JackQwenKernel(FakeBackend(stage_data(calls)), kernel.CFG)
    with pytest.raises(kernel.Phase4RestrictedPathInterrupt):
        asyncio.run(jack._run_stage(
            [{"role": "user", "content": "Read the files."}], "", active_tool_stage(),
            {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            tools=tools(), tool_choice="auto", append=False))


def test_schema_sibling_partition_never_splits_ambiguous_ids():
    assert not kernel._recoverable_schema_siblings([
        call("same", "read", {"path": "a.txt"}),
        call("same", "read", {}),
    ], tools())


def test_mixed_batch_retry_payload_is_private_sealed_and_retired(monkeypatch):
    monkeypatch.setattr(kernel, "_screen_private_tool_recovery", lambda value: True)
    schema = tools() + [{
        "type": "function", "function": {"name": "write", "parameters": {
            "type": "object", "required": ["path", "content", "encoding"],
            "properties": {"path": {"type": "string"}, "content": {"type": "string"},
                           "encoding": {"type": "string"}},
        }},
    }]
    calls = [call("safe-sibling", "read", {"path": "a.txt"}),
             call("withheld-artifact", "write", {"path": "index.html", "content": "<html>preserve this</html>"})]
    jack = kernel.JackQwenKernel(FakeBackend(stage_data(calls)), kernel.CFG)
    history = [{"role": "user", "content": "Read and create the artifact."}]
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    async def run():
        data = await jack._run_stage(history, "", active_tool_stage(), usage,
                                     tools=schema, tool_choice="auto", append=False)
        result = await jack._register_stage_tool_resume(stage_key=active_tool_stage(),
            history=history, secondary_system="", usage=usage, tools=schema,
            tool_choice="auto", data=data)
        assert [item["id"] for item in result.tool_calls] == ["safe-sibling"]
        state = jack._pending_tool_resumes["safe-sibling"]
        payload = state.deferred_tool_retry_payload
        assert json.loads(payload)["arguments_text"] == calls[1]["function"]["arguments"]
        assert "preserve this" not in repr(state.history)
        jack._pending_authority.verify(state)
        resumed = jack._pending_tool_resume_history(state, [
            {"role": "tool", "tool_call_id": "safe-sibling", "content": "read completed"}
        ])
        view = kernel._tool_retry_request_view(resumed, payload)
        assert "preserve this" in view[-1]["content"]
        assert "preserve this" not in repr(resumed)
        assert "withheld-artifact" not in view[-1]["content"]
        state.deferred_tool_retry_payload = "tampered"
        with pytest.raises(kernel.DynamicAuthorityUnavailable):
            jack._pending_authority.verify(state)
        await jack._retire_pending_tool_resume(state)
        assert state.deferred_tool_retry_payload is None
    asyncio.run(run())


def test_deferred_policy_identity_is_exact_and_bound_to_denied_proposal():
    error = "tool call 1 (read): host-owned Phase-4 path policy denied the represented filesystem target"
    calls = [call("safe-a", "read", {"path": "a.txt"}),
             call("denied-a", "read", {"path": r"D:\Outside\a.txt"})]
    key, = kernel._deferred_tool_policy_keys(calls, [error])
    assert len(key) == 64
    calls[0] = call("safe-b", "read", {"path": "b.txt"})
    calls[1]["id"] = "denied-b"
    assert kernel._deferred_tool_policy_keys(calls, [error]) == (key,)
    calls[1] = call("denied-c", "read", {"path": r"D:\Outside\b.txt"})
    assert kernel._deferred_tool_policy_keys(calls, [error]) != (key,)
    assert kernel._deferred_tool_policy_keys(calls, [
        "tool call 1 (read): missing required property path",
        "tool call 2 (read): path policy denied the represented filesystem target",
    ]) == ("", "")


@pytest.mark.parametrize("different_target", [False, True])
def test_deferred_policy_recovery_uses_sealed_denial_identity(different_target):
    calls = [call("safe", "read", {"path": r"D:\Projects\Jack\a.txt"}),
             call("denied", "read", {"path": r"D:\Outside\a.txt"})]
    jack = kernel.JackQwenKernel(FakeBackend(stage_data(calls)), kernel.CFG)
    history = [{"role": "user", "content": "Read independent files."}]
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    recovery_token = kernel._TOOL_RECOVERY_STATE.set(None)
    pending_token = kernel._TOOL_RECOVERY_PENDING.set(None)
    async def run():
        data = await jack._run_stage(history, "", active_tool_stage(), usage,
            tools=tools(), tool_choice="auto", append=False)
        await jack._register_stage_tool_resume(stage_key=active_tool_stage(),
            history=history, secondary_system="", usage=usage, tools=tools(),
            tool_choice="auto", data=data)
        state = jack._pending_tool_resumes["safe"]
        key, = state.deferred_tool_policy_keys
        assert len(key) == 64
        assert state.withheld_tool_call_ids == ("denied",)
        jack._pending_authority.verify(state)
        tracker = kernel.ToolRecoveryState()
        for _ in range(2):
            tracker.fail("phase4_withheld_action", "policy denial",
                         policy_denial=True, policy_key=("f" * 64 if different_target else key))
        jack._pending_authority.retire(state)
        state.tool_recovery = tracker
        jack._pending_authority.register(state)
        result = [{"role": "tool", "tool_call_id": "safe", "content": "unclassified return"}]
        if different_target:
            resumed = jack._pending_tool_resume_history(state, result)
            assert resumed[-2]["content"] == "unclassified return"
            assert kernel._TOOL_RECOVERY_STATE.get().consecutive_policy_denials == 1
        else:
            with pytest.raises(kernel.ToolRecoveryExhausted) as caught:
                jack._pending_tool_resume_history(state, result)
            assert caught.value.state.consecutive_policy_denials == 3
            assert caught.value.history[-1]["content"] == "unclassified return"
        state.deferred_tool_policy_keys = ("0" * 64,)
        with pytest.raises(kernel.DynamicAuthorityUnavailable):
            jack._pending_authority.verify(state)
    try:
        asyncio.run(run())
    finally:
        kernel._TOOL_RECOVERY_PENDING.reset(pending_token)
        kernel._TOOL_RECOVERY_STATE.reset(recovery_token)
