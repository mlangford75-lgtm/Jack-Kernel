import importlib.util
import os
import sys
import uuid
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "jack_kernel.py"


def load(mode: str):
    os.environ["JACK_REASONING_LEVEL"] = mode
    os.environ["JACK_FORENSIC_ARCHIVE_MODE"] = "off"
    os.environ["JACK_BACKEND_MODEL"] = "test-model"
    name = f"jack_test_debugging_{mode.replace('-', '_')}_{uuid.uuid4().hex}"
    spec = importlib.util.spec_from_file_location(name, SRC)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def stage_signature(profile):
    return {
        "name": profile.name,
        "prompt": profile.prompt,
        "thinking": profile.thinking,
        "allow_tools": profile.allow_tools,
        "temperature": profile.temperature,
        "presence_penalty": profile.presence_penalty,
        "force_preserve_thinking": profile.force_preserve_thinking,
        "max_tokens": profile.max_tokens,
    }


def normalized_control_payload(payload):
    out = dict(payload)
    if "reasoning_effort" in out:
        out["reasoning_effort"] = "EFFORT"
    if isinstance(out.get("chat_template_kwargs"), dict):
        out["chat_template_kwargs"] = dict(out["chat_template_kwargs"])
        if "reasoning_effort" in out["chat_template_kwargs"]:
            out["chat_template_kwargs"]["reasoning_effort"] = "EFFORT"
    return out


def main():
    standard = load("code-debugging")
    deep = load("code-debugging-deep")

    assert standard.PUBLIC_VERSION == "v0.5.0-dev.1"
    assert deep.PUBLIC_VERSION == standard.PUBLIC_VERSION
    assert standard.CONFIG_SCHEMA_VERSION == 1
    assert standard.CFG.port == 8001
    assert standard.CFG.agent_base_url == "http://127.0.0.1:8001/v1"
    assert standard.BACKEND_PRESETS["custom"]["base_url"] == "http://127.0.0.1:8000/v1"
    assert standard.CODE_DEBUGGING_MODE and deep.CODE_DEBUGGING_MODE
    assert standard.ACTIVE_REASONING_PROFILE["label"] == "Debugger"
    assert deep.ACTIVE_REASONING_PROFILE["label"] == "Debugger (Deep)"
    assert standard.DEBUGGING_REASONING_EFFORT == "medium"
    assert deep.DEBUGGING_REASONING_EFFORT == "xhigh"

    stage_keys = ["debug_intake"] + [f"debug_pass_{n}" for n in range(1, 6)] + ["debug_summary"]
    expected_temps = [0.70, 1.00, 0.80, 0.70, 0.60, 0.50, 1.00]
    ka = standard.OpenAICompatibleBackend(standard.CFG)
    kb = deep.OpenAICompatibleBackend(deep.CFG)

    for key, expected_temp in zip(stage_keys, expected_temps):
        a = standard.STAGES[key]
        b = deep.STAGES[key]
        assert a.reasoning_effort == "medium", (key, a.reasoning_effort)
        assert b.reasoning_effort == "xhigh", (key, b.reasoning_effort)
        assert stage_signature(a) == stage_signature(b), key
        assert a.temperature == expected_temp

        # The actual LM Studio control payloads must differ only in reasoning effort.
        pa, pb = {}, {}
        ka._apply_qwen_controls(pa, a)
        kb._apply_qwen_controls(pb, b)
        assert pa["reasoning_effort"] == "medium"
        assert pb["reasoning_effort"] == "xhigh"
        assert pa["chat_template_kwargs"]["reasoning_effort"] == "medium"
        assert pb["chat_template_kwargs"]["reasoning_effort"] == "xhigh"
        assert normalized_control_payload(pa) == normalized_control_payload(pb), key

    # Registry extraction accepts bold inline semantic fields and excludes repair guidance.
    pass2 = r'''
# Pass 2 Handoff — Single-Problem Forensic Audit

**Review Category:** Functional correctness and runtime behavior (required feature/output entirely absent)

**Finding ID:** JCK-ANALOG-002

**Primary Finding:** The required "current system date" display below the clock is completely missing — no element, no formatting logic, no update hook exists anywhere in the page.

**Severity:** MEDIUM

**Status:** CONFIRMED

**Exact Location:** `C:\Projects\analog-clock\index.html`

**Evidence:** Full file read proves there is no date node and no date formatting logic.

**Repair Direction:** Add a date element below the clock.

**Out-of-Scope / Residual Observations:** Luxury styling is absent.
'''
    record = standard._debugging_host_registry_record(2, pass2)
    assert "Finding ID: JCK-ANALOG-002" in record
    assert "Severity: MEDIUM" in record
    assert "Status: CONFIRMED" in record
    assert "current system date" in record
    assert "analog-clock\\index.html" in record
    assert "Luxury styling" not in record
    assert "Add a date element" not in record

    # Heading-form semantic fields remain extractable.
    heading_variant = r'''
## Review Category
State/lifecycle/concurrency
## Primary Finding
JCK-TEST-007 — A committed state transition is lost after timeout.
## Severity
HIGH
## Status
CONFIRMED
## Exact Location
src/runtime.py:120-150
## Evidence
- Deterministic timeout replay reproduces the state loss.
## Repair Direction
Change the commit sequence.
'''
    record2 = standard._debugging_host_registry_record(4, heading_variant)
    assert "Finding ID: JCK-TEST-007" in record2
    assert "Severity: HIGH" in record2
    assert "Status: CONFIRMED" in record2
    assert "committed state transition" in record2
    assert "Change the commit sequence" not in record2

    # Primary-Finding heading variants remain supported.
    older_heading_variant = r'''
## Primary Finding — ID `AC-P1-001`
**The hand geometry is wrong and the dial cannot display time correctly.**
## Severity
HIGH
## Status
CONFIRMED
## Exact Location
index.html lines 30-39
## Required Correction
Rewrite the hand geometry.
'''
    record3 = standard._debugging_host_registry_record(1, older_heading_variant)
    assert "Finding ID: AC-P1-001" in record3
    assert "hand geometry is wrong" in record3
    assert "Rewrite the hand geometry" not in record3


    # Exact live-run shape: semantic identity is under Observed Behavior.
    live_pass3_variant = r"""
# Pass 3 — Code Debugging Handoff

## Primary Finding
**Finding ID:** PASS3-001

## Review Category
Functional correctness and runtime behavior

## Severity
MEDIUM

## Status
CONFIRMED

## Exact Location
File: app.py
Function: mean(values)

## Observed Behavior
Calling mean([]) with an empty collection raises ZeroDivisionError: division by zero.

## Expected Behavior
mean([]) should return 0.0, not crash.

## Repair Direction
Add an empty-input guard.
"""
    record4 = standard._debugging_host_registry_record(3, live_pass3_variant)
    assert "Finding ID: PASS3-001" in record4
    assert "Severity: MEDIUM" in record4
    assert "Status: CONFIRMED" in record4
    assert "mean([])" in record4
    assert "ZeroDivisionError" in record4
    assert "Add an empty-input guard" not in record4

    print("Jack Kernel debugging mode, endpoint, brand, and registry tests: PASS")


