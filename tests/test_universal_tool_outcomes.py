"""Universal tool-outcome contract and TAS failure propagation regression."""
import asyncio

from jack_tool_outcomes import reported_tool_outcome, FAILED, SUCCESS, UNKNOWN
from jack_deep_reasoning_orchestrator import (
    DeepReasoningOrchestrator, PendingToolRequest, CompletedAnswer,
)


PROMPTS = {
    "ULTRA_STAGE1_THESIS_PROMPT": "Thesis",
    "ULTRA_STAGE2_ANTITHESIS_PROMPT": "Antithesis",
    "ULTRA_STAGE3_SYNTHESIS_PROMPT": "Synthesis",
}
TOOLS = [{"type": "function", "function": {"name": "python_repl", "parameters": {"type": "object"}}}]


def test_universal_structured_outcomes():
    assert reported_tool_outcome({"is_error": True, "content": "bad"}) == FAILED
    assert reported_tool_outcome({"isError": True}) == FAILED
    assert reported_tool_outcome({"success": False}) == FAILED
    assert reported_tool_outcome({"status": "failed"}) == FAILED
    assert reported_tool_outcome({"error": {"message": "bad"}}) == FAILED
    assert reported_tool_outcome({"details": {"exitCode": 2}}) == FAILED
    assert reported_tool_outcome({"success": True}) == SUCCESS
    assert reported_tool_outcome({"details": {"exitCode": 0}}) == SUCCESS
    assert reported_tool_outcome({"content": "ERROR in user-facing documentation"}) == UNKNOWN
    assert reported_tool_outcome({"content": "all done"}) == UNKNOWN
    assert reported_tool_outcome({}) == UNKNOWN
    assert reported_tool_outcome({"success": True, "is_error": True}) == FAILED


def test_tas_failed_tool_is_not_verified_and_reaches_synthesis():
    replies = [
        {"content": "THESIS"},
        {"tool_calls": [{"id": "c1", "type": "function", "function": {"name": "python_repl", "arguments": "{}"}}]},
        {"content": "NO CONFIRMED DEFECTS"},
        {"content": "FINAL"},
    ]
    observed = []

    async def backend(**kwargs):
        observed.append(kwargs)
        return replies.pop(0)

    engine = DeepReasoningOrchestrator(backend, prompts=PROMPTS, tools=TOOLS)
    pending = asyncio.run(engine.start(request="Evaluate percentages", require_verification=True))
    assert isinstance(pending, PendingToolRequest)
    final = asyncio.run(engine.resume(pending, results=[{
        "tool_call_id": "c1",
        "content": "VERIFICATION_ERROR: Only numeric values are permitted",
        "tool_outcome": FAILED,
    }]))
    assert isinstance(final, CompletedAnswer)
    assert pending.session.first_verification_completed is False
    assert final.evidence[0]["tool_outcome"] == FAILED
    assert final.evidence[0]["execution_succeeded"] is False
    assert final.evidence[0]["methodology_verified"] is False
    assert "reported TOOL FAILURE" in str(observed[2]["messages"])
    assert "VERIFICATION_ERROR" in str(observed[2]["messages"])
    assert '"tool_outcome": "FAILED"' in str(observed[-1]["messages"])
    assert "reported TOOL FAILURE" not in final.answer


def test_tas_success_and_unknown_remain_distinct():
    for status in (SUCCESS, UNKNOWN):
        replies = [
            {"content": "THESIS"},
            {"tool_calls": [{"id": "c2", "type": "function", "function": {"name": "python_repl", "arguments": "{}"}}]},
            {"content": "CRITIQUE"},
            {"content": "FINAL"},
        ]

        async def backend(**kwargs):
            return replies.pop(0)

        engine = DeepReasoningOrchestrator(backend, prompts=PROMPTS, tools=TOOLS)
        pending = asyncio.run(engine.start(request="Compute the rate"))
        completed = asyncio.run(engine.resume(pending, results=[{
            "tool_call_id": "c2", "content": "0.1", "tool_outcome": status,
        }]))
        assert completed.evidence[0]["tool_outcome"] == status
        assert completed.evidence[0]["execution_succeeded"] is (status == SUCCESS)
        assert pending.session.first_verification_completed is (status == SUCCESS)


