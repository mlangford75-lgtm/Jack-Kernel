"""Shared kernel tool-cycle and malformed-response regression coverage.

Exercises native/Agentic/Deep Research/Deep Reasoning/Code Debugging stages.
No model behavior is graded; all backend outputs are deterministic fixtures.
"""
import asyncio
import importlib.util
import json
import sys
import uuid
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(monkeypatch, tmp_path, mode="x-high", policy="enforce"):
    monkeypatch.setenv("JACK_REASONING_LEVEL", mode)
    monkeypatch.setenv("JACK_TOOL_CYCLE_MODE", policy)
    monkeypatch.setenv("JACK_LOOP_DETECTOR", "1")
    monkeypatch.setenv("JACK_BACKEND_MODEL", "test-model")
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "lmstudio")
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    monkeypatch.setenv("JACK_AGENTIC_FORENSIC_DB", str(tmp_path / (uuid.uuid4().hex + ".sqlite")))
    name = "jack_universal_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    k = importlib.util.module_from_spec(spec)
    sys.modules[name] = k
    spec.loader.exec_module(k)
    return k


def call(i, name, args):
    return {"id": f"universal-{i}", "type": "function",
            "function": {"name": name, "arguments": json.dumps(args)}}


def history(k, stage, compact, repetitions=3):
    h = [{"role": "user", "content": "Build a model and verify it."}]
    for i in range(1, repetitions + 1):
        for j, (name, args, result) in enumerate([
            ("write", {"path": "resort_model.py", "content": "print(1)"}, "wrote bytes"),
            ("bash", {"command": "python resort_model.py"}, "(no output)")], start=1):
            if i == repetitions and j == 2:
                break
            item = call(i * 2 + j, name, args)
            h.append({"role": "assistant", "content": "", "tool_calls": [item],
                      "_jack_internal_tool_exchange": True, "_jack_stage_key": stage})
            h.append({"role": "tool", "tool_call_id": item["id"],
                      "content": result, "_jack_internal_tool_exchange": True})
        if compact:
            h, _, _ = k.KERNEL._roll_tool_frontier(h)
    return h


STAGES = [
    ("x-high", "thesis"),
    ("agentic", "extended_initial"),
    ("deep-research", "extended_synthesis"),
    ("deep-reasoning", "deep_reasoning_synthesis"),
    ("code-debugging", "debug_pass_1"),
]


# The exact cycle detector and frontier compactor are shared across modes.
# Every stage retains raw and compacted history coverage at the default
# threshold; the alternate threshold is also exercised in both forms.
@pytest.mark.parametrize("mode,stage,compact,repetitions", [
    (mode, stage, compact, 5) for mode, stage in STAGES for compact in (False, True)
] + [
    ("x-high", "thesis", False, 3),
    ("agentic", "extended_initial", True, 3),
])
def test_cycle_spans_compacted_and_native_tool_evidence(monkeypatch, tmp_path, mode, stage, compact, repetitions):
    monkeypatch.setenv("JACK_TOOL_CYCLE_REPETITIONS", str(repetitions))
    k = load(monkeypatch, tmp_path, mode)
    h = history(k, stage, compact, repetitions)
    proposed = call(90, "bash", {"command": "python resort_model.py"})
    assert k._agentic_exact_tool_cycle(h, [proposed], repetitions=repetitions, stage_key=stage) == (2, repetitions)
    assert k._agentic_exact_tool_cycle(h, [proposed], repetitions=repetitions, stage_key="different-stage") is None
    early = history(k, stage, compact, repetitions - 1)
    assert k._agentic_exact_tool_cycle(early, [proposed], repetitions=repetitions, stage_key=stage) is None
    changed = call(91, "bash", {"command": "python verify_model.py"})
    assert k._agentic_exact_tool_cycle(h, [changed], repetitions=repetitions, stage_key=stage) is None
    # A different exact callable identity is not a repeated operation,
    # even where capability classification is case-insensitive.
    distinct = call(92, "BASH", {"command": "python resort_model.py"})
    assert k._agentic_exact_tool_cycle(h, [distinct], repetitions=repetitions, stage_key=stage) is None

    # The same apparent action/result sequence may have been released as
    # parallel batches, not as a sequential write/run loop. Preserve batch
    # provenance through compaction and do not invent execution order.
    raw = history(k, stage, False, repetitions)
    parallel = [raw[0]]
    for index in range(1, len(raw) - 2, 4):
        write, write_result, run, run_result = raw[index:index + 4]
        parallel.extend([
            {**write, "tool_calls": write["tool_calls"] + run["tool_calls"]},
            write_result, run_result,
        ])
    parallel.extend(raw[-2:])
    if compact:
        parallel, _, _ = k.KERNEL._roll_tool_frontier(parallel)
        assert any(item.get("_jack_tool_singleton_exchange") is False for item in parallel)
        assert any(item.get("_jack_tool_singleton_exchange") is True for item in parallel)
        legacy = [{key: value for key, value in item.items()
                   if key != "_jack_tool_singleton_exchange"} for item in h]
        assert k._agentic_exact_tool_cycle(legacy, [proposed], repetitions=repetitions, stage_key=stage) is None
    assert k._agentic_exact_tool_cycle(parallel, [proposed], repetitions=repetitions, stage_key=stage) is None


# Keep the actual checkpoint admission gate in every stage family.
@pytest.mark.parametrize("mode,stage,repetitions", [
    (mode, stage, 5) for mode, stage in STAGES
] + [("x-high", "thesis", 3), ("agentic", "extended_initial", 3)])
def test_all_tool_modes_block_unrecovered_cycle_at_release(monkeypatch, tmp_path, mode, stage, repetitions):
    monkeypatch.setenv("JACK_TOOL_CYCLE_REPETITIONS", str(repetitions))
    k = load(monkeypatch, tmp_path, mode)
    h = history(k, stage, compact=(mode != "agentic"), repetitions=repetitions)
    proposed = call(90, "bash", {"command": "python resort_model.py"})
    answer = {"choices": [{"message": {"role": "assistant", "content": "",
                                    "tool_calls": [proposed]}, "finish_reason": "tool_calls"}]}
    async def run():
        with pytest.raises(k.RepeatedToolCycleInterrupt):
            await k.KERNEL._register_stage_tool_resume(
                stage_key=stage, history=h, secondary_system="", usage={},
                tools=[], tool_choice="auto", data=answer)
        assert proposed["id"] not in k.KERNEL._pending_tool_resumes
    asyncio.run(run())


@pytest.mark.parametrize("mode,stage", [("x-high", "thesis")])
def test_reasoning_only_tool_syntax_gets_one_structured_streaming_recovery(monkeypatch, tmp_path, mode, stage):
    k = load(monkeypatch, tmp_path, mode)
    h = [{"role": "user", "content": "Finish the Python project."}]
    requests = []

    class Backend:
        async def chat_stream(self, **kwargs):
            requests.append(kwargs)
            if len(requests) == 1:
                yield {"choices": [{"delta": {"reasoning_content": "<|tool_call>call:bash"},
                                   "finish_reason": None}]}
                yield {"choices": [{"delta": {}, "finish_reason": "stop"}]}
            else:
                assert any(msg.get("_jack_internal_protocol_recovery")
                           for msg in kwargs["messages"])
                yield {"choices": [{"delta": {"tool_calls": [
                    dict(call(50, "bash", {"command": "python resort_model.py"}), index=0)
                ]}, "finish_reason": None}]}
                yield {"choices": [{"delta": {}, "finish_reason": "tool_calls"}]}
    k.KERNEL.backend = Backend()

    async def run():
        packets = [x async for x in k.KERNEL._run_stage_streamed(
            h, "", stage, {}, tools=[{"type": "function", "function": {
                "name": "bash", "parameters": {"type": "object",
                  "properties": {"command": {"type": "string"}}}}}], tool_choice="auto")]
        result = next(x["data"] for x in packets if x.get("kind") == "result")
        assert result["choices"][0]["message"]["tool_calls"][0]["function"]["name"] == "bash"
        assert len(requests) == 2
        assert requests[1]["tools"] is not None
    asyncio.run(run())


