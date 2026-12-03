"""Universal tool-failure handoff: no tool authority after hard ceiling."""
import asyncio
import importlib.util
import sys
import uuid
from pathlib import Path
from types import SimpleNamespace
import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(monkeypatch, tmp_path, mode):
    monkeypatch.setenv("JACK_REASONING_LEVEL", mode)
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", "balanced")
    monkeypatch.setenv("JACK_AGENTIC_FINAL_REVIEW", "0")
    monkeypatch.setenv("JACK_AGENTIC_STAGE1_VERIFY_BEFORE_ALIGNMENT", "0")
    monkeypatch.setenv("JACK_AGENTIC_STAGE2_FINAL_REVIEW", "0")
    monkeypatch.setenv("JACK_BACKEND_MODEL", "test-model")
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_LOOP_DETECTOR", "0")
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    monkeypatch.setenv("JACK_AGENTIC_FORENSIC_DB", str(tmp_path / (uuid.uuid4().hex + ".sqlite")))
    name = "tool_handoff_25_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_thresholds_success_reset_and_duplicate_outcomes():
    from jack_tool_recovery import ToolRecoveryState, SOFT_ATTEMPTS, STRONG_ATTEMPTS, HARD_ATTEMPTS
    assert (SOFT_ATTEMPTS, STRONG_ATTEMPTS, HARD_ATTEMPTS) == (5, 15, 25)
    state = ToolRecoveryState()
    for n in range(1, 25):
        assert state.fail("edit:file.py", "missing path") == n
        assert not state.exhausted
        assert bool(state.advice()) == (n in (5, 15))
    state.progress("read:file.py", call_id="success")
    assert state.consecutive_failures == 0 and not state.events
    for n in range(25):
        state.fail("bash:command:python", "exit 1", call_id=f"failed-{n}")
    assert state.exhausted
    assert "TASK INCOMPLETE" in state.host_report()
    assert "Do not issue ANY tool calls" in state.handoff_instruction()


@pytest.mark.parametrize("mode", ["agentic", "off"])
def test_streamed_malformed_calls_then_terminal_tools_off_handoff(monkeypatch, tmp_path, mode):
    async def run():
        k = load(monkeypatch, tmp_path, mode)
        class Backend:
            def __init__(self):
                self.calls = []
            async def chat_stream(self, **kwargs):
                self.calls.append(kwargs)
                if kwargs.get("tools") is None:
                    yield {"choices": [{"index": 0, "delta": {
                        "content": "Finished work: file setup. Failed: invalid edit. Continue with an alternate tool."
                    }, "finish_reason": "stop"}],
                           "usage": {"prompt_tokens": 100, "completion_tokens": 17, "total_tokens": 117}}
                    return
                n = len(self.calls)
                yield {"choices": [{"index": 0, "delta": {"tool_calls": [{
                    "index": 0, "id": f"bad-{n}", "type": "function",
                    "function": {"name": "edit", "arguments": '{"edits":[]}'},
                }]}, "finish_reason": "tool_calls"}],
                       "usage": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120}}
        backend = Backend()
        kernel = k.JackQwenKernel(backend, k.CFG)
        tools = [{"type": "function", "function": {"name": "edit", "parameters": {
            "type": "object", "required": ["path", "edits"],
            "properties": {"path": {"type": "string"}, "edits": {"type": "array"}},
        }}}]
        request = {"messages": [{"role": "user", "content": "Edit the financial model"}],
                   "tools": tools, "tool_choice": "auto"}
        wire = b"".join([part async for part in kernel.stream(request)]).decode("utf-8")
        assert len(backend.calls) == 26
        assert all(call["tools"] == tools for call in backend.calls[:25])
        assert backend.calls[-1]["tools"] is None
        assert "TASK INCOMPLETE" in wire
        assert "25 consecutive unsuccessful attempts" in wire
        assert "Finished work: file setup" in wire
        assert "data: [DONE]" in wire
        assert '"tool_calls":' not in wire
    asyncio.run(run())


def test_explicit_tool_failures_and_duplicate_replays(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, "agentic")
    tracker = k.ToolRecoveryState()
    calls = [{"id": "test-call", "function": {
        "name": "bash", "arguments": '{"command":"python verify.py"}'}}]
    pending = SimpleNamespace(tool_recovery=tracker, history=[{"role": "assistant", "tool_calls": calls}])
    error = [{"role": "tool", "tool_call_id": "test-call",
              "_jack_tool_outcome": k.TOOL_FAILED, "content": "exit 1"}]
    k._tool_recovery_record_results(pending, error)
    k._tool_recovery_record_results(pending, error)
    assert tracker.consecutive_failures == 1, "Retried transport cannot double count"
    k._tool_recovery_record_results(pending, [{
        "role": "tool", "tool_call_id": "done",
        "_jack_tool_outcome": k.TOOL_SUCCESS, "content": "ok",
    }])
    assert tracker.consecutive_failures == 0