def test_shared_resume_preserves_legacy_shape_and_marks_reported_failures():
    import time
    import jack_kernel as kernel

    async def exercise(call_id, raw):
        state = kernel.PendingToolResume(
            resume_id="test-tool-outcome-" + call_id,
            stage_key="thesis",
            history=[{"role": "user", "content": "test"}],
            secondary_system="",
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            tools=None, tool_choice=None,
            expected_tool_call_ids=(call_id,),
            created_at=time.time(),
            debugging_run_id=None,
        )
        state.history.append({"role": "assistant", "content": "", "tool_calls": [
            {"id": call_id, "type": "function", "function": {"name": "read", "arguments": '{"path":"test.txt"}'}}
        ], "_jack_internal_tool_exchange": True})
        kernel.KERNEL._pending_authority.register(state)
        kernel.KERNEL._pending_tool_resumes[call_id] = state
        try:
            selected = await kernel.KERNEL._consume_pending_tool_resume([
                {"role": "tool", "tool_call_id": call_id, "content": "actual output", **raw}
            ])
            assert selected is not None
            return selected[1][0]
        finally:
            await kernel.KERNEL._retire_pending_tool_resume(state)

    legacy = asyncio.run(exercise("outcome-legacy", {}))
    assert legacy == {
        "role": "tool", "tool_call_id": "outcome-legacy",
        "content": "actual output", "_jack_internal_tool_exchange": True,
    }
    failed = asyncio.run(exercise("outcome-failed", {"is_error": True}))
    assert failed["_jack_tool_outcome"] == FAILED
    assert failed["_jack_internal_tool_failed"] is True
    assert failed["_jack_failure_carry_hops"] == 1
    assert failed["content"] == "actual output"

    # Mixed batches are not chronological executions. A reported successful
    # sibling resets the existing global streak regardless of return order;
    # the failed sibling remains in the exact-operation advisory tracker.
    import copy
    from types import SimpleNamespace
    from jack_tool_recovery import HARD_ATTEMPTS
    calls = [
        {"id": "failed-sibling", "function": {"name": "edit", "arguments": '{"path":"a.txt"}'}},
        {"id": "successful-sibling", "function": {"name": "read", "arguments": '{"path":"b.txt"}'}},
        {"id": "unknown-sibling", "function": {"name": "read", "arguments": '{"path":"c.txt"}'}},
    ]
    batch_state = SimpleNamespace(history=[{"role": "assistant", "tool_calls": calls}],
        expected_tool_call_ids=tuple(call["id"] for call in calls),
        stage_key="thesis", accepted_executor_context=None)
    prior = kernel.ToolRecoveryState()
    for index in range(HARD_ATTEMPTS - 1):
        prior.fail("edit:a.txt", "failed", call_id="earlier-" + str(index))
    returns = [
        {"tool_call_id": "failed-sibling", "content": "failed", "_jack_tool_outcome": FAILED},
        {"tool_call_id": "successful-sibling", "content": "read result", "_jack_tool_outcome": SUCCESS},
        {"tool_call_id": "unknown-sibling", "content": "opaque", "_jack_tool_outcome": UNKNOWN},
    ]
    forward = copy.deepcopy(prior)
    reverse = copy.deepcopy(prior)
    kernel._tool_recovery_record_results(batch_state, returns, tracker=forward)
    kernel._tool_recovery_record_results(batch_state, list(reversed(returns)), tracker=reverse)
    assert forward == reverse
    assert forward.consecutive_failures == 0 and not forward.exhausted
    assert len(forward.operation_observations) == 1
    assert next(iter(forward.operation_observations.values()))["failures"] == 1
    assert forward.successful_calls[-1]["call_id"] == "successful-sibling"
    before = copy.deepcopy(forward)
    kernel._tool_recovery_record_results(batch_state, returns, tracker=forward)
    assert forward == before
    # An all-failure batch still counts failed attempts against the existing
    # ceiling, without inventing the last chronological operation.
    all_failed = copy.deepcopy(prior)
    kernel._tool_recovery_record_results(batch_state, [
        returns[0], {**returns[1], "_jack_tool_outcome": FAILED},
        returns[2],
        {"tool_call_id": "not-admitted", "content": "not admitted", "_jack_tool_outcome": FAILED},
    ], tracker=all_failed)
    assert all_failed.consecutive_failures == HARD_ATTEMPTS + 1
    assert all_failed.exhausted and all_failed.same_operation_failures == 0
    assert "not-admitted" not in all_failed.seen_tool_ids

    # The shared working-history projection must preserve effect uncertainty
    # even when a reported success resets the ordinary failure streak.
    state = kernel.PendingToolResume(
        resume_id="mixed-effects", stage_key="thesis",
        history=[{"role": "user", "content": "Correct the source"},
                 {"role": "assistant", "tool_calls": calls,
                  "_jack_internal_tool_exchange": True}],
        secondary_system="", usage={}, tools=None, tool_choice="auto",
        expected_tool_call_ids=tuple(call["id"] for call in calls),
        created_at=time.time(), tool_recovery=copy.deepcopy(prior),
    )
    recovery_token = kernel._TOOL_RECOVERY_STATE.set(None)
    pending_token = kernel._TOOL_RECOVERY_PENDING.set(None)
    try:
        history = kernel.JackQwenKernel._pending_tool_resume_history(state, returns)
        assert kernel._TOOL_RECOVERY_STATE.get().consecutive_failures == 0
        assert "not proof that no changes occurred" in history[-1]["content"]
        assert "Continue legitimate corrective work" in history[-1]["content"]
        assert history[-1]["_jack_internal_tool_validation_rejection"] is True
        assert state.history[0]["content"] == "Correct the source"
        assert len(state.history) == 2
        assert "not proof that no external effect occurred" in all_failed.host_report()
        # Another failure in this task/stage is still recorded without
        # growing the same general caution on each return.
        repeat_state = copy.deepcopy(state)
        repeat_state.history = history
        repeat_state.tool_recovery = kernel.ToolRecoveryState()
        repeat_history = kernel.JackQwenKernel._pending_tool_resume_history(repeat_state, returns)
        assert sum(item.get("_jack_internal_failed_effect_advisory") == "thesis"
                   for item in repeat_history) == 1
        assert kernel._TOOL_RECOVERY_STATE.get().successful_calls[-1]["call_id"] == "successful-sibling"
        # A failed observation of a positively classified read-only call
        # does not require possible-mutation guidance.
        read_state = copy.deepcopy(state)
        read_state.tool_recovery = kernel.ToolRecoveryState()
        read_state.expected_tool_call_ids = ("successful-sibling",)
        read_history = kernel.JackQwenKernel._pending_tool_resume_history(
            read_state, [{**returns[1], "_jack_tool_outcome": FAILED}])
        assert not any("not proof that no changes occurred" in str(item.get("content"))
                       for item in read_history)

        # Repeated accepted non-failed evidence is advisory regardless of
        # reported outcome or tool name. Exercise the actual shared history
        # projection and checkpoint material, not a separate model call.
        from jack_tool_recovery import SOFT_ATTEMPTS, STRONG_ATTEMPTS
        from jack_phase10_dynamic_authority import _recovery_material
        for status, name in ((SUCCESS, "read"), (UNKNOWN, "custom_inspect")):
            tracker = kernel.ToolRecoveryState()
            notices = []
            for index in range(1, STRONG_ATTEMPTS + 2):
                call_id = f"repeat-{status}-{index}"
                call = {"id": call_id, "function": {
                    "name": name, "arguments": '{"path":"same.txt"}'}}
                probe = copy.deepcopy(read_state)
                probe.expected_tool_call_ids = (call_id,)
                probe.history = [
                    {"role": "user", "content": "Inspect until ready"},
                    {"role": "assistant", "tool_calls": [call],
                     "_jack_internal_tool_exchange": True},
                ]
                probe.tool_recovery = tracker
                result = {"role": "tool", "tool_call_id": call_id,
                          "content": "unchanged", "_jack_tool_outcome": status}
                projected = kernel.JackQwenKernel._pending_tool_resume_history(
                    probe, [result])
                current = kernel._TOOL_RECOVERY_STATE.get()
                assert not current.exhausted and current.consecutive_failures == 0
                assert result["content"] == projected[2]["content"]
                assert len(probe.history) == 2
                if len(projected) > 3:
                    notices.append(index)
                    assert "repeatedly returned the same evidence" in projected[-1]["content"]
                    assert "Continue necessary inspection, polling" in projected[-1]["content"]
                    assert projected[-1]["_jack_internal_tool_validation_rejection"] is True
                assert _recovery_material(current)["unchanged_return_observations"]
                # A duplicate return cannot add another observation.
                snapshot = copy.deepcopy(current)
                assert not kernel._tool_recovery_record_results(
                    probe, [result], tracker=current)
                assert current == snapshot
                tracker = current
            assert notices == [SOFT_ATTEMPTS, STRONG_ATTEMPTS]
            # New evidence breaks the same-return count, not the task.
            call_id = "changed-" + status
            probe.history[-1]["tool_calls"][0]["id"] = call_id
            probe.expected_tool_call_ids = (call_id,)
            assert not kernel._tool_recovery_record_results(
                probe, [{**result, "tool_call_id": call_id, "content": "changed"}],
                tracker=tracker)
            assert next(iter(tracker.unchanged_return_observations.values()))["count"] == 1
            assert not tracker.exhausted
    finally:
        kernel._TOOL_RECOVERY_PENDING.reset(pending_token)
        kernel._TOOL_RECOVERY_STATE.reset(recovery_token)