def test_malformed_recovery_is_bounded(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    attempts = []
    class Backend:
        async def chat_stream(self, **kwargs):
            attempts.append(kwargs)
            yield {"choices": [{"delta": {"reasoning_content": "thinking only"},
                                "finish_reason": None}]}
            yield {"choices": [{"delta": {}, "finish_reason": "stop"}]}
    k.KERNEL.backend = Backend()
    async def run():
        with pytest.raises(k.HTTPException, match="after one same-stage recovery"):
            async for _ in k.KERNEL._run_stage_streamed(
                [{"role": "user", "content": "Build project"}], "", "thesis", {}):
                pass
    asyncio.run(run())
    assert len(attempts) == 2


@pytest.mark.parametrize("repetitions", [3])
def test_shared_stream_guard_recovers_by_changing_action(monkeypatch, tmp_path, repetitions):
    monkeypatch.setenv("JACK_TOOL_CYCLE_REPETITIONS", str(repetitions))
    k = load(monkeypatch, tmp_path)
    h = history(k, "thesis", compact=True, repetitions=repetitions)
    requests = []
    class Backend:
        async def chat_stream(self, **kwargs):
            requests.append(kwargs)
            cmd = "python resort_model.py" if len(requests) == 1 else "python verify_model.py"
            yield {"choices": [{"delta": {"tool_calls": [
                dict(call(120 + len(requests), "bash", {"command": cmd}), index=0)
            ]}, "finish_reason": None}]}
            yield {"choices": [{"delta": {}, "finish_reason": "tool_calls"}]}
    k.KERNEL.backend = Backend()
    async def run():
        packets = [p async for p in k.KERNEL._run_stage_streamed(
            h, "", "thesis", {}, tools=[{"type": "function", "function": {
                "name": "bash", "parameters": {"type": "object",
                "properties": {"command": {"type": "string"}}}}}], tool_choice="auto")]
        result = next(p["data"] for p in packets if p.get("kind") == "result")
        assert "verify_model.py" in result["choices"][0]["message"]["tool_calls"][0]["function"]["arguments"]
        assert len(requests) == 2
        assert any(x.get("_jack_internal_tool_validation_rejection")
                   for x in requests[1]["messages"])
        # The corrected active-stage checkpoint is now deliberately retained
        # for tool resume/Stage 2, rather than being lost with a retry copy.
        assert any(x.get("_jack_internal_tool_validation_rejection") for x in h)
    asyncio.run(run())


def test_default_mutation_cycle_threshold_is_five(monkeypatch, tmp_path):
    monkeypatch.delenv("JACK_TOOL_CYCLE_REPETITIONS", raising=False)
    monkeypatch.delenv("JACK_AGENTIC_TOOL_CYCLE_REPETITIONS", raising=False)
    k = load(monkeypatch, tmp_path)
    assert k.CFG.tool_cycle_repetitions == 5
    proposed = call(90, "bash", {"command": "python resort_model.py"})
    for compact in (False, True):
        early = history(k, "thesis", compact, 4)
        reached = history(k, "thesis", compact, 5)
        assert k._agentic_exact_tool_cycle(early, [proposed], stage_key="thesis") is None
        assert k._agentic_exact_tool_cycle(reached, [proposed], stage_key="thesis") == (2, 5)


@pytest.mark.parametrize("streaming", [False])
@pytest.mark.parametrize("draft_reported", [True])
def test_audit_m11_translation_preserves_peak_stage_context(
        monkeypatch, tmp_path, streaming, draft_reported):
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", "translated")
    monkeypatch.setenv("JACK_TRANSLATED_LANGUAGE", "en")
    k = load(monkeypatch, tmp_path, mode="agentic")
    draft = {"prompt_tokens": 20000, "completion_tokens": 20, "total_tokens": 20020}
    translated = {"prompt_tokens": 400, "completion_tokens": 10, "total_tokens": 410}
    memory = {"prompt_tokens": 1500, "completion_tokens": 10, "total_tokens": 1510}
    samples = [draft if draft_reported else None, translated]
    calls = []

    class Backend:
        def sample(self, kwargs):
            index = len(calls)
            calls.append(kwargs)
            return ("Draft answer." if index == 0 else "Translated answer.", samples[index])

        async def chat(self, **kwargs):
            answer, usage = self.sample(kwargs)
            return {"choices": [{"message": {"role": "assistant", "content": answer},
                                 "finish_reason": "stop"}], "usage": usage}

        async def chat_stream(self, **kwargs):
            answer, usage = self.sample(kwargs)
            yield {"choices": [{"delta": {"content": answer}, "finish_reason": None}]}
            yield {"choices": [{"delta": {}, "finish_reason": "stop"}]}
            if usage is not None:
                yield {"choices": [], "usage": usage}

    k.KERNEL.backend = Backend()
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    h = [{"role": "user", "content": "Answer this task."}]

    async def run():
        if streaming:
            packets = [packet async for packet in k.KERNEL._run_stage_streamed(
                h, "", "extended_initial", usage, append=False)]
            return next(packet["data"] for packet in packets if packet["kind"] == "result")
        return await k.KERNEL._run_stage(h, "", "extended_initial", usage, append=False)

    result = asyncio.run(run())
    assert len(calls) == 2
    assert result["choices"][0]["message"]["content"] == "Translated answer."
    assert usage["total_tokens"] == translated["total_tokens"] + (
        draft["total_tokens"] if draft_reported else 0)
    assert k._agentic_peak_stage_usage(result.get("usage"), memory) == (
        draft if draft_reported else None)


@pytest.mark.parametrize("streaming", [False])
@pytest.mark.parametrize("finish_with_tool", [False])
def test_audit_m9_recovery_checkpoint_survives_stage_return(
        monkeypatch, tmp_path, streaming, finish_with_tool):
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", "balanced")
    k = load(monkeypatch, tmp_path, mode="agentic")
    h = [{"role": "user", "content": "Inspect the project."}]
    tools = [{"type": "function", "function": {"name": "bash", "parameters": {
        "type": "object", "properties": {"command": {"type": "string"}},
        "required": ["command"]}}}]
    bad = call(801, "not_advertised", {"command": "inspect"})
    good = call(802, "bash", {"command": "pwd"})
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    calls = []

    class Backend:
        def sample(self, kwargs):
            calls.append([dict(m) for m in kwargs["messages"]])
            if len(calls) == 1:
                return ({"role": "assistant", "content": "",
                         "reasoning_content": "Initial inspection reasoning.",
                         "tool_calls": [bad]}, "tool_calls")
            if finish_with_tool:
                return ({"role": "assistant", "content": "",
                         "reasoning_content": "Corrected inspection reasoning.",
                         "tool_calls": [good]}, "tool_calls")
            return ({"role": "assistant", "content": "Inspection complete.",
                     "reasoning_content": "Corrected inspection reasoning."}, "stop")

        async def chat(self, **kwargs):
            message, finish = self.sample(kwargs)
            return {"choices": [{"message": message, "finish_reason": finish}]}

        async def chat_stream(self, **kwargs):
            message, finish = self.sample(kwargs)
            delta = {k: v for k, v in message.items() if k != "tool_calls"}
            if message.get("tool_calls"):
                delta["tool_calls"] = [dict(item, index=i)
                                       for i, item in enumerate(message["tool_calls"])]
            yield {"choices": [{"delta": delta, "finish_reason": None}]}
            yield {"choices": [{"delta": {}, "finish_reason": finish}]}

    k.KERNEL.backend = Backend()
    monkeypatch.setattr(k, "_phase4_partition_structured_tool_calls",
                        lambda calls: (calls, []))

    async def run():
        if streaming:
            packets = [packet async for packet in k.KERNEL._run_stage_streamed(
                h, "", "extended_initial", usage, tools=tools, tool_choice="auto",
                append=False)]
            result = next(packet["data"] for packet in packets if packet["kind"] == "result")
        else:
            result = await k.KERNEL._run_stage(
                h, "", "extended_initial", usage, tools=tools, tool_choice="auto",
                append=False)
        assert len(calls) == 2
        checkpoint = next(x for x in h if x.get("_jack_internal_tool_validation_checkpoint"))
        notice = next(x for x in h if x.get("_jack_internal_tool_validation_rejection"))
        assert checkpoint["reasoning_content"] == "Initial inspection reasoning."
        assert "not_advertised" in notice["content"]
        assert not checkpoint.get("tool_calls")
        if finish_with_tool:
            await k.KERNEL._register_stage_tool_resume(
                stage_key="extended_initial", history=h, secondary_system="",
                usage=usage, tools=tools, tool_choice="auto", data=result)
            pending = k.KERNEL._pending_tool_resumes[good["id"]]
            assert checkpoint in pending.history and notice in pending.history
            assert bad["id"] not in k.KERNEL._pending_tool_resumes
        else:
            message = result["choices"][0]["message"]
            h.append({**message, "_jack_extended_candidate_response": True})
            # Recovery evidence remains canonical; retrospective input is R1 only.
            before = [dict(item) for item in h]
            events = k._agentic_stage2_chronological_source(h)
            assert events == [
                {"type": "reasoning_segment", "phase": "initial",
                 "content": "Initial inspection reasoning."},
                {"type": "reasoning_segment", "phase": "initial",
                 "content": "Corrected inspection reasoning."},
            ]
            assert h == before
            assert notice in h and checkpoint in h

    asyncio.run(run())


def test_nonstream_cycle_recovers_by_changing_action(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    h = history(k, "thesis", compact=True, repetitions=5)
    requests = []

    class Backend:
        async def chat(self, **kwargs):
            requests.append(kwargs)
            cmd = "python resort_model.py" if len(requests) == 1 else "python verify_model.py"
            return {"choices": [{"message": {"role": "assistant", "content": "",
                        "tool_calls": [call(150 + len(requests), "bash", {"command": cmd})]},
                        "finish_reason": "tool_calls"}]}

    k.KERNEL.backend = Backend()

    async def run():
        result = await k.KERNEL._run_stage(
            h, "", "thesis", {}, tools=[{"type": "function", "function": {
                "name": "bash", "parameters": {"type": "object",
                    "properties": {"command": {"type": "string"}}}}}], tool_choice="auto")
        assert "verify_model.py" in result["choices"][0]["message"]["tool_calls"][0]["function"]["arguments"]
        assert len(requests) == 2
        assert any(x.get("_jack_internal_tool_validation_rejection") for x in h)

    asyncio.run(run())


# The shared active checkpoint must preserve native tool protocol for every
# agent and native mode, independently of the historical receipt formatter.
@pytest.mark.parametrize("mode,profile,planner,stage", [("off", "balanced", "thorough", "thesis")])
def test_active_tool_checkpoints_preserve_complete_native_prefix(
        monkeypatch, tmp_path, mode, profile, planner, stage):
    import copy
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", profile)
    monkeypatch.setenv("JACK_CODER_PLANNER_PROFILE", planner)
    k = load(monkeypatch, tmp_path, mode, policy="observe")
    schema = [{"type": "function", "function": {
        "name": "read", "parameters": {"type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"]}}}]
    h = [{"role": "user", "content": "Inspect the project."}]
    if k.ULTRA_MODE:
        # A real Synthesis continuation already has its opening bridge.
        k._append_ultra_stage_generation_trigger(h, stage)
    results = [
        "first source\n" + "α full evidence\n" * 2000,
        "missing file\n" + "complete failure detail\n" * 100,
        "corrected source\n" + "β complete content\n" * 1600,
    ]
    for i, result in enumerate(results):
        item = call(900 + i, "read", {"path": f"source-{i}.py"})
        h.extend([
            {"role": "assistant", "content": "", "tool_calls": [item],
             "reasoning_content": f"Inspect source {i}",
             "_jack_internal_tool_exchange": True, "_jack_stage_key": stage},
            {"role": "tool", "tool_call_id": item["id"], "content": result,
             "_jack_internal_tool_exchange": True,
             **({"_jack_internal_tool_failed": True,
                 "_jack_failure_carry_hops": 0,
                 "_jack_tool_outcome": k.TOOL_FAILED} if i == 1 else {})},
        ])
        if i == 1:
            h.append({"role": "user",
                      "content": "[JACK INTERNAL TOOL RECOVERY — NOT A NEW USER REQUEST]\n"
                                 "Use the corrected path.",
                      "_jack_internal_tool_validation_rejection": True})
    original = copy.deepcopy(h)
    proposed = call(990, "read", {"path": "next.py"})
    answer = {"choices": [{"message": {"role": "assistant", "content": "",
               "tool_calls": [proposed]}, "finish_reason": "tool_calls"}]}

    async def run():
        await k.KERNEL._register_stage_tool_resume(
            stage_key=stage, history=h, secondary_system="", usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            tools=schema, tool_choice="auto", data=answer)
        pending = k.KERNEL._pending_tool_resumes[proposed["id"]]
        assert h == original
        assert pending.history[:-1] == original
        assert pending.history[-1]["tool_calls"] == [proposed]
        assert [x["content"] for x in pending.history if x.get("role") == "tool"] == results
        assert not any(x.get("_jack_tool_evidence_receipt") for x in pending.history)
        assert pending.history[1] is not h[1]
        # A second checkpoint after the new result must not retire earlier
        # evidence or reorder the existing prefix. This also covers a failure
        # whose historical carry-hop counter has already been exhausted.
        resumed = copy.deepcopy(pending.history)
        resumed.append({"role": "tool", "tool_call_id": proposed["id"],
                        "content": "fourth result",
                        "_jack_internal_tool_exchange": True})
        prior = copy.deepcopy(resumed)
        subsequent = call(991, "read", {"path": "another.py"})
        await k.KERNEL._register_stage_tool_resume(
            stage_key=stage, history=resumed, secondary_system="", usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            tools=schema, tool_choice="auto",
            data={"choices": [{"message": {"role": "assistant", "content": "",
                  "tool_calls": [subsequent]}, "finish_reason": "tool_calls"}]})
        next_pending = k.KERNEL._pending_tool_resumes[subsequent["id"]]
        assert next_pending.history[:-1] == prior
        assert next_pending.history[-1]["tool_calls"] == [subsequent]
        assert not any(x.get("_jack_tool_evidence_receipt") for x in next_pending.history)
    asyncio.run(run())


@pytest.mark.parametrize("mode", ["off"])
@pytest.mark.parametrize("streamed", [False])
def test_native_backend_wire_prefix_survives_tool_continuations(
        monkeypatch, tmp_path, mode, streamed):
    """Test actual shared backend request construction, not just checkpoints."""
    import copy
    k = load(monkeypatch, tmp_path, mode, policy="observe")
    schema = [{"type": "function", "function": {
        "name": "read", "parameters": {"type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"]}}}]
    initial = [{"role": "user", "content": "Inspect the files."}]
    history = copy.deepcopy(initial)
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    evidence = [
        "full source first\n" + "first file content\n" * 1500,
        "file not found\n" + "failure diagnostics\n" * 100,
        "full source corrected\n" + "corrected file content\n" * 1500,
    ]

    def wire(h):
        payload, _ = k.BACKEND._build_stage_request(
            model="test-model", messages=h, secondary_system="Stable caller contract.",
            profile=k.STAGES["thesis"], tools=schema, tool_choice="auto",
            streamed=streamed)
        return copy.deepcopy(payload)

    async def exercise():
        nonlocal history
        previous = wire(history)
        for i, result in enumerate(evidence):
            item = call(1100 + i, "read", {"path": f"source-{i}.py"})
            await k.KERNEL._register_stage_tool_resume(
                stage_key="thesis", history=history, secondary_system="Stable caller contract.",
                usage=usage, tools=schema, tool_choice="auto",
                data={"choices": [{"message": {"role": "assistant", "content": "",
                      "tool_calls": [item]}, "finish_reason": "tool_calls"}]})
            pending = k.KERNEL._pending_tool_resumes[item["id"]]
            history = copy.deepcopy(pending.history)
            history.append({"role": "tool", "tool_call_id": item["id"],
                            "content": result, "_jack_internal_tool_exchange": True,
                            **({"_jack_internal_tool_failed": True,
                                "_jack_tool_outcome": k.TOOL_FAILED,
                                "_jack_failure_carry_hops": 0} if i == 1 else {})})
            if i == 1:
                history.append({"role": "user",
                                "content": "[JACK INTERNAL TOOL RECOVERY — NOT A NEW USER REQUEST]\n"
                                           "Use the corrected path.",
                                "_jack_internal_tool_validation_rejection": True})
            current = wire(history)
            # Same system contract, tool schema and every previously submitted
            # message. Only newly received evidence/advice extends the prefix.
            assert current["messages"][:len(previous["messages"])] == previous["messages"]
            for key in ("model", "tools", "tool_choice", "chat_template_kwargs",
                        "reasoning_effort", "reasoning_strength", "thinking_budget"):
                assert current.get(key) == previous.get(key)
            returned = [m for m in current["messages"] if m.get("role") == "tool"]
            assert [m["content"] for m in returned] == evidence[:i + 1]
            assert [m["tool_call_id"] for m in returned] == [
                f"universal-{1100 + j}" for j in range(i + 1)]
            assert not any("[TOOL EVIDENCE FACTS]" in str(m.get("content", ""))
                           for m in current["messages"])
            previous = current
    asyncio.run(exercise())
    assert initial == [{"role": "user", "content": "Inspect the files."}]