def test_unknown_admitted_return_preserves_failure_count_without_certifying_success(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, "agentic")
    tracker = k.ToolRecoveryState()
    calls = [{"id": "new-call", "function": {"name": "read", "arguments": '{"path":"file"}'}}]
    pending = SimpleNamespace(tool_recovery=tracker, expected_tool_call_ids=("new-call",),
                              history=[{"role": "assistant", "tool_calls": calls}])
    tracker.fail("read", "denied", policy_denial=True, policy_key="same")
    unknown = {"role": "tool", "tool_call_id": "new-call",
               "_jack_tool_outcome": k.TOOL_UNKNOWN, "content": "file contents"}
    k._tool_recovery_record_results(pending, [dict(unknown, tool_call_id="foreign")])
    assert tracker.consecutive_failures == 1
    k._tool_recovery_record_results(pending, [unknown])
    assert tracker.consecutive_failures == tracker.consecutive_policy_denials == 1
    assert tracker.policy_denial_key == "same"
    assert tracker.successful_calls == []
    tracker.fail("read", "new failure")
    k._tool_recovery_record_results(pending, [unknown])
    assert tracker.consecutive_failures == 2
    assert tracker.successful_calls == []


def test_reactive_edit_and_launcher_assistance_preserves_authority():
    from jack_tool_recovery import ToolRecoveryState
    state = ToolRecoveryState()
    state.fail("edit:example.py", "Could not find the exact text")
    assert state.advice() == ""
    state.fail("edit:example.py", "Could not find the exact text")
    assert state.advice() == ""  # No typed native Pi match-failure evidence.
    assert not state.exhausted
    state.progress("read:example.py", call_id="ok")
    assert state.advice() == ""
    state.fail("bash:command:python", "bash: python: command not found")
    assert "executor" in state.advice()
    assert not state.exhausted
    state.fail("bash:command:python", "denied", policy_denial=True, policy_key="never")
    assert "Do not retry" in state.advice()


def test_generic_edit_failure_text_cannot_trigger_native_advisory():
    from jack_tool_recovery import ToolRecoveryState
    state = ToolRecoveryState()
    for n in range(1, 6):
        state.fail("edit:example.py", "Could not find the exact text")
        assert "Two edit calls" not in state.advice()
        assert bool(state.advice()) == (n == 5)
    assert not state.exhausted
    state.progress("edit:example.py", call_id="verified")
    assert state.advice() == ""


def test_confirmed_native_edit_advice_requires_two_consecutive_matching_targets():
    from jack_tool_recovery import ToolRecoveryState
    state = ToolRecoveryState()
    state.fail("edit:a", "matching failure", call_id="a", native_edit_target="case-sensitive-A")
    assert state.advice() == ""
    state.observed_return(call_id="unknown")
    assert state.consecutive_failures == 1
    state.fail("edit:a", "matching failure", call_id="b", native_edit_target="case-sensitive-A")
    assert state.advice() == ""
    state.fail("edit:a", "matching failure", call_id="c", native_edit_target="case-sensitive-a")
    assert state.advice() == ""
    state.fail("edit:a", "matching failure", call_id="d", native_edit_target="case-sensitive-a")
    assert "Two native edit calls" in state.advice()
    state.fail("edit:a", "matching failure", call_id="e", native_edit_target="case-sensitive-a")
    assert "Two native edit calls" not in state.advice()
    assert not state.exhausted
    state.progress("read:a", call_id="verified")
    assert state.native_edit_streak == 0
    assert state.advice() == ""


def test_native_edit_advice_is_bound_to_pending_call_and_executor_context(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path, "agentic")
    tracker = k.ToolRecoveryState()
    ctx = SimpleNamespace(adapter="pi", platform="linux", cwd="/workspace")
    def report(call_id, path, *, context=ctx, classified=True, outcome=None, parallel=False):
        args = k.json.dumps({"path": path, "oldText": "old", "newText": "new"})
        call = {"id": call_id, "function": {"name": "edit", "arguments": args}}
        state = SimpleNamespace(tool_recovery=tracker,
            accepted_executor_context=context,
            expected_tool_call_ids=(call_id, "sibling") if parallel else (call_id,),
            history=[{"role": "assistant", "tool_calls": [call]}])
        result = {"role": "tool", "tool_call_id": call_id,
            "_jack_tool_outcome": outcome or k.TOOL_FAILED,
            "_jack_reported_native_edit_match_failure": classified,
            "content": "reported mismatch"}
        k._tool_recovery_record_results(state, [result])
    report("one", "File.py")
    assert not tracker.native_edit_advisory_due
    report("two", "file.py")
    assert not tracker.native_edit_advisory_due
    report("three", "file.py")
    assert tracker.native_edit_advisory_due
    report("unknown", "file.py", outcome=k.TOOL_UNKNOWN)
    assert tracker.native_edit_streak == 0 and tracker.consecutive_failures == 3
    report("four", "file.py", context=None)
    assert tracker.native_edit_streak == 0
    report("five", "file.py", classified=False)
    assert tracker.native_edit_streak == 0
    report("six", "file.py", parallel=True)
    assert tracker.native_edit_streak == 0
    report("seven", "file.py")
    report("eight", "file.py")
    assert tracker.native_edit_advisory_due
    assert not tracker.exhausted