def test_pi_forwards_explicit_host_outcomes_without_parsing_error_text():
    from pathlib import Path
    source = (Path(__file__).resolve().parents[1] / "Pi" / "jack-kernel.ts").read_text(encoding="utf-8")
    assert 'pi.on("tool_execution_end"' in source
    assert 'pi.on("before_provider_request"' in source
    assert 'event?.isError === true' in source
    assert 'String(ctx?.model?.provider || "") !== PROVIDER_NAME' in source
    assert "failedToolCalls.get(id) === sessionId" in source
    assert "successfulToolCalls.get(id) === sessionId" in source
    # The result may carry separately authenticated native-edit advisory metadata.
    # Keep the explicit failure field invariant; exercise the actual mapping in
    # pi_edit_origin_policy_harness.mjs.
    import re
    assert re.search(r"return\s*\{\s*\.\.\.message,\s*is_error:\s*true\s*[,}]", source)
    assert 'return { ...message, is_error: false }' in source


def test_admitted_legacy_goal_failure_counts_and_guides_without_guessing(monkeypatch, tmp_path):
    import time
    from test_agentic_coder_planner_executor import load
    k = load(monkeypatch, tmp_path, profile="balanced", reasoning_level="inspector")
    k._bind_runtime_path_policy()
    exact = "cannot update goal because this thread has no goal"
    tracker = k.ToolRecoveryState()
    async def run():
        for index in range(1, 26):
            call_id = "goal-failure-" + str(index)
            call = {"id": call_id, "type": "function", "function": {
                "name": "update_goal", "arguments": '{"status":"complete"}'}}
            state = k.PendingToolResume(
                resume_id="goal-resume-" + str(index), stage_key="extended_initial",
                history=[{"role": "user", "content": "Create a clock"},
                         {"role": "assistant", "content": "", "tool_calls": [call],
                          "_jack_internal_tool_exchange": True}],
                secondary_system="", usage={}, tools=[{"type": "function", "function": {
                    "name": "update_goal", "parameters": {"type": "object"}}}],
                tool_choice="auto", expected_tool_call_ids=(call_id,),
                created_at=time.time(), debugging_run_id=None, tool_recovery=tracker,
            )
            k.KERNEL._pending_authority.register(state)
            k.KERNEL._pending_tool_resumes[call_id] = state
            try:
                selected = await k.KERNEL._consume_pending_tool_resume([
                    {"role": "tool", "tool_call_id": call_id, "content": exact}])
                assert selected[1][0]["_jack_tool_outcome"] == k.TOOL_FAILED
                assert selected[1][0]["content"] == exact
                if index == 25:
                    import pytest
                    with pytest.raises(k.ToolRecoveryExhausted) as err:
                        k.JackQwenKernel._pending_tool_resume_history(*selected)
                    assert err.value.state.consecutive_failures == 25
                else:
                    history = k.JackQwenKernel._pending_tool_resume_history(*selected)
                    if index in (1, 2):
                        assert "Goal update failed because no goal exists" in history[-1]["content"]
                        assert "non-executing deliverable" in history[-1]["content"]
                    assert k._TOOL_RECOVERY_STATE.get().consecutive_failures == index
                    # Simulate the next checkpoint, not a mutation of this one.
                    current = k._TOOL_RECOVERY_STATE.get()
                    tracker.__dict__.update(current.__dict__)
            finally:
                await k.KERNEL._retire_pending_tool_resume(state)
        assert not k._known_legacy_tool_failure({"function": {"name": "read"}}, exact)
        assert not k._known_legacy_tool_failure({"function": {"name": "update_goal"}}, "Quoted documentation: " + exact)
    asyncio.run(run())