def test_audit5_schema_recovery_is_bounded_inert_and_lossless(monkeypatch):
    import json
    import jack_kernel as k

    raw = json.dumps({"content": "<html>\nO'Reilly \\u2603\n</html>"}, ensure_ascii=False)
    calls = [{"id": "schema-retry", "type": "function",
              "function": {"name": "write", "arguments": raw}}]
    errors = ["tool call 0 (write): missing required property path"]
    monkeypatch.setattr(k, "_screen_private_tool_recovery", lambda value: True)
    monkeypatch.setattr(k, "_phase4_partition_structured_tool_calls", lambda calls: (calls, []))
    assert k._schema_retry_payload(calls, errors, screened=False) is None
    payload = k._schema_retry_payload(calls, errors, screened=True)
    assert json.loads(payload)["arguments_text"] == raw
    history = [{"role": "user", "content": "original task"},
               k._tool_rejection_notice(errors, "test")]
    view = k._tool_retry_request_view(history, payload)
    assert raw not in history[-1]["content"]
    assert payload in view[-1]["content"]
    assert view[-1]["role"] == "user"
    assert "tool_calls" not in view[-1]
    assert k._tool_retry_request_view(history, None) is history
    assert k._schema_retry_payload(calls, ["path denied"], screened=True) is None
    monkeypatch.setattr(k, "_phase4_partition_structured_tool_calls",
                        lambda calls: ([], ["path denied"]))
    assert k._schema_retry_payload(calls, errors, screened=True) is None
    monkeypatch.setattr(k, "_TOOL_RETRY_PAYLOAD_MAX_BYTES", 1)
    assert k._schema_retry_payload(calls, errors, screened=True) is None