if __name__ == "__main__":
    main()


def test_debugging_read_names_and_host_instruction_projection():
    k = load("code-debugging")
    for name in ("get_information", "dispatch_status", "get_credit_usage",
                 "read_copyright", "git_commit_log", "show_commit", "inspect_patch",
                 "check_format", "getInformation"):
        assert not k._debugging_tool_is_direct_mutator({"function": {"name": name}})
    for name in ("write_file", "deleteFile", "apply_patch", "git_commit", "read_and_write"):
        assert k._debugging_tool_is_direct_mutator({"function": {"name": name}})
    prompt = k._debugging_pass_system_prompt(1)
    assert k.DEBUGGING_INSTRUCTIONS_PATH.read_text(encoding="utf-8") in prompt
    assert "Use the caller's inspection tools to read" not in prompt
    assert k._runtime_activity_stage_number("coder_planner") == 0
    assert [k._runtime_activity_stage_number("deep_reasoning_" + stage)
            for stage in ("thesis", "antithesis", "synthesis")] == [1, 2, 3]


def test_omni_debugger_without_inspection_tools_retains_report_only_contract():
    k = load("code-debugging")
    for catalog in (None, [], [
        {"type": "function", "function": {"name": "write_file",
                                           "parameters": {"type": "object"}}},
    ]):
        assert k._debugging_report_only_tool_surface(catalog, "auto") == ([], "none")
    read = {"type": "function", "function": {"name": "read", "parameters": {"type": "object"}}}
    write = {"type": "function", "function": {"name": "write_file", "parameters": {"type": "object"}}}
    kept, choice = k._debugging_report_only_tool_surface([read, write], "auto")
    assert kept == [read]
    assert choice == "auto"
    synopsis = k._jack_kernel_message(k.STAGES["debug_pass_1"], {})
    assert synopsis.startswith("Remain report-only; do not modify project files.")
    assert "External files and runtime behavior are unverified" in synopsis