def test_bound_native_process_rejection_is_reported_failure(monkeypatch, tmp_path):
    from jack_tool_outcomes import reported_process_launch_rejection, reported_tool_outcome
    from test_agentic_coder_planner_executor import load
    k = load(monkeypatch, tmp_path, reasoning_level="off")
    exact = 'exec_command failed: CreateProcess { message: "Rejected(example invocation)" }'
    call = {"id": "bound", "type": "function", "function": {
        "name": "exec_command", "arguments": '{"cmd":"Get-Content notes.txt"}'}}
    assert reported_process_launch_rejection("exec_command", exact)
    assert reported_tool_outcome({"content": exact}) == "UNKNOWN"
    assert k._known_legacy_tool_failure(call, exact)
    assert not k._known_legacy_tool_failure(call, "Output: " + exact)
    assert not k._known_legacy_tool_failure(call, exact + "\\nother output")
    assert not k._known_legacy_tool_failure({"function": {"name": "read"}}, exact)
    assert not k._known_legacy_tool_failure(call, "exec_command failed: ordinary text")
    tracker = k.ToolRecoveryState()
    tracker.fail("exec_command", exact, call_id="bound")
    assert "native process creation was rejected" in tracker.advice()
    long_error = 'exec_command failed: CreateProcess { message: "Rejected(' + "x" * 2000 + ')" }'
    assert k._known_legacy_tool_failure(call, long_error)
    tracker = k.ToolRecoveryState()
    tracker.fail("exec_command:long", long_error, call_id="long")
    assert "native process creation was rejected" in tracker.advice()


def test_process_rejection_survives_successful_parallel_sibling(monkeypatch, tmp_path):
    import time
    from test_agentic_coder_planner_executor import load
    from jack_tool_recovery import PROCESS_LAUNCH_REJECTION_ADVICE
    k = load(monkeypatch, tmp_path, reasoning_level="off")
    k._bind_runtime_path_policy()
    failed = {"id": "launch-rejected", "type": "function", "function": {
        "name": "exec_command", "arguments": '{"cmd":"Get-Content notes.txt"}'}}
    successful = {"id": "read-ok", "type": "function", "function": {
        "name": "read", "arguments": '{"path":"notes.txt"}'}}
    exact = 'exec_command failed: CreateProcess { message: "Rejected(example invocation)" }'
    state = k.PendingToolResume(
        resume_id="process-launch-mixed-batch", stage_key="thesis",
        history=[{"role": "user", "content": "Inspect the workspace"},
                 {"role": "assistant", "content": "", "tool_calls": [failed, successful],
                  "_jack_internal_tool_exchange": True}],
        secondary_system="", usage={}, tools=None, tool_choice="auto",
        expected_tool_call_ids=("launch-rejected", "read-ok"),
        created_at=time.time(), debugging_run_id=None, tool_recovery=k.ToolRecoveryState(),
    )

    async def run():
        k.KERNEL._pending_authority.register(state)
        for call_id in state.expected_tool_call_ids:
            k.KERNEL._pending_tool_resumes[call_id] = state
        try:
            selected = await k.KERNEL._consume_pending_tool_resume([
                {"role": "tool", "tool_call_id": "read-ok", "content": "useful evidence",
                 "success": True},
                {"role": "tool", "tool_call_id": "launch-rejected", "content": exact},
            ])
            history = k.JackQwenKernel._pending_tool_resume_history(*selected)
            assert k._TOOL_RECOVERY_STATE.get().consecutive_failures == 0
            assert any(item.get("content") == "useful evidence" for item in history)
            assert any(item.get("content") == exact and item.get("_jack_tool_outcome") == k.TOOL_FAILED
                       for item in history)
            assert sum(PROCESS_LAUNCH_REJECTION_ADVICE in str(item.get("content", ""))
                       for item in history) == 1
            assert sum(bool(item.get("_jack_internal_process_launch_advisory"))
                       for item in history) == 1
        finally:
            await k.KERNEL._retire_pending_tool_resume(state)
    asyncio.run(run())