def test_audit5_private_proposal_decodes_all_duplicate_keys():
    import jack_evidence_guard as guard
    raw = '{"key":"first","key":"second","\\u006b":"\\u0061"}'
    values = guard._private_tool_proposal_values(
        [{"function": {"arguments": raw}}])
    assert values[1] == [("key", "first"), ("key", "second"), ("k", "a")]


def test_schema_retry_preserves_only_rejected_arguments_and_known_trailing_comma(monkeypatch, tmp_path):
    k = load(monkeypatch, tmp_path)
    screened = []
    monkeypatch.setattr(k, "_screen_private_tool_recovery", lambda value: screened.append(value) or True)
    monkeypatch.setattr(k, "_phase4_partition_structured_tool_calls", lambda calls: (calls, []))
    good = call(1, "read", {"path": "completed.py"})
    bad = call(2, "write", {"path": "index.html", "content": "<html>safe artifact</html>"})
    raw = bad["function"]["arguments"][:-1] + ",}"
    bad["function"]["arguments"] = raw
    schema = [{"type": "function", "function": {"name": name, "parameters": {"type": "object"}}}
              for name in ("read", "write")]
    errors = k._tool_call_validation_errors([good, bad], schema)
    payload = k._schema_retry_payload([good, bad], errors, screened=True)
    assert json.loads(payload)["arguments_text"] == raw
    assert "completed.py" not in payload
    assert screened[0][0]["function"]["arguments"] == raw[:-2] + "}"
    assert screened[1] == payload
    monkeypatch.setattr(k, "_screen_private_tool_recovery", lambda value: False)
    assert k._schema_retry_payload([good, bad], errors, screened=True) is None
    monkeypatch.setattr(k, "_screen_private_tool_recovery", lambda value: True)
    bad["function"]["arguments"] = '{"path":"unfinished'
    assert k._schema_retry_payload([good, bad], k._tool_call_validation_errors([good, bad], schema),
                                   screened=True) is None


@pytest.mark.parametrize("offset_at_comma", [False])
def test_retry_trailing_comma_parser_offset_variants(monkeypatch, tmp_path, offset_at_comma):
    k = load(monkeypatch, tmp_path)
    proposal = call(1, "write", {"path": "index.html", "content": "preserve this"})
    raw = proposal["function"]["arguments"][:-1] + ",}"
    proposal["function"]["arguments"] = raw
    genuine_loads = json.loads
    def loads_with_version_offset(value, *args, **kwargs):
        if value == raw:
            raise json.JSONDecodeError("trailing comma", raw, len(raw) - (2 if offset_at_comma else 1))
        return genuine_loads(value, *args, **kwargs)
    monkeypatch.setattr(k.json, "loads", loads_with_version_offset)
    monkeypatch.setattr(k, "_screen_private_tool_recovery", lambda _: True)
    monkeypatch.setattr(k, "_phase4_partition_structured_tool_calls", lambda calls: (calls, []))
    errors = k._tool_call_validation_errors([proposal], [
        {"type": "function", "function": {"name": "write", "parameters": {"type": "object"}}}
    ])
    payload = k._schema_retry_payload([proposal], errors, screened=True)
    assert genuine_loads(payload)["arguments_text"] == raw


@pytest.mark.parametrize("control", ["\n"])
def test_literal_json_string_control_recovery_is_inert_and_screened(monkeypatch, tmp_path, control):
    k = load(monkeypatch, tmp_path)
    raw = '{"path":"index.html","content":"first' + control + 'second"}'
    proposal = call(1, "write", {"path": "index.html"})
    proposal["function"]["arguments"] = raw
    schema = [{"type": "function", "function": {"name": "write", "parameters": {"type": "object"}}}]
    errors = k._tool_call_validation_errors([proposal], schema)
    seen = []
    monkeypatch.setattr(k, "_screen_private_tool_recovery", lambda value: seen.append(value) or True)
    monkeypatch.setattr(k, "_phase4_partition_structured_tool_calls", lambda calls: (calls, []))
    payload = k._schema_retry_payload([proposal], errors, screened=True)
    assert json.loads(payload)["arguments_text"] == raw
    assert json.loads(seen[0][0]["function"]["arguments"]) == {
        "path": "index.html", "content": "first" + control + "second"}
    assert proposal["function"]["arguments"] == raw
    monkeypatch.setattr(k, "_screen_private_tool_recovery", lambda _: False)
    assert k._schema_retry_payload([proposal], errors, screened=True) is None
    monkeypatch.setattr(k, "_screen_private_tool_recovery", lambda _: True)
    monkeypatch.setattr(k, "_phase4_partition_structured_tool_calls", lambda calls: ([], ["path denied"]))
    assert k._schema_retry_payload([proposal], errors, screened=True) is None


@pytest.mark.parametrize("raw", ['{"path":"a","path":"b","content":"first\nsecond"}'])
def test_literal_control_recovery_rejects_ambiguity_and_other_invalid_json(monkeypatch, tmp_path, raw):
    k = load(monkeypatch, tmp_path)
    proposal = call(1, "write", {"path": "a"})
    proposal["function"]["arguments"] = raw
    schema = [{"type": "function", "function": {"name": "write", "parameters": {"type": "object"}}}]
    monkeypatch.setattr(k, "_screen_private_tool_recovery", lambda _: True)
    monkeypatch.setattr(k, "_phase4_partition_structured_tool_calls", lambda calls: (calls, []))
    assert k._schema_retry_payload([proposal], k._tool_call_validation_errors([proposal], schema),
                                   screened=True) is None


@pytest.mark.parametrize("operation,error,expected", [
    ("exec_command:command:python", "python: command not found", "Python launcher resolution failure"),
    ("shell:command:python", "ModuleNotFoundError: No module named 'fastapi'", "Python import failure"),
    ("bash:command:rg", "bash: rg: command not found", "unavailable command"),
    ("powershell:command:rg", "The term 'rg' is not recognized as the name of a cmdlet", "unavailable command"),
])
def test_acg_shared_command_guidance_is_immediate_bounded_and_not_authority(operation, error, expected):
    from jack_tool_recovery import ToolRecoveryState
    tracker = ToolRecoveryState()
    for index in range(1, 4):
        tracker.fail(operation, error, call_id=str(index))
        assert (expected in tracker.advice()) is (index <= 2)
        assert not tracker.exhausted
    tracker.progress("read:fixture", call_id="success")
    assert not tracker.advice()
    tracker.fail("read:fixture", error, call_id="not-a-command")
    assert expected not in tracker.advice()
    tracker.fail(operation, error, call_id="denied", policy_denial=True, policy_key="fixed")
    assert "Do not retry" in tracker.advice()
    assert expected not in tracker.advice()