def test_omni_debugger_durable_commit_requires_completed_stage(tmp_path):
    k = load("code-debugging")
    report = tmp_path / "report.md"
    run = k.DebuggingRunState(
        run_id="test-debug-run", report_path=report, created_at="test",
        initial_request="Review supplied code", intake_history=[],
        summaries={0: "User-supplied evidence"}, intake_frozen=True,
    )
    report.write_text(k._debugging_render_report_through(run, 0), encoding="utf-8")
    original = report.read_bytes()

    def stage(reason, content, calls=None):
        message = {"role": "assistant", "content": content}
        if calls is not None:
            message["tool_calls"] = calls
        return {"choices": [{"finish_reason": reason, "message": message}]}

    for reason in (None, "length", "content_filter", "cancelled", "unknown", "tool_calls"):
        with pytest.raises(k.HTTPException, match="did not complete successfully"):
            k._debugging_commit_pass_summary(run, 1, stage(reason, "Partial diagnosis"))
        with pytest.raises(k.HTTPException, match="did not complete successfully"):
            k._debugging_user_question_from_result(
                stage(reason, k._DEBUGGING_USER_QUESTION_PREFIX + "Partial question?"))
        assert run.summaries == {0: "User-supplied evidence"}
        assert run.pending_summaries == {}
        assert report.read_bytes() == original

    # A completed pass remains eligible regardless of harmless format variance.
    for number in range(1, k.DEBUGGING_PASS_COUNT + 1):
        assert k._debugging_commit_pass_summary(
            run, number, stage("eos", f"Diagnostic evidence {number}")) == f"Diagnostic evidence {number}"
    prior_report = report.read_bytes()

    for result in (
        stage("length", "Partial final report"),
        stage(None, "Unknown completion"),
        stage("content_filter", "Filtered completion"),
        stage("stop", "Proposal, not a completed report",
              [{"id": "withheld", "function": {"name": "read", "arguments": "{}"}}]),
    ):
        with pytest.raises(k.HTTPException, match="did not complete successfully"):
            k._debugging_commit_final_report(run, result)
        assert not run.final_report_committed
        assert run.pending_final_report == ""
        assert run.final_report == ""
        assert report.read_bytes() == prior_report

    assert k._debugging_commit_final_report(run, stage("stop", "Final report")) == "Final report"
    assert run.final_report_committed
    assert "Diagnostic evidence 1" in report.read_text(encoding="utf-8")
    assert "Final report" in report.read_text(encoding="utf-8")


def test_omni_debugger_generation_ceiling_preserves_partial_report_without_reemission(monkeypatch):
    import asyncio

    async def check():
        k = load("code-debugging")
        kernel = k.KERNEL
        usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        calls = []

        async def chat(**kwargs):
            calls.append("nonstream")
            return {"choices": [{"message": {"role": "assistant", "content": "Partial report"},
                                 "finish_reason": "length"}]}

        async def stream(**kwargs):
            calls.append("stream")
            yield {"choices": [{"delta": {"content": "Partial report"}, "finish_reason": None}]}
            yield {"choices": [{"delta": {}, "finish_reason": "length"}]}

        monkeypatch.setattr(kernel.backend, "chat", chat)
        monkeypatch.setattr(kernel.backend, "chat_stream", stream)
        # Test conventional backend ceilings independently of optional extension.
        monkeypatch.setattr(k, "_qualified_dynamic_reasoning_controls", lambda *args: None)
        history = [{"role": "user", "content": "Completed diagnostic passes"}]
        with pytest.raises(k.GenerationBudgetExceeded) as exc:
            await kernel._run_stage(list(history), "", "debug_summary", dict(usage), append=False)
        assert exc.value.public_content() == "Partial report\n\n" + k.MAX_OUTPUT
        packets = []
        with pytest.raises(k.GenerationBudgetExceeded) as exc:
            async for packet in kernel._run_stage_streamed(
                    list(history), "", "debug_summary", dict(usage), append=False):
                packets.append(packet)
        assert "".join(p["text"] for p in packets if p["kind"] == "content") == "Partial report"
        assert not any(p["kind"] == "result" for p in packets)
        assert exc.value.public_content() == k.MAX_OUTPUT
        assert calls == ["nonstream", "stream"]

    asyncio.run(check())