def test_executor_metadata_does_not_hide_repeated_bound_evidence(monkeypatch, tmp_path):
    import copy
    from types import SimpleNamespace
    from test_agentic_coder_planner_executor import load
    from jack_tool_outcomes import command_observation_content
    from jack_tool_recovery import SOFT_ATTEMPTS, STRONG_ATTEMPTS

    k = load(monkeypatch, tmp_path, reasoning_level="off")

    def envelope(index, *, code=0, count=2, output="same\n"):
        return (f"Chunk ID: {index:06x}\nWall time: 0.{index} seconds\n"
                f"Process exited with code {code}\nOriginal token count: {count}\n"
                f"Output:\n{output}")

    first = envelope(1)
    assert command_observation_content("exec_command", first) == command_observation_content(
        "exec_command", envelope(2))
    for different in (envelope(2, code=1), envelope(2, count=3),
                      envelope(2, output="different\n"),
                      envelope(2, output="same\nWall time: 0.4 seconds\n")):
        assert command_observation_content("exec_command", first) != command_observation_content(
            "exec_command", different)
    assert command_observation_content("read", first) == first
    incomplete = first.replace("Process exited with code 0", "Process running with session ID 42")
    assert command_observation_content("exec_command", incomplete) == incomplete
    quoted = "Documentation:\n" + first
    assert command_observation_content("exec_command", quoted) == quoted

    def observe(tracker, index, *, status, name="exec_command", content=None):
        call_id = f"call-{index}"
        call = {"id": call_id, "function": {
            "name": name, "arguments": '{"cmd":"Get-Content notes.txt"}'}}
        state = SimpleNamespace(
            history=[{"role": "assistant", "tool_calls": [call]}],
            expected_tool_call_ids=(call_id,), stage_key="thesis",
            accepted_executor_context=None,
        )
        result = {"role": "tool", "tool_call_id": call_id,
                  "content": envelope(index) if content is None else content,
                  "_jack_tool_outcome": status}
        before = copy.deepcopy(result)
        advice = k._tool_recovery_record_results(state, [result], tracker=tracker)
        assert result == before
        snapshot = copy.deepcopy(tracker)
        assert not k._tool_recovery_record_results(state, [result], tracker=tracker)
        assert tracker == snapshot
        return advice

    for status in (SUCCESS, UNKNOWN):
        tracker = k.ToolRecoveryState()
        notices = [i for i in range(1, STRONG_ATTEMPTS + 2)
                   if observe(tracker, i, status=status)]
        assert notices == [SOFT_ATTEMPTS, STRONG_ATTEMPTS]
        assert not tracker.exhausted and tracker.consecutive_failures == 0
        assert bool(tracker.successful_calls) == (status == SUCCESS)
        assert not observe(tracker, 100, status=status, content=envelope(100, output="new evidence"))
        assert next(iter(tracker.unchanged_return_observations.values()))["count"] == 1

    # Reported failures retain their ordinary counters, but equal substantive
    # errors can warrant earlier advice despite changing invocation metadata.
    tracker = k.ToolRecoveryState()
    notices = [i for i in range(1, 7) if observe(
        tracker, i, status=FAILED, content=envelope(i, code=1))]
    assert notices == [3, 6]
    assert tracker.consecutive_failures == 6 and not tracker.exhausted
    assert tracker.last_error == envelope(6, code=1).strip()

    # Do not interpret another tool's content as a command result envelope.
    tracker = k.ToolRecoveryState()
    assert not any(observe(tracker, i, status=UNKNOWN, name="read")
                   for i in range(1, STRONG_ATTEMPTS + 2))
    assert next(iter(tracker.unchanged_return_observations.values()))["count"] == 1

    # The already recognized managed inspection timing wrapper has the same
    # advisory-only treatment; its actual returned JSON remains intact.
    tracker = k.ToolRecoveryState()
    managed = k._INSPECTOR_LOCAL_PREFIX + "read_file"
    assert all(not observe(tracker, i, status=UNKNOWN, name=managed,
                           content=f'Wall time: 0.{i} seconds\nOutput:\n{{"text":"same"}}')
               for i in range(1, SOFT_ATTEMPTS))
    assert "repeatedly returned the same evidence" in observe(
        tracker, SOFT_ATTEMPTS, status=UNKNOWN, name=managed,
        content='Wall time: 1 seconds\nOutput:\n{"text":"same"}')