@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("obstacle", ["reasoning_only", "tools_off"])
def test_omni_bounded_stage_recovery_preserves_evidence(monkeypatch, tmp_path, streamed, obstacle):
    import copy
    k = load(monkeypatch, tmp_path, mode="off")
    h = [{"role": "user", "content": "Explain the inspected source."},
         {"role": "assistant", "content": "Earlier observation: source uses UTF8."}]
    original = copy.deepcopy(h)
    caller_user = h[0]
    attempts = []
    blocked = call(1700, "write", {"path": "source.py", "content": "not authorized"})

    class Backend:
        def sample(self, kwargs):
            attempts.append(copy.deepcopy(kwargs["messages"]))
            if len(attempts) == 1:
                if obstacle == "tools_off":
                    return {"role": "assistant", "content": "", "tool_calls": [blocked]}, "tool_calls"
                return {"role": "assistant", "content": "", "reasoning_content": "No final answer yet."}, "stop"
            assert kwargs["tool_choice"] in (None, "none")
            assert not kwargs["tools"]
            return {"role": "assistant", "content": "Source uses UTF8."}, "stop"

        async def chat(self, **kwargs):
            message, finish = self.sample(kwargs)
            return {"choices": [{"message": message, "finish_reason": finish}]}

        async def chat_stream(self, **kwargs):
            message, finish = self.sample(kwargs)
            delta = dict(message)
            if delta.get("tool_calls"):
                delta["tool_calls"] = [dict(item, index=i) for i, item in enumerate(delta["tool_calls"])]
            yield {"choices": [{"delta": delta, "finish_reason": None}]}
            yield {"choices": [{"delta": {}, "finish_reason": finish}]}

    k.KERNEL.backend = Backend()

    async def run():
        args = dict(tools=[], tool_choice="none", append=False)
        if streamed:
            packets = [packet async for packet in k.KERNEL._run_stage_streamed(h, "", "thesis", {}, **args)]
            result = next(packet["data"] for packet in packets if packet["kind"] == "result")
        else:
            result = await k.KERNEL._run_stage(h, "", "thesis", {}, **args)
        assert result["choices"][0]["message"]["content"] == "Source uses UTF8."
        assert not result["choices"][0]["message"].get("tool_calls")
        assert len(attempts) == 2
        # Native work binding is host-owned copy-on-write metadata, not a
        # change to the caller's task or retained evidence.
        assert caller_user == original[0]
        assert h[0] is not caller_user
        work_id = h[0]["_jack_cache_work_id"]
        assert isinstance(work_id, str) and work_id.startswith("jack-cache-work-")
        assert h[0]["_jack_cache_work_stage"] == "thesis"
        assert h[:2] == [
            {**original[0], "_jack_cache_work_id": work_id,
             "_jack_cache_work_stage": "thesis"},
            original[1],
        ]
        for internal_messages in attempts:
            assert internal_messages[:2] == h[:2]
            # The synthetic backend receives internal stage history. Exercise
            # the production projection rather than expecting host metadata
            # to disappear before that boundary.
            messages = k.BACKEND._stage_messages_for_profile(
                internal_messages, k.STAGES["thesis"])
            assert original[0] in messages
            assert original[1] in messages
            assert all(not any(key.startswith("_jack_") for key in item)
                       for item in messages if isinstance(item, dict))
        assert blocked["id"] not in k.KERNEL._pending_tool_resumes
        assert all(not item.get("tool_calls") for item in h if isinstance(item, dict))

    asyncio.run(run())