@pytest.mark.parametrize("mode", ["code-debugging", "code-debugging-deep"])
def test_debugger_role_guidance_is_advisory_and_preserves_tool_evidence(mode):
    import copy
    import json
    import time

    k = load(mode)
    stage = "debug_pass_1"
    bash = {"type": "function", "function": {"name": "bash",
            "parameters": {"type": "object", "properties": {"command": {"type": "string"}}}}}
    read = {"type": "function", "function": {"name": "read",
            "parameters": {"type": "object", "properties": {"path": {"type": "string"}}}}}
    assert k._debugging_report_only_tool_surface([bash, read], "auto") == ([bash, read], "auto")
    assert k._stage_recovery_advice("", stage) == ""
    assert "report-only" in k._stage_recovery_advice("Inspection failed.", stage)
    assert k._stage_recovery_advice("Evidence", "debug_summary") == "Evidence"
    rejection = k._tool_rejection_notice(["tool call 0 names unavailable tool 'write'"], k.STAGES[stage].name)
    assert "rejected before execution" in rejection["content"]
    assert "Remain report-only" in rejection["content"]
    assert "work agent" in rejection["content"]

    def batch(name, arguments, status, call_id, *, earlier=None):
        call = {"id": call_id, "type": "function",
                "function": {"name": name, "arguments": json.dumps(arguments)}}
        assert not k._tool_call_validation_errors([call], [bash, read])
        history = copy.deepcopy(earlier) if earlier is not None else [
            {"role": "user", "content": "Investigate the defect"}]
        history.append({"role": "assistant", "tool_calls": [call],
                        "_jack_internal_tool_exchange": True})
        state = k.PendingToolResume(
            resume_id=call_id, stage_key=stage, history=history,
            secondary_system="", usage={}, tools=[bash, read], tool_choice="auto",
            expected_tool_call_ids=(call_id,), created_at=time.time(),
            tool_recovery=k.ToolRecoveryState(),
        )
        result = {"role": "tool", "tool_call_id": call_id, "content": "accepted evidence",
                  "_jack_tool_outcome": status}
        resumed = k.JackQwenKernel._pending_tool_resume_history(state, [result])
        assert any(item.get("tool_call_id") == call_id
                   and item.get("content") == "accepted evidence" for item in resumed)
        assert state.history == history
        assert not any(item.get("tool_call_id") == call_id for item in state.history)
        return resumed

    marker = "_jack_internal_debugger_effect_advisory"
    recovery_token = k._TOOL_RECOVERY_STATE.set(None)
    pending_token = k._TOOL_RECOVERY_PENDING.set(None)
    try:
        for name, arguments in [
            ("read", {"path": "source.py"}),
            ("bash", {"command": "python -c \"print(123)\""}),
        ]:
            ordinary = batch(name, arguments, k.TOOL_SUCCESS, "ordinary")
            assert not any(item.get(marker) for item in ordinary)

        for status in (k.TOOL_SUCCESS, k.TOOL_FAILED, k.TOOL_UNKNOWN):
            resumed = batch("bash", {"command": "touch diagnostic-fixture.txt"}, status, "effect")
            notices = [item for item in resumed if item.get(marker) == stage]
            assert len(notices) == 1
            notice = notices[0]
            assert notice["role"] == "user"
            assert notice["_jack_internal_tool_validation_rejection"] is True
            assert "does not establish whether project files changed" in notice["content"]
            assert "report-only" in notice["content"]
            assert "automatically undo" in notice["content"]
            again = batch("bash", {"command": "touch diagnostic-fixture.txt"},
                          status, "another-effect", earlier=resumed)
            assert sum(item.get(marker) == stage for item in again) == 1
    finally:
        k._TOOL_RECOVERY_PENDING.reset(pending_token)
        k._TOOL_RECOVERY_STATE.reset(recovery_token)