def test_bound_command_exit_status_uses_shared_recovery_contract(monkeypatch, tmp_path):
    import time
    from test_agentic_coder_planner_executor import load
    from jack_responses_compat import _messages
    from jack_tool_outcomes import reported_completed_command_outcome
    from jack_tool_recovery import HARD_ATTEMPTS

    k = load(monkeypatch, tmp_path, reasoning_level="off")
    k._bind_runtime_path_policy()

    def envelope(index, code, output):
        return (f"Chunk ID: {index:06x}\nWall time: 0.{index} seconds\n"
                f"Process exited with code {code}\nOriginal token count: 4\n"
                f"Output:\n{output}")

    good = envelope(1, 0, "Error: ordinary command output\n")
    bad = envelope(2, 1, "Access is denied.\n")
    running = good.replace("Process exited with code 0", "Process running with session ID 42")
    assert reported_completed_command_outcome("exec_command", good) == SUCCESS
    assert reported_completed_command_outcome("exec_command", bad) == FAILED
    assert reported_completed_command_outcome("exec_command", envelope(1, -9, "")) == FAILED
    assert reported_completed_command_outcome("exec_command", running) == UNKNOWN
    assert reported_completed_command_outcome("exec_command", "Quoted:\n" + bad) == UNKNOWN
    assert reported_completed_command_outcome("read", bad) == UNKNOWN
    assert reported_tool_outcome({"content": bad}) == UNKNOWN

    async def accepted(index, tracker, content, expected, *, name="exec_command",
                       signals=None):
        call_id = "completed-command-" + str(index)
        call = {"id": call_id, "type": "function", "function": {
            "name": name, "arguments": '{"cmd":"example"}'}}
        state = k.PendingToolResume(
            resume_id="completed-command-resume-" + str(index), stage_key="thesis",
            history=[{"role": "user", "content": "Complete the task"},
                     {"role": "assistant", "content": "", "tool_calls": [call],
                      "_jack_internal_tool_exchange": True}],
            secondary_system="", usage={}, tools=None, tool_choice="auto",
            expected_tool_call_ids=(call_id,), created_at=time.time(),
            tool_recovery=tracker,
        )
        k.KERNEL._pending_authority.register(state)
        k.KERNEL._pending_tool_resumes[call_id] = state
        try:
            projected = _messages({"input": [{
                "type": "function_call_output", "call_id": call_id, "output": content,
                **(signals or {}),
            }]})
            selected = await k.KERNEL._consume_pending_tool_resume(projected)
            result = selected[1][0]
            assert result["content"] == content
            assert result.get("_jack_tool_outcome", UNKNOWN) == expected
            assert bool(result.get("_jack_internal_tool_failed")) == (expected == FAILED)
            if expected == FAILED and tracker.consecutive_failures == HARD_ATTEMPTS - 1:
                import pytest
                with pytest.raises(k.ToolRecoveryExhausted) as err:
                    k.JackQwenKernel._pending_tool_resume_history(*selected)
                assert err.value.state.consecutive_failures == HARD_ATTEMPTS
                assert any(item.get("content") == content for item in err.value.history)
                return err.value.state
            history = k.JackQwenKernel._pending_tool_resume_history(*selected)
            assert any(item.get("content") == content for item in history)
            return k._TOOL_RECOVERY_STATE.get()
        finally:
            await k.KERNEL._retire_pending_tool_resume(state)

    async def run():
        tracker = k.ToolRecoveryState()
        for i in range(1, HARD_ATTEMPTS + 1):
            tracker = await accepted(i, tracker, envelope(i, 1, "Access is denied.\n"), FAILED)
            assert tracker.consecutive_failures == i
        assert tracker.exhausted

        tracker = await accepted(100, k.ToolRecoveryState(), good, SUCCESS)
        assert tracker.successful_calls and not tracker.exhausted
        tracker = await accepted(101, k.ToolRecoveryState(), running, UNKNOWN)
        assert not tracker.successful_calls and not tracker.consecutive_failures
        await accepted(102, k.ToolRecoveryState(), bad, UNKNOWN, name="read")
        # Explicit executor status is authoritative even if the content is a
        # contradictory or quoted report. Do not override structured outcomes.
        await accepted(103, k.ToolRecoveryState(), good, FAILED, signals={"is_error": True})
        await accepted(104, k.ToolRecoveryState(), bad, SUCCESS, signals={"success": True})

    asyncio.run(run())



def test_reported_shell_syntax_failures_get_actionable_shared_guidance():
    from jack_tool_recovery import ToolRecoveryState

    separator = "The token '&&' is not a valid statement separator in this version."
    quote = 'The string is missing the terminator: ".'
    # The diagnostic can appear after an executor envelope and a long source
    # excerpt. It must not be lost in the bounded recovery display.
    for name in ("exec_command", "bash", "run_command"):
        for diagnostic, advice in ((separator, "separate authorized calls"),
                                   (quote, "Correct the quoting")):
            tracker = ToolRecoveryState()
            raw = "Chunk ID: 123abc\nWall time: 0.1 seconds\n" + "x" * 600 + "\n" + diagnostic + "\r\n"
            tracker.fail(name + ":command:example", raw, call_id="one")
            assert tracker.consecutive_failures == 1
            assert not tracker.exhausted
            assert advice in tracker.advice()
            assert "Preserve completed work" in tracker.advice()
            tracker.fail(name + ":command:example", raw, call_id="two")
            assert advice in tracker.advice()
            tracker.progress("read", call_id="three")
            assert not tracker.advice()

    # These are reported parser diagnostics, not a generic error-text
    # classifier, a new failure condition, or a security override.
    tracker = ToolRecoveryState()
    tracker.fail("read:example", separator, call_id="read")
    assert "separate authorized calls" not in tracker.advice()
    tracker = ToolRecoveryState()
    tracker.fail("exec_command:example", "Documentation: " + separator, call_id="quoted")
    assert "separate authorized calls" not in tracker.advice()
    tracker = ToolRecoveryState()
    tracker.fail("exec_command:example", separator, call_id="denied",
                 policy_denial=True, policy_key="restricted")
    assert "denied this operation" in tracker.advice()
    assert "separate authorized calls" not in tracker.advice()
    tracker = ToolRecoveryState()
    tracker.observed_return(call_id="unknown")
    assert not tracker.advice() and not tracker.consecutive_failures



def test_reported_executor_environment_diagnostics_are_advisory_only():
    from jack_tool_recovery import ToolRecoveryState, _reported_command_diagnostic

    null_path = (
        "out-file : Could not find a part of the path 'C:\\dev\\null'.\r\n"
        "At line:2 char:1\r\n"
        "    + FullyQualifiedErrorId : FileOpenFailure,Microsoft.PowerShell.Commands.OutFileCommand\r\n"
    )
    denied = "Access is denied. \r\nError code: Bash/Service/CreateInstance/E_ACCESSDENIED"
    nul_denied = "".join(ch + "\x00" for ch in denied)
    alias = (
        "Python was not found; run without arguments to install from the Microsoft Store, "
        "or disable this shortcut from Settings > Apps > Advanced app settings > App execution aliases."
    )
    cases = [
        (null_path, "$null or Out-Null"),
        (denied, "Do not elevate privileges"),
        (nul_denied, "Do not elevate privileges"),
        (alias, "already installed compatible"),
    ]
    for payload, advice in cases:
        for name in ("exec_command", "bash", "run_command"):
            raw = "Chunk ID: 123abc\nWall time: 0.1 seconds\n" + "x" * 600 + "\n" + payload
            tracker = ToolRecoveryState()
            tracker.fail(name + ":command:example", raw, call_id="one")
            assert advice in tracker.advice()
            assert tracker.consecutive_failures == 1 and not tracker.exhausted
            tracker.fail(name + ":command:example", raw, call_id="two")
            assert advice in tracker.advice()
            tracker.progress("read", call_id="three")
            assert not tracker.advice()
            assert not _reported_command_diagnostic("read", raw)
            tracker = ToolRecoveryState()
            tracker.fail(name, raw, call_id="denied", policy_denial=True, policy_key="restricted")
            assert "denied this operation" in tracker.advice()
            assert advice not in tracker.advice()
    assert not _reported_command_diagnostic("exec_command", null_path.replace("C:\\dev\\null", "C:\\data\\notes"))
    assert not _reported_command_diagnostic("exec_command", null_path.splitlines()[0])
    assert not _reported_command_diagnostic("exec_command", "Access is denied.")
    assert not _reported_command_diagnostic("exec_command", "Documentation: " + denied.splitlines()[-1])
    assert not _reported_command_diagnostic("exec_command", "Documentation: " + alias)