@pytest.mark.parametrize("streamed", [False, True])
def test_omni_agentic_backend_length_preserves_partial_without_freezing(monkeypatch, tmp_path, streamed):
    monkeypatch.setenv("JACK_AGENTIC_PROFILE", "balanced")
    k = load(monkeypatch, tmp_path, mode="agentic")
    h = [{"role": "user", "content": "Analyze the source."}]
    attempts = []
    partial = "The source establishes an important invariant."
    proposal = call(1701, "read", {"path": "source.py"})
    reported_usage = {"prompt_tokens": 17, "completion_tokens": 9, "total_tokens": 26}

    class Backend:
        with_proposal = False

        async def chat(self, **kwargs):
            attempts.append(kwargs)
            message = {"role": "assistant", "content": partial}
            if self.with_proposal:
                message["tool_calls"] = [proposal]
            return {"choices": [{"message": message, "finish_reason": "length"}],
                    "usage": dict(reported_usage)}

        async def chat_stream(self, **kwargs):
            attempts.append(kwargs)
            yield {"choices": [{"delta": {"content": partial}, "finish_reason": None}]}
            if self.with_proposal:
                yield {"choices": [{"delta": {"tool_calls": [dict(proposal, index=0)]},
                                    "finish_reason": None}]}
            yield {"choices": [{"delta": {}, "finish_reason": "length"}]}
            yield {"choices": [], "usage": dict(reported_usage)}

    backend = Backend()
    k.KERNEL.backend = backend

    async def run():
        with pytest.raises(k.GenerationBudgetExceeded) as caught:
            if streamed:
                async for _ in k.KERNEL._run_stage_streamed(h, "", "extended_initial", dict.fromkeys(reported_usage, 0), append=False):
                    pass
            else:
                await k.KERNEL._run_stage(h, "", "extended_initial", dict.fromkeys(reported_usage, 0), append=False)
        assert caught.value.partial_content == partial
        assert caught.value.public_content().count(partial) == 1
        assert k.MAX_OUTPUT in caught.value.public_content()
        assert len(attempts) == 1
        assert not any(item.get("_jack_extended_candidate_response") for item in h)

        # The same real ceiling must not become a schema retry merely because
        # the backend also emitted a tool proposal before truncation.
        backend.with_proposal = True
        fresh = [{"role": "user", "content": "Analyze the other source."}]
        with pytest.raises(k.GenerationBudgetExceeded) as mixed:
            if streamed:
                async for packet in k.KERNEL._run_stage_streamed(
                        fresh, "", "extended_initial", dict.fromkeys(reported_usage, 0), append=False):
                    assert packet["kind"] != "tool_calls"
            else:
                await k.KERNEL._run_stage(fresh, "", "extended_initial", dict.fromkeys(reported_usage, 0), append=False)
        assert mixed.value.evidence_content == partial
        assert mixed.value.public_content().count(partial) == 1
        assert len(attempts) == 2
        assert proposal["id"] not in k.KERNEL._pending_tool_resumes
        assert not any(item.get("_jack_extended_candidate_response") for item in fresh)

        # Exercise the complete public terminal path: a secondary journal
        # failure cannot replace an already generated incomplete answer.
        backend.with_proposal = False
        journal = k._agentic_forensic_journal()
        failed_turns = []

        def unavailable(turn_id, attempt, reason):
            failed_turns.append(turn_id)
            raise k.sqlite3.OperationalError("simulated journal write failure")

        request = {"messages": [{"role": "user", "content": "Analyze with a journal outage."}]}
        with monkeypatch.context() as patch:
            patch.setattr(journal, "fail", unavailable)
            if streamed:
                events = []
                async for packet in k.KERNEL.stream(request):
                    for line in packet.decode("utf-8").splitlines():
                        if line.startswith("data: ") and line != "data: [DONE]":
                            events.append(json.loads(line[6:]))
                choices = [choice for event in events for choice in event.get("choices", [])]
                output = "".join(choice.get("delta", {}).get("content") or "" for choice in choices)
                assert [choice["finish_reason"] for choice in choices
                        if choice.get("finish_reason")] == ["length"]
            else:
                result = await k.KERNEL.run(request)
                output = result.content
                assert result.finish_reason == "length"
                assert not result.tool_calls
        assert output.count(partial) == 1
        assert k.MAX_OUTPUT in output
        assert len(attempts) == 3
        assert len(failed_turns) == 1
        lifecycle = k._AGENTIC_TURN_LIFECYCLES[failed_turns[0]]
        assert lifecycle.status == "stage1_failed"
        assert lifecycle.failure == "durable_failure_disposition_unavailable"
        assert journal.get(failed_turns[0])["status"] == "stage1_active"

        # Resume a host-owned tool frontier using only its accepted result.
        # The missing redundant user message must not prevent exact H
        # authentication or cause prior usage to be charged twice.
        from cryptography.fernet import Fernet
        k.KERNEL._pending_authority._durable = k.DurablePendingStore(
            tmp_path / "handoff-pending.sqlite3", Fernet.generate_key().decode("ascii"),
            b"handoff-owner-contract", lambda _: True)

        async def compact_terminal(index, *, publication_outage=False):
            original = [{"role": "user", "content": "Inspect clock source " + str(index)}]
            turn = k._agentic_begin_turn(original, fresh=True)
            frontier = call(index, "read", {"path": "clock.py"})
            prior_usage = {"prompt_tokens": 31, "completion_tokens": 4, "total_tokens": 35}
            await k.KERNEL._register_stage_tool_resume(
                stage_key="extended_initial", history=original, secondary_system="",
                usage=prior_usage, tools=None, tool_choice="auto",
                data={"choices": [{"finish_reason": "tool_calls", "message": {
                    "role": "assistant", "content": "", "tool_calls": [frontier]}}]})
            compact = {"messages": [{"role": "tool", "tool_call_id": frontier["id"],
                                     "content": "Exact clock source."}]}

            def unavailable_publication(*args, **kwargs):
                raise k.sqlite3.OperationalError("simulated H publication outage")

            with monkeypatch.context() as patch:
                if publication_outage:
                    patch.setattr(journal, "commit_incomplete_handoff", unavailable_publication)
                if streamed:
                    events = []
                    async for packet in k.KERNEL.stream(compact):
                        for line in packet.decode("utf-8").splitlines():
                            if line.startswith("data: ") and line != "data: [DONE]":
                                events.append(json.loads(line[6:]))
                    choices = [choice for event in events for choice in event.get("choices", [])]
                    output = "".join(choice.get("delta", {}).get("content") or "" for choice in choices)
                    assert [choice["finish_reason"] for choice in choices
                            if choice.get("finish_reason")] == ["length"]
                    assert [event["usage"] for event in events if "usage" in event][-1] == reported_usage
                else:
                    result = await k.KERNEL.run(compact)
                    output = result.content
                    assert result.finish_reason == "length"
                    assert result.usage == reported_usage
                    assert not result.tool_calls
            assert output.count(partial) == 1
            assert frontier["id"] not in k.KERNEL._pending_tool_resumes
            row = journal.get(turn)
            locator = [*original, {"role": "assistant", "content": "", "tool_calls": [frontier]}]
            retained = await k.KERNEL._recover_interrupted_task_evidence(locator)
            assert retained["generation_authority"] is False
            assert retained["client_delivery"] == "unknown"
            assert retained["evidence"][-1]["content"] == "Exact clock source."
            if publication_outage:
                assert row["status"] == "stage1_failed"
                assert retained["retained_incomplete_handoff"] == output
                assert retained["handoff_verification"] == "journal_unconfirmed"
                assert "incomplete_handoff" not in retained
            else:
                assert row["status"] == "incomplete_handoff"
                assert row["wire_sha256"] == k._sha256_text(output)
                assert row["request_sha256"] == k._agentic_shadow_capture_user_request(original).sha256
                assert journal.match_incomplete_handoff(row["request_sha256"], row["wire_sha256"])["turn_id"] == turn
                assert journal.match_incomplete_handoff(row["request_sha256"], k._sha256_text(output + " altered")) is None
                assert retained["incomplete_handoff"] == output
                assert retained["handoff_verification"] == "journal_verified"
                with monkeypatch.context() as patch:
                    patch.setattr(journal, "get", unavailable_publication)
                    unconfirmed = await k.KERNEL._recover_interrupted_task_evidence(locator)
                assert unconfirmed["retained_incomplete_handoff"] == output
                assert unconfirmed["handoff_verification"] == "journal_unconfirmed"
                assert "incomplete_handoff" not in unconfirmed
            assert retained["generation_authority"] is False

        await compact_terminal(1702)
        assert len(attempts) == 4
        await compact_terminal(1703, publication_outage=True)
        assert len(attempts) == 5

        # A reported tool failure may reach the existing recovery ceiling
        # before any subsequent inference starts. Authenticate the host
        # handoff from the retired owner, not a newly minted active turn.
        from jack_tool_recovery import HARD_ATTEMPTS
        for disposition_outage in (False, True):
            original = [{"role": "user", "content": "Inspect the blocked clock source."}]
            turn = k._agentic_begin_turn(original, fresh=True)
            frontier = call(1705 if disposition_outage else 1704, "read", {"path": "clock.py"})
            tracker = k.ToolRecoveryState()
            for index in range(HARD_ATTEMPTS - 1):
                tracker.fail("read:clock.py", "missing source", call_id="prior-" + str(index))
            tracker_token = k._TOOL_RECOVERY_STATE.set(tracker)
            try:
                await k.KERNEL._register_stage_tool_resume(
                    stage_key="extended_initial", history=original, secondary_system="",
                    usage=dict(reported_usage), tools=None, tool_choice="auto",
                    data={"choices": [{"finish_reason": "tool_calls", "message": {
                        "role": "assistant", "content": "", "tool_calls": [frontier]}}]})
            finally:
                k._TOOL_RECOVERY_STATE.reset(tracker_token)
            compact = {"messages": [{"role": "tool", "tool_call_id": frontier["id"],
                                     "content": "missing source", "is_error": True}]}
            # Isolate the deterministic host handoff; optional summary generation
            # is not required to establish this ownership invariant.
            with monkeypatch.context() as patch:
                patch.setattr(k.KERNEL, "_optional_recovery_summary_allowed", lambda exc: False)
                if disposition_outage:
                    patch.setattr(journal, "fail", unavailable)
                if streamed:
                    events = []
                    async for packet in k.KERNEL.stream(compact):
                        for line in packet.decode("utf-8").splitlines():
                            if line.startswith("data: ") and line != "data: [DONE]":
                                events.append(json.loads(line[6:]))
                    choices = [choice for event in events for choice in event.get("choices", [])]
                    output = "".join(choice.get("delta", {}).get("content") or "" for choice in choices)
                    assert [choice["finish_reason"] for choice in choices
                            if choice.get("finish_reason")] == ["operational_incomplete"]
                    assert [event["usage"] for event in events if "usage" in event][-1] == dict.fromkeys(reported_usage, 0)
                else:
                    result = await k.KERNEL.run(compact)
                    output = result.content
                    assert result.finish_reason == "operational_incomplete"
                    assert result.usage == dict.fromkeys(reported_usage, 0)
                    assert not result.tool_calls
            assert len(attempts) == 5
            assert "TASK INCOMPLETE" in output
            assert frontier["id"] not in k.KERNEL._pending_tool_resumes
            row = journal.get(turn)
            locator = [*original, {"role": "assistant", "content": "", "tool_calls": [frontier]}]
            retained = await k.KERNEL._recover_interrupted_task_evidence(locator)
            assert retained["generation_authority"] is False
            assert retained["evidence"][-1]["reported_outcome"] == k.TOOL_FAILED
            if disposition_outage:
                assert row["status"] == "awaiting_tool"
                assert "Durable failure disposition verification was unavailable" in output
                assert retained["handoff_verification"] == "journal_unconfirmed"
                assert retained["retained_incomplete_handoff"] == output
                assert "incomplete_handoff" not in retained
            else:
                assert row["status"] == "incomplete_handoff"
                assert retained["handoff_verification"] == "journal_verified"
                assert retained["incomplete_handoff"] == output

        # The optional cognition boundary is independent of recovery counts.
        # Internal Deep Research and Debugger stages cannot publish summaries
        # as answers; the final answer stages retain the existing option.
        meter_token = k._DYNAMIC_REASONING_TURN.set(k.GenerationBudgetMonitor())
        try:
            exc = k.ToolRecoveryExhausted(state=tracker, history=original,
                stage_key="extended_initial", secondary_system="", usage={})
            with monkeypatch.context() as patch:
                patch.setattr(k, "AGENTIC_MODE", False)
                patch.setattr(k, "ULTRA_MODE", True)
                assert not k.KERNEL._optional_recovery_summary_allowed(exc)
                exc.stage_key = "extended_reflection"
                assert not k.KERNEL._optional_recovery_summary_allowed(exc)
                exc.stage_key = "extended_synthesis"
                assert k.KERNEL._optional_recovery_summary_allowed(exc)
                # A fresh allowance is distinct from an already consumed or
                # uncertain conventional attempt. Both handoff transports use
                # this gate before starting optional inference.
                meter = k._DYNAMIC_REASONING_TURN.get()
                meter.begin(exc.stage_key, True)
                assert not k.KERNEL._optional_recovery_summary_allowed(exc)
                meter.reconcile({"completion_tokens": 0,
                    "completion_tokens_details": {"reasoning_tokens": 0}})
                assert k.KERNEL._optional_recovery_summary_allowed(exc)
                meter.begin(exc.stage_key, True)
                meter.reconcile({"completion_tokens": 20,
                    "completion_tokens_details": {"reasoning_tokens": 5}})
                # An unresolved route cannot mint another allowance.
                assert not k.KERNEL._optional_recovery_summary_allowed(exc)
                # Established conventional inference retains its existing
                # tools-off handoff, without resetting accounting.
                meter._policy_resolved = True
                assert k.KERNEL._optional_recovery_summary_allowed(exc)
                meter.accounting.reasoning_known = False
                assert k.KERNEL._optional_recovery_summary_allowed(exc)
                assert meter.accounting.completion == 20
                assert not meter.accounting.reasoning_known
                meter.accounting.reasoning_known = True
                meter.context = 100
                meter.reasoning_limit = 90
                meter.output_limit = 100
                assert not k.KERNEL._optional_recovery_summary_allowed(exc)
                meter._extended_controls_prepared = True
                assert k.KERNEL._optional_recovery_summary_allowed(exc)
                meter.output_limit = 15
                assert not k.KERNEL._optional_recovery_summary_allowed(exc)
                meter.output_limit = 100
                meter.accounting.reasoning_known = False
                assert not k.KERNEL._optional_recovery_summary_allowed(exc)
                exc.stage_key = "debug_intake"
                assert not k.KERNEL._optional_recovery_summary_allowed(exc)
        finally:
            k._DYNAMIC_REASONING_TURN.reset(meter_token)

        # Exercise the actual optional-summary paths, not only eligibility.
        # The backend may emit useful answer text and an inadmissible tool
        # proposal in the same response. Neither transport releases the
        # proposal, discards the text, or declares successful completion.
        backend.with_proposal = True
        fresh_summary = k.ToolRecoveryExhausted(
            state=tracker, history=original, stage_key="extended_initial",
            secondary_system="", usage=dict.fromkeys(reported_usage, 0))
        meter_token = k._DYNAMIC_REASONING_TURN.set(k.GenerationBudgetMonitor())
        active_token = k._AGENTIC_ACTIVE_TURN.set(None)
        try:
            # Exercise conventional handoff with prior consumption and
            # no reasoning breakdown. Preserve the cumulative ledger.
            conventional = k._DYNAMIC_REASONING_TURN.get()
            conventional.begin("extended_initial", True)
            conventional._policy_resolved = True
            conventional.reconcile({"completion_tokens": 20})
            assert not conventional.accounting.reasoning_known
            assert k.KERNEL._optional_recovery_summary_allowed(fresh_summary)
            if streamed:
                events = []
                async for packet in k.KERNEL._tool_recovery_handoff_stream(fresh_summary):
                    for line in packet.decode("utf-8").splitlines():
                        if line.startswith("data: ") and line != "data: [DONE]":
                            events.append(json.loads(line[6:]))
                choices = [choice for event in events for choice in event.get("choices", [])]
                assert not any(choice.get("delta", {}).get("tool_calls") for choice in choices)
                output = "".join(choice.get("delta", {}).get("content") or "" for choice in choices)
                assert [choice["finish_reason"] for choice in choices
                        if choice.get("finish_reason")] == ["operational_incomplete"]
                assert [event["usage"] for event in events if "usage" in event][-1] == reported_usage
            else:
                result = await k.KERNEL._tool_recovery_handoff_nonstream(fresh_summary)
                output = result.content
                assert not result.tool_calls
                assert result.finish_reason == "operational_incomplete"
                assert result.usage == reported_usage
            assert output == (tracker.host_report() + partial
                              + "\nAdditional tool proposal withheld; no additional tool execution "
                                "was authorized for this recovery summary.\n"
                              + "\n[END RECOVERY HANDOFF — TASK INCOMPLETE]")
            assert proposal["id"] not in k.KERNEL._pending_tool_resumes
            assert len(attempts) == 6
            assert attempts[-1]["tools"] is None
            assert attempts[-1]["tool_choice"] == "none"
            assert conventional.accounting.completion == 20 + reported_usage["completion_tokens"]
            assert not conventional.accounting.reasoning_known
        finally:
            k._AGENTIC_ACTIVE_TURN.reset(active_token)
            k._DYNAMIC_REASONING_TURN.reset(meter_token)

    asyncio.run(run())