def test_core_mapping_and_reported_file_operation_friction():
    from jack_tool_recovery import (
        ToolRecoveryState, core_tool_candidates, structured_recovery_advice,
    )

    def tool(name, fields):
        return {"type": "function", "function": {
            "name": name, "parameters": {"type": "object", "properties": {
                key: {"type": value} for key, value in fields.items()}}}}

    tools = [
        tool("read", {"path": "string"}),
        tool("write", {"path": "string", "content": "string"}),
        tool("edit", {"path": "string", "edits": "array"}),
        tool("apply_patch", {"input": "string"}),
        tool("exec_command", {"cmd": "string", "shell": "string", "workdir": "string"}),
        tool("unrelated", {"path": "string", "content": "string"}),
    ]
    assert core_tool_candidates(tools) == {
        "read": ["read"], "write": ["write"], "edit": ["edit", "apply_patch"],
        "bash": ["exec_command"],
    }
    assert core_tool_candidates([tool("write", {"path": "string", "content": "array"})]) == {}
    assert core_tool_candidates([tool("apply_patch", {"input": "array"})]) == {}
    heredoc = ("Missing file specification after redirection operator.\r\n"
               "The '<' operator is reserved for future use.\r\n"
               "    + FullyQualifiedErrorId : MissingFileSpecification\r\n")
    param = ("Get-ChildItem : A parameter cannot be found that matches parameter name 'la'.\r\n"
             "    + FullyQualifiedErrorId : NamedParameterNotFound,Microsoft.PowerShell.Commands.GetChildItemCommand\r\n")
    for raw, expected in ((heredoc, "heredoc syntax"), (param, "earlier write failed")):
        tracker = ToolRecoveryState()
        tracker.fail("exec_command:command:example", "x" * 600 + "\n" + raw, call_id="one")
        assert expected in tracker.advice()
        assert tracker.consecutive_failures == 1
        assert "Write: write" in structured_recovery_advice(tracker.last_error, tools)
        assert "Edit: edit, apply_patch" in structured_recovery_advice(tracker.last_error, tools)
        assert not structured_recovery_advice(tracker.last_error, [])
        assert "Write:" not in structured_recovery_advice(tracker.last_error, tools[-2:])
        tracker = ToolRecoveryState()
        tracker.fail("read", raw, call_id="not-shell")
        assert expected not in tracker.advice()
        tracker = ToolRecoveryState()
        tracker.fail("exec_command", raw, call_id="denied",
                     policy_denial=True, policy_key="restricted")
        assert "denied this operation" in tracker.advice()
        assert expected not in tracker.advice()
    tracker = ToolRecoveryState()
    tracker.fail("exec_command", "Missing file specification after redirection operator.",
                 call_id="incomplete")
    assert "heredoc syntax" not in tracker.advice()


def test_projected_inventory_uses_current_schemas_scope_and_privacy(tmp_path):
    import json
    from jack_responses_compat import _chat_body, _RESPONSE_TOOL_KINDS, bind_tool_catalog, backend_tool_catalog
    from jack_tool_recovery import ProjectedToolInventory

    schema = {"type": "object", "properties": {"path": {"type": "string"}}}
    raw = {"tools": [
        {"type": "tool_search", "execution": "client", "parameters": schema},
        {"type": "function", "name": "read", "parameters": schema},
        {"type": "namespace", "name": "service", "tools": [
            {"type": "function", "name": "read", "description": "Inspect remote data",
             "parameters": schema}]},
        {"type": "function", "name": "deferred", "parameters": schema, "defer_loading": True},
    ]}
    chat, kinds = _chat_body(raw)
    token = _RESPONSE_TOOL_KINDS.set(kinds)
    try:
        owned = bind_tool_catalog(chat["tools"])
    finally:
        _RESPONSE_TOOL_KINDS.reset(token)
    surface = {"tools": backend_tool_catalog(owned), "tool_choice": "auto"}
    first = ProjectedToolInventory(tmp_path, runtime="r", lane="a", request="one",
                                   harness="codex", permits=lambda value: "PRIVATE" not in str(value))
    second = ProjectedToolInventory(tmp_path, runtime="r", lane="a", request="two",
                                    harness="codex", permits=lambda value: True)
    assert first.path != second.path and not first.path.exists()
    assert first.publish(stage="Native answer", tools=owned, surface=surface)
    record = json.loads(first.path.read_text())
    assert record["authoritative"] is False and record["scope"]["request"] == "one"
    assert record["native_discovery"] == "tool_search"
    assert record["client_deferred_index"] == "client_owned_not_enumerated"
    assert record["projected_schema_count"] == 3
    assert record["tools"][1]["core_candidates"] == ["read"]
    assert record["tools"][2]["adapter_identity"].startswith("namespace_function:")
    assert record["tools"][2]["core_candidates"] == ["read"]
    assert "deferred" not in [item["name"] for item in record["tools"]]
    assert "parameters" not in str(record["tools"])
    stat = first.path.stat()
    assert first.publish(stage="Native answer", tools=owned, surface=surface)
    assert first.path.stat().st_mtime_ns == stat.st_mtime_ns

    # Removal/new schema are reflected at the next actual projection, not
    # guessed from history or a file edited by someone else.
    changed = {"tools": [{"type": "function", "function": {
        "name": "read", "parameters": {"type": "object", "properties": {"path": {"type": "array"}}},
        "description": "PRIVATE",
    }}], "tool_choice": "auto"}
    assert first.publish(stage="Native answer", tools=changed["tools"], surface=changed)
    updated = json.loads(first.path.read_text())
    assert len(updated["tools"]) == 1 and updated["native_discovery"] is None
    assert updated["tools"][0]["schema_sha256"] != record["tools"][1]["schema_sha256"]
    assert updated["tools"][0]["core_candidates"] == []
    assert "PRIVATE" not in first.path.read_text()

    assert second.publish(stage="Native answer", tools=owned, surface=surface)
    assert first.publish(stage="memory", tools=None, surface={})
    assert json.loads(first.path.read_text())["tools"] == []
    rejected = {"tools": [{"type": "function", "function": {"name": "PRIVATE"}}]}
    assert not first.publish(stage="Native answer", tools=None, surface=rejected)
    assert not first.path.exists() and second.path.exists()
    second.clear()
    assert not second.path.exists()