@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("sequential", [False, True])
def test_omni_sequential_scheduling_restricts_actual_stage_release(
        monkeypatch, tmp_path, streamed, sequential):
    k = load(monkeypatch, tmp_path, mode="off")
    h = [{"role": "user", "content": "Inspect the sources."}]
    offered = [{"type": "function", "function": {"name": "read",
                "parameters": {"type": "object", "properties": {"path": {"type": "string"}},
                               "required": ["path"]}}}]
    proposals = [call(1801, "read", {"path": "first.py"}),
                 call(1802, "read", {"path": "second.py"})]
    checked = []
    reported_usage = {"prompt_tokens": 11, "completion_tokens": 5, "total_tokens": 16}

    class Backend:
        async def chat(self, **kwargs):
            return {"choices": [{"message": {"role": "assistant", "content": "",
                                             "tool_calls": proposals},
                                  "finish_reason": "tool_calls"}],
                    "usage": dict(reported_usage)}

        async def chat_stream(self, **kwargs):
            yield {"choices": [{"delta": {"tool_calls": [
                dict(item, index=i) for i, item in enumerate(proposals)]},
                "finish_reason": None}]}
            yield {"choices": [{"delta": {}, "finish_reason": "tool_calls"}]}
            yield {"choices": [], "usage": dict(reported_usage)}

    def admit(calls):
        checked.extend(calls)
        return calls, []

    k.KERNEL.backend = Backend()
    monkeypatch.setattr(k, "_phase4_partition_structured_tool_calls", admit)

    async def run():
        token = k._SEQUENTIAL_TOOL_CALLS.set(sequential)
        usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        try:
            kwargs = dict(tools=offered, tool_choice="auto", append=False)
            if streamed:
                packets = [x async for x in k.KERNEL._run_stage_streamed(h, "", "thesis", usage, **kwargs)]
                result = next(x["data"] for x in packets if x.get("kind") == "result")
            else:
                result = await k.KERNEL._run_stage(h, "", "thesis", usage, **kwargs)
            message = result["choices"][0]["message"]
            assert checked == proposals
            expected = proposals[:1] if sequential else proposals
            assert message["tool_calls"] == expected
            if sequential:
                assert message["_jack_phase4_withheld_tool_call_ids"] == [proposals[1]["id"]]
                assert k._SEQUENTIAL_WITHHELD_NOTICE in message["_jack_phase4_deferred_tool_rejection_errors"]
            release = await k.KERNEL._register_stage_tool_resume(
                stage_key="thesis", history=h, secondary_system="", usage=usage,
                tools=offered, tool_choice="auto", data=result)
            assert release.tool_calls == expected
            state = k.KERNEL._pending_tool_resumes[proposals[0]["id"]]
            assert state.sequential_tools is sequential
            assert usage == reported_usage
            assert release.usage == reported_usage
            assert state.usage == reported_usage
            if sequential:
                assert proposals[1]["id"] not in k.KERNEL._pending_tool_resumes
                owner_token = k._REQUEST_RESUME_OWNER.set(
                    {"kernel": k.KERNEL, "task": asyncio.current_task(), "state": None})
                request_token = k._SEQUENTIAL_TOOL_CALLS.set(False)
                try:
                    k.KERNEL._claim_request_resume(state)
                    assert k._SEQUENTIAL_TOOL_CALLS.get() is True
                finally:
                    k._SEQUENTIAL_TOOL_CALLS.reset(request_token)
                    k._REQUEST_RESUME_OWNER.reset(owner_token)
                state.sequential_tools = False
                with pytest.raises(k.DynamicAuthorityUnavailable):
                    k.KERNEL._pending_authority.verify(state)
            else:
                await k.KERNEL._retire_pending_tool_resume(state)
        finally:
            k._SEQUENTIAL_TOOL_CALLS.reset(token)

    asyncio.run(run())


def test_omni_request_restrictions_across_chat_and_responses(monkeypatch, tmp_path):
    import jack_responses_compat as compat
    k = load(monkeypatch, tmp_path, mode="off")
    body = {"messages": [{"role": "user", "content": "Inspect"}]}
    assert k.sanitize_agent_request({**body, "parallel_tool_calls": False})["parallel_tool_calls"] is False
    assert "parallel_tool_calls" not in k.sanitize_agent_request({**body, "parallel_tool_calls": True})
    with pytest.raises(k.HTTPException, match="must be a boolean"):
        k.sanitize_agent_request({**body, "parallel_tool_calls": "false"})
    json_object = {"type": "json_object"}
    assert k.sanitize_agent_request({**body, "response_format": json_object})["response_format"] == json_object
    with pytest.raises(k.HTTPException, match="Unsupported or invalid native structured-output schema"):
        k.sanitize_agent_request({**body, "response_format": {**json_object, "extra": True}})
    with pytest.raises(k.HTTPException, match="Unsupported or invalid native structured-output schema"):
        k.sanitize_agent_request({**body, "response_format": {"type": "json_schema", "json_schema": {"name": "answer"}}})
    # Staged cognitive contracts still do not accept a strict format request.
    with monkeypatch.context() as staged:
        staged.setattr(k, "AGENTIC_MODE", True)
        with pytest.raises(k.HTTPException, match="Strict structured output is not qualified"):
            k.sanitize_agent_request({**body, "response_format": json_object})
    assert k.sanitize_agent_request({**body, "response_format": {"type": "text"}})["messages"] == body["messages"]
    chat, _ = compat._chat_body({"input": "Inspect", "parallel_tool_calls": False,
                                 "text": {"format": {"type": "text"}}})
    assert k.sanitize_agent_request(chat)["parallel_tool_calls"] is False
    chat, _ = compat._chat_body({"input": "Inspect", "text": {"format": json_object}})
    assert k.sanitize_agent_request(chat)["response_format"] == json_object
    chat, _ = compat._chat_body({"input": "Inspect", "text": {"format": {
        "type": "json_schema", "name": "answer", "schema": {"type": "object"}, "strict": True}}})
    assert chat["response_format"]["json_schema"]["strict"] is True
    assert k.sanitize_agent_request(chat)["response_format"] == chat["response_format"]
    assert k.sanitize_agent_request({**body, "response_format": chat["response_format"]})["response_format"] == chat["response_format"]


@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("user_agent,explicit,expected", [
    ("AnythingLLM/1.16.1", None, 1),
    ("AnythingLLM/unknown", None, 1),
    ("AnythingLLM/1.16.1", True, 2),
    ("Pi/1.7.0", None, 2),
    ("codex-cli/0.179.0", None, 2),
    ("ordinary-client", False, 1),
])
def test_chat_client_tool_delivery_compatibility(
        monkeypatch, tmp_path, streamed, user_agent, explicit, expected):
    """Actual HTTP tool release and authenticated continuation; no live model."""
    import httpx

    k = load(monkeypatch, tmp_path, mode="off")
    offered = [{"type": "function", "function": {"name": name,
                "parameters": {"type": "object", "properties": {},
                               "additionalProperties": False}}}
               for name in ("filesystem-list-directory", "document-summarizer")]
    proposals = [call(1901, "filesystem-list-directory", {}),
                 call(1902, "document-summarizer", {})]
    next_proposal = call(1903, "document-summarizer", {})
    reported_usage = {"prompt_tokens": 11, "completion_tokens": 5, "total_tokens": 16}
    observed = []

    class Backend:
        def message(self, kwargs):
            observed.append(kwargs)
            if len(observed) == 1:
                return {"role": "assistant", "content": "", "tool_calls": proposals}, "tool_calls"
            if len(observed) == 2 and expected == 1:
                assert any(m.get("role") == "tool" and m.get("content") == "result-0"
                           for m in kwargs["messages"])
                return {"role": "assistant", "content": "", "tool_calls": [next_proposal]}, "tool_calls"
            return {"role": "assistant", "content": "Finished."}, "stop"

        async def chat(self, **kwargs):
            msg, finish = self.message(kwargs)
            return {"choices": [{"message": msg, "finish_reason": finish}],
                    "usage": dict(reported_usage)}

        async def chat_stream(self, **kwargs):
            msg, finish = self.message(kwargs)
            delta = {"tool_calls": [dict(item, index=i)
                                   for i, item in enumerate(msg["tool_calls"])]} if "tool_calls" in msg else {"content": msg["content"]}
            yield {"choices": [{"delta": delta, "finish_reason": None}]}
            yield {"choices": [{"delta": {}, "finish_reason": finish}]}
            yield {"choices": [], "usage": dict(reported_usage)}

    k.KERNEL.backend = Backend()

    async def run():
        messages = [{"role": "user", "content": "List my files and documents."}]
        body = {"messages": messages, "tools": offered, "stream": streamed}
        if explicit is not None:
            body["parallel_tool_calls"] = explicit

        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=k.APP),
                                     base_url="http://test", headers={"User-Agent": user_agent}) as client:
            async def request():
                response = await client.post("/v1/chat/completions", json=body)
                assert response.status_code == 200, response.text
                if not streamed:
                    choice = response.json()["choices"][0]
                    return choice["message"].get("tool_calls", []), choice["finish_reason"]
                calls = []
                finish = None
                for line in response.text.splitlines():
                    if not line.startswith("data: ") or line == "data: [DONE]":
                        continue
                    for choice in json.loads(line[6:]).get("choices", []):
                        calls.extend(c for c in choice["delta"].get("tool_calls", []) if c.get("id"))
                        finish = choice.get("finish_reason") or finish
                return calls, finish

            def report(calls):
                messages.append({"role": "assistant", "content": "",
                                 "tool_calls": [{key: value for key, value in c.items()
                                                 if key != "index"} for c in calls]})
                messages.extend({"role": "tool", "tool_call_id": c["id"],
                                 "content": "result-" + str(i)} for i, c in enumerate(calls))

            calls, finish = await request()
            assert finish == "tool_calls"
            assert [c["id"] for c in calls] == [c["id"] for c in proposals[:expected]]
            assert set(k.KERNEL._pending_tool_resumes) == {c["id"] for c in calls}
            report(calls)
            calls, finish = await request()
            if expected == 1:
                assert finish == "tool_calls"
                assert [c["id"] for c in calls] == [next_proposal["id"]]
                report(calls)
                calls, finish = await request()
            assert finish == "stop"
            assert not calls
            assert not k.KERNEL._pending_tool_resumes

    asyncio.run(run())


@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("kind", ["policy", "unavailable", "credential", "fence"])
def test_recovery_summary_never_downgrades_owned_failure(monkeypatch, tmp_path, streamed, kind):
    from jack_policy_integrity import PolicyIntegrityCompromised, PolicyIntegrityUnavailable
    from jack_credential_guard import ProtectedCredentialInterrupt, CredentialMatch, CredentialClass
    k = load(monkeypatch, tmp_path, mode="off")
    failures = {
        "policy": PolicyIntegrityCompromised(),
        "unavailable": PolicyIntegrityUnavailable(),
        "credential": ProtectedCredentialInterrupt(CredentialMatch(
            "synthetic", CredentialClass.JACK_API, "synthetic", "release")),
        "fence": k.DurableContinuationFenceUnavailable(),
    }
    failure = failures[kind]

    async def fail_chat(*args, **kwargs):
        raise failure

    async def fail_stream(*args, **kwargs):
        if False:
            yield {}
        raise failure

    async def run():
        monkeypatch.setattr(k.KERNEL, "_optional_recovery_summary_allowed", lambda _: True)
        monkeypatch.setattr(k.KERNEL.backend, "chat", fail_chat)
        monkeypatch.setattr(k.KERNEL.backend, "chat_stream", fail_stream)
        exc = k.ToolRecoveryExhausted(
            state=k.ToolRecoveryState(), history=[{"role": "user", "content": "Inspect source"}],
            stage_key="extended_initial", secondary_system="", usage={})
        with pytest.raises(type(failure)) as caught:
            if streamed:
                async for _ in k.KERNEL._tool_recovery_handoff_stream(exc):
                    pass
            else:
                await k.KERNEL._tool_recovery_handoff_nonstream(exc)
        assert caught.value is failure

    asyncio.run(run())