def test_acg_discovery_requires_bound_search_and_auto_selection():
    from jack_responses_compat import _TOOL_IDENTITY_FIELD, _CLIENT_SEARCH_KIND
    from jack_tool_recovery import _UNSUPPORTED_HEREDOC, structured_recovery_advice

    named = {"type": "function", "function": {
        "name": "tool_search", "parameters": {"type": "object"}}}
    owned = {**named, _TOOL_IDENTITY_FIELD: _CLIENT_SEARCH_KIND}
    assert structured_recovery_advice(_UNSUPPORTED_HEREDOC, [named]) == ""
    assert "client tool_search" in structured_recovery_advice(_UNSUPPORTED_HEREDOC, [owned])
    assert not structured_recovery_advice(_UNSUPPORTED_HEREDOC, [owned], choice="none")
    assert not structured_recovery_advice(_UNSUPPORTED_HEREDOC, [owned], choice="required")
    assert not structured_recovery_advice(_UNSUPPORTED_HEREDOC, [owned, named])


def test_namespaced_core_candidates_use_actual_bound_identity_and_schema():
    from jack_responses_compat import (_chat_body, _RESPONSE_TOOL_KINDS,
                                       _TOOL_IDENTITY_FIELD, bind_tool_catalog, backend_tool_catalog)
    from jack_tool_recovery import (core_tool_candidates, structured_recovery_advice,
                                    _UNSUPPORTED_HEREDOC)

    members = [
        {"type": "function", "name": name, "parameters": {"type": "object", "properties": props}}
        for name, props in [
            ("read_text_file", {"path": {"type": "string"}}),
            ("write_file", {"path": {"type": "string"}, "content": {"type": "string"}}),
            ("edit_file", {"path": {"type": "string"}, "edits": {"type": "array"}}),
            ("read_file", {"path": {"type": "integer"}}),
        ]
    ]
    chat, kinds = _chat_body({"tools": [
        {"type": "namespace", "name": "user_configured_filesystem", "tools": members},
        {"type": "tool_search", "execution": "client", "parameters": {"type": "object"}},
    ]})
    token = _RESPONSE_TOOL_KINDS.set(kinds)
    try:
        bound = bind_tool_catalog(chat["tools"])
    finally:
        _RESPONSE_TOOL_KINDS.reset(token)
    aliases = [tool["function"]["name"] for tool in bound]
    assert core_tool_candidates(bound) == {"read": [aliases[0]], "write": [aliases[1]], "edit": [aliases[2]]}
    advice = structured_recovery_advice(_UNSUPPORTED_HEREDOC, bound)
    assert all(alias in advice for alias in aliases[:3])
    assert aliases[3] not in advice and "client tool_search" not in advice
    # Do not infer native members from a bare alias or mismatched binding.
    assert core_tool_candidates(backend_tool_catalog(bound)) == {}
    forged = {**bound[0], _TOOL_IDENTITY_FIELD: bound[1][_TOOL_IDENTITY_FIELD]}
    assert core_tool_candidates([forged, bound[3]]) == {}


def test_native_patch_creation_advice_requires_bound_custom_contract():
    import jack_responses_compat as compat
    from jack_tool_recovery import structured_recovery_advice, _UNSUPPORTED_HEREDOC
    chat, kinds = compat._chat_body({"tools": [
        {"type": "custom", "name": "apply_patch", "description": "Native patch"}]})
    token = compat._RESPONSE_TOOL_KINDS.set(kinds)
    try:
        bound = compat.bind_tool_catalog(chat["tools"])
    finally:
        compat._RESPONSE_TOOL_KINDS.reset(token)
    assert "Add File" in chat["tools"][0]["function"]["description"]
    advice = structured_recovery_advice(_UNSUPPORTED_HEREDOC, bound)
    assert "native apply_patch Add File" in advice
    assert "Write:" not in advice
    assert "Add File" not in structured_recovery_advice(_UNSUPPORTED_HEREDOC, chat["tools"])
    assert not structured_recovery_advice("unrelated failure", bound)
