"""Dynamic Reasoning policy, logical inference meter and configuration dependencies."""
from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import importlib.util
from pathlib import Path
import sys
import uuid

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def k(monkeypatch, tmp_path):
    monkeypatch.setenv("JACK_REASONING_LEVEL", "off")
    monkeypatch.setenv("JACK_FORENSIC_ARCHIVE_MODE", "off")
    monkeypatch.setenv("JACK_AGENTIC_FORENSIC_DB", str(tmp_path / "test.sqlite3"))
    name = "jack_dynamic_reasoning_" + uuid.uuid4().hex
    spec = importlib.util.spec_from_file_location(name, ROOT / "jack_kernel.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


from jack_dynamic_reasoning import (
    BackendQualification, QualificationIdentity, QualifiedBudgetControls,
    RequestMeasurement, qualification_fingerprint,
)


def _qualified(k, monkeypatch, cfg, context=64000, *, transfer=50000):
    identity = QualificationIdentity(cfg.backend_base_url, "test", "build", "runtime",
                                     "test-model", "template", "config", context)
    qualification = BackendQualification(identity, True, True, True, True, True, True)
    async def measure(payload, stage, history, budget):
        return RequestMeasurement(1000, 10, 10, transfer)
    def encode(payload, budget):
        return dict(payload, test_reasoning=budget.reasoning, test_output=budget.output)
    controls = QualifiedBudgetControls(identity, qualification, measure, encode)
    monkeypatch.setattr(k, "discover_qualified_budget_controls", lambda *_: controls)
    cfg = replace(cfg, dynamic_reasoning_session=qualification_fingerprint(identity))
    backend = SimpleNamespace(working_context_length=context, _resolved_model="test-model")
    return cfg, backend, controls


def test_defaults_custom_disabled_and_environment(k, monkeypatch):
    cfg = dict(k.CLI_DEFAULTS)
    backend = SimpleNamespace(working_context_length=64000, _resolved_model="test-model")
    assert k._dynamic_reasoning_policy(cfg) == (True, 0, 0)
    status = k._dynamic_reasoning_status(cfg, backend)
    assert (status["requested_reasoning_limit"], status["requested_output_limit"]) == (63360, 70400)
    assert not status["active"]
    cfg.update(backend_rolling_confirmed=True, backend_rolling_model="test-model", backend_rolling_context=64000)
    assert not k._dynamic_reasoning_status(cfg, backend)["active"]
    cfg.update(dynamic_reasoning_defaults=False, dynamic_reasoning_rolling=False,
               dynamic_reasoning_percent=90, dynamic_output_percent=120)
    assert not k._dynamic_reasoning_status(cfg, backend)["active"]
    cfg["dynamic_reasoning_rolling"] = True
    assert k._dynamic_reasoning_policy(cfg) == (True, 90, 120)
    cfg["dynamic_reasoning_defaults"] = True
    monkeypatch.setenv("JACK_DYNAMIC_REASONING_SESSION", "stale")
    monkeypatch.setenv("JACK_DYNAMIC_GENERATION_PERCENT", "150")
    env = k._config_to_env(cfg)
    assert env["JACK_DYNAMIC_REASONING_PERCENT"] == "90"
    assert env["JACK_DYNAMIC_OUTPUT_PERCENT"] == "120"
    assert "JACK_DYNAMIC_GENERATION_PERCENT" not in env
    assert "JACK_DYNAMIC_REASONING_SESSION" not in env


def test_logical_inference_meter_and_retry_lifecycle(k, monkeypatch):
    cfg, backend, _ = _qualified(k, monkeypatch, replace(k.CFG, reasoning_level="x-high"), 100)
    meter = k.GenerationBudgetMonitor()
    token = k._DYNAMIC_REASONING_TURN.set(meter)
    try:
        m = k._dynamic_reasoning_meter(cfg, backend, stage_key="thesis", thinking=True)
        assert (m.remaining_reasoning(), m.remaining_output()) == (99, 110)
        m.observe("reasoning", "漢" * 10000)
        assert (m.remaining_reasoning(), m.remaining_output()) == (99, 110)
        usage = {"completion_tokens": 50, "completion_tokens_details": {"reasoning_tokens": 40}}
        m.reconcile(usage)
        m.reconcile(usage)
        assert (m.remaining_reasoning(), m.remaining_output()) == (59, 100)
        m = k._dynamic_reasoning_meter(cfg, backend, stage_key="thesis", thinking=True)
        m.reconcile(usage)
        assert (m.remaining_reasoning(), m.remaining_output()) == (19, 90)
        consumed = m
        m = k._dynamic_reasoning_meter(cfg, backend, stage_key="thesis", thinking=True, new_operation=True)
        assert (m.remaining_reasoning(), m.remaining_output()) == (99, 110)
        assert m is not consumed and consumed.remaining_output() == 90
        assert k._DYNAMIC_REASONING_TURN.get() is m
    finally:
        k._DYNAMIC_REASONING_TURN.reset(token)


def test_qualified_request_controls_and_exact_exhaustion(k, monkeypatch):
    import asyncio
    cfg, backend, controls = _qualified(k, monkeypatch, replace(k.CFG, reasoning_level="x-high"))
    m = k.GenerationBudgetMonitor()
    m.begin("thesis", True)
    m.configure(cfg, backend)
    payload = {"messages": [{"role": "user", "content": "task"}], "max_tokens": 7}
    encoded = asyncio.run(m.prepare_request(payload, []))
    assert encoded == dict(payload, test_reasoning=63360, test_output=70400)
    assert "test_output" not in payload
    usage = {"completion_tokens": 70420, "completion_tokens_details": {"reasoning_tokens": 20}}
    assert not m.exhausted("stop", usage)
    assert m.exhausted("length", usage)
    assert not m.exhausted("length", {"completion_tokens": 70420})
    assert not m.exhausted("length", {"completion_tokens": 63360,
                                    "completion_tokens_details": {"reasoning_tokens": 63360}})
    assert k.GenerationBudgetExceeded("output", partial_content="partial").public_content() == (
        "partial\n\nJack Kernel Message: Max Output Tokens")
    backend.working_context_length = 32000
    m.configure(cfg, backend)
    assert asyncio.run(m.prepare_request(payload, [])) == payload


@pytest.mark.parametrize("p,q,notice", [
    (60799, 17000, None),
    (60800, 60799, "COMPACTION_REQUIRED"),
    (61440, 61000, None),
    (61440, None, None),
    (65000, 62000, "COMPACTION_REQUIRED"),
    (65000, 64500, "MAX_CONTEXT"),
])
def test_exact_receiving_headroom_admission(k, monkeypatch, p, q, notice):
    import asyncio
    cfg, backend, controls = _qualified(k, monkeypatch, replace(k.CFG, reasoning_level="x-high"))
    async def measure(payload, stage, history, budget):
        return RequestMeasurement(p, 10, 10, without_retained_output=q)
    monkeypatch.setattr(k, "discover_qualified_budget_controls",
                        lambda *_: replace(controls, measure=measure))
    meter = k.GenerationBudgetMonitor()
    meter.begin("thesis", True)
    meter.configure(cfg, backend)
    payload = {"messages": [{"role": "user", "content": "task"}]}
    if notice is None:
        assert asyncio.run(meter.prepare_request(payload, []))["test_output"] == 70400
    else:
        with pytest.raises(k.GenerationBudgetExceeded) as caught:
            asyncio.run(meter.prepare_request(payload, []))
        assert caught.value.message == getattr(k, notice)
        assert meter.accounting.reconciled


def test_startup_only_qualified_and_session_bound(k, monkeypatch):
    cfg = dict(k.CLI_DEFAULTS)
    prompts = []
    monkeypatch.setattr(k, "_cli_input", lambda p: prompts.append(p) or "")
    assert k._dynamic_reasoning_startup(cfg) == ""
    assert prompts == []
    _, _, controls = _qualified(k, monkeypatch, k.CFG)
    cfg["backend_base_url"] = controls.current.endpoint
    cfg["backend_model"] = controls.current.model
    assert k._dynamic_reasoning_startup(cfg) == qualification_fingerprint(controls.current)
    assert prompts == ["Enable Dynamic Reasoning? [Y/n]: "]
    monkeypatch.setattr(k, "_cli_input", lambda _: "n")
    assert k._dynamic_reasoning_startup(cfg) == ""
    cfg["backend_base_url"] = "http://different/v1"
    assert k._dynamic_reasoning_startup(cfg) == ""


def test_staged_dispatch_memory_and_debugger(k):
    backend = SimpleNamespace(working_context_length=64000, _resolved_model="model")
    cfg = dict(k.CLI_DEFAULTS, reasoning_level="agentic", agentic_profile="coder")
    def amounts(stage):
        s = k._dynamic_reasoning_status(cfg, backend, stage_key=stage)
        assert not s["active"]
        return s["requested_reasoning_limit"], s["requested_output_limit"]
    assert amounts("coder_planner") == (0, 48000)
    assert amounts("extended_initial") == (63360, 96000)
    assert amounts("extended_reflection") == (0, 32000)
    cfg["coder_planner_profile"] = "thorough"
    assert amounts("extended_reflection") == (63360, 32000)
    cfg.update(reasoning_level="inspector", agentic_profile="flash")
    assert amounts("extended_reflection") == (None, None)
    cfg["reasoning_level"] = "code-debugging"
    assert amounts("debug_pass_1") == (73600, 32000)
    assert amounts("debug_summary") == (63360, 70400)
    assert amounts("debug_intake") == (None, None)


def test_locked_menu_does_not_prompt_for_disabled_budgets(k, monkeypatch):
    cfg = dict(k.CLI_DEFAULTS, reasoning_level="x-high")
    inputs = iter(["3", "1", "2", "3", "4", "5", "2", "3", "90", "4", "120", ""])
    monkeypatch.setattr(k, "_cli_input", lambda prompt: next(inputs))
    k._edit_dynamic_reasoning(cfg)
    assert cfg["dynamic_reasoning_defaults"] is False
    assert cfg["dynamic_reasoning_rolling"] is True
    assert cfg["dynamic_reasoning_percent"] == 90
    assert cfg["dynamic_output_percent"] == 120


def test_adaptive_capacity_uses_loaded_metadata_not_advertised_maximum(k):
    payload = {"models": [{"type": "llm", "key": "model", "max_context_length": 262144,
                            "loaded_instances": [{"id": "model", "config": {"context_length": 64000}}]}]}
    selected = k._parse_lmstudio_v1_loaded_llms(payload)[0]
    assert selected["working_context_length"] == 64000
    payload["models"][0]["loaded_instances"][0]["config"] = {}
    selected = k._parse_lmstudio_v1_loaded_llms(payload)[0]
    assert selected["working_context_length"] == 0
    assert selected["context_length"] == 262144
    assert k._llamacpp_working_context({"id": "model", "max_model_len": 176000}) == (0, "")
    context, signature = k._llamacpp_working_context({
        "id": "model", "owned_by": "llamacpp", "meta": {"n_ctx": 64000, "n_ctx_train": 262144}})
    assert context == 64000 and signature
    assert k._ollama_working_context({"models": [{"name": "model", "context_length": 64000}]}, "model")[0] == 64000


def test_rolling_observation_never_activates_unqualified_controls(k):
    import asyncio
    cfg = replace(k.CFG, reasoning_level="x-high", dynamic_reasoning_defaults=True,
                  backend_rolling_confirmed=False, backend_rolling_probe="", backend_context_length=0)
    backend = k.OpenAICompatibleBackend(cfg)
    try:
        backend._resolved_model = "test-model"
        backend._set_working_context(64000, "loaded-config-a")
        backend._observe_native_rolling("test-model", {"prompt_tokens": 63000, "completion_tokens": 2000},
                                        primary=True, terminal=True)
        assert not backend.rolling_evidence
        backend._observe_native_rolling("test-model", {"completion_tokens": 64001},
                                        primary=True, terminal=True)
        assert backend.rolling_evidence == "observed_native"
        status = k._dynamic_reasoning_status(cfg, backend)
        assert status["rolling_evidence"] == "observed_native"
        assert not status["active"]
        assert status["requested_output_limit"] == 70400
        backend._set_working_context(32000, "loaded-config-b")
        assert not backend.rolling_evidence
    finally:
        asyncio.run(backend.close())


def test_transient_rolling_probe_is_not_full_qualification(k):
    import asyncio
    import json
    cfg = replace(k.CFG, dynamic_reasoning_defaults=True, backend_rolling_confirmed=False,
                  backend_base_url="http://127.0.0.1:1234/v1", backend_profile="lmstudio",
                  backend_context_length=0, backend_rolling_probe=json.dumps({
                      "endpoint": "http://127.0.0.1:1234/v1", "profile": "lmstudio",
                      "identity": ["test-model", 4096, "loaded-config"], "completion_tokens": 4160}))
    backend = k.OpenAICompatibleBackend(cfg)
    try:
        backend._resolved_model = "test-model"
        backend._set_working_context(4096, "loaded-config")
        status = k._dynamic_reasoning_status(cfg, backend)
        assert status["rolling_evidence"] == "boundary_probe"
        assert not status["active"]
        backend._set_working_context(4096, "changed-config")
        assert not backend.rolling_evidence
        assert "_rolling_probe" not in k.CLI_DEFAULTS
    finally:
        asyncio.run(backend.close())


@pytest.mark.parametrize("family", [
    "lmstudio", "llamacpp", "ollama", "jan", "localai", "textgen", "koboldcpp",
    "tensorrt", "mlx", "vllm", "sglang", "tgi", "tabbyapi", "strata", "basalt",
])
def test_server_family_is_not_qualification(k, family):
    cfg = dict(k.CLI_DEFAULTS, backend_profile="custom", backend_rolling_family=family)
    backend = SimpleNamespace(working_context_length=64000, _resolved_model="model",
                              rolling_evidence="observed_native", logical_sequence_limit=176000)
    status = k._dynamic_reasoning_status(cfg, backend)
    assert not status["active"]
    assert status["reasoning_limit"] is None and status["output_limit"] is None


def test_kobold_and_localai_capacity_distinction(k):
    assert k._koboldcpp_working_context({"value": 64000}, "m")[0] == 64000
    assert k._koboldcpp_working_context({"max_context_length": 64000}, "m") == (0, "")
    assert k._localai_reported_context({"data": [{"id": "m", "context_size": 64000}]}, "m") == 64000
    assert k._localai_reported_context({"data": [{"id": "other", "context_size": 64000}]}, "m") == 0



@pytest.mark.parametrize("level,profile,sensitive,reasoning,output", [
    ("Local Agentic (Preserve Thinking)", "coder", True, 99, 150),
    ("agentic", "flash", True, 0, 110),
    ("agentic", "balanced", True, 99, 110),
    ("agentic", "thorough", True, 99, 110),
    ("inspector", "balanced", True, 99, 110),
    ("code-debugging", "balanced", True, 115, 50),
    ("debug-deep", "balanced", True, 115, 50),
    ("x-high", "balanced", False, 99, 110),
    ("medium", "balanced", False, 99, 110),
    ("high", "balanced", False, 99, 110),
    ("off", "balanced", False, 0, 110),
])
def test_agent_aware_defaults_cutoff_and_custom_override(k, level, profile, sensitive, reasoning, output):
    cfg = dict(k.CLI_DEFAULTS, reasoning_level=level, agentic_profile=profile)
    backend = SimpleNamespace(working_context_length=31999, _resolved_model="model")
    status = k._dynamic_reasoning_status(cfg, backend)
    assert not status["active"]
    assert status["rolling_effectively_requested"] is (not sensitive)
    assert status["agent_minimum_context"] == (32000 if sensitive else None)
    if sensitive:
        assert status["rolling_status"] == "below_agent_context_minimum"
        assert status["requested_output_limit"] is None
    backend.working_context_length = 32000
    status = k._dynamic_reasoning_status(cfg, backend)
    assert not status["active"]
    assert (status["requested_reasoning_limit"], status["requested_output_limit"]) == (32000*reasoning//100, 32000*output//100)
    backend.working_context_length = 0
    assert k._dynamic_reasoning_status(cfg, backend)["rolling_status"] == "awaiting_loaded_context"
    backend.working_context_length = 4096
    cfg.update(dynamic_reasoning_defaults=False, dynamic_reasoning_rolling=True)
    status = k._dynamic_reasoning_status(cfg, backend)
    assert not status["active"] and status["agent_minimum_context"] is None
    assert status["requested_output_limit"] == 4096*output//100
    cfg["dynamic_reasoning_rolling"] = False
    assert k._dynamic_reasoning_status(cfg, backend)["rolling_status"] == "disabled"


@pytest.mark.parametrize("level,profile", [("agentic", "translated"), ("translator", "balanced")])
def test_out_of_scope_stages_not_extended(k, level, profile):
    cfg = dict(k.CLI_DEFAULTS, reasoning_level=level, agentic_profile=profile)
    backend = SimpleNamespace(working_context_length=64000, _resolved_model="model")
    assert k._dynamic_reasoning_status(cfg, backend)["requested_output_limit"] is None


def test_stage_transition_does_not_replenish_checkpoint_ledger(k, monkeypatch):
    cfg, backend, _ = _qualified(k, monkeypatch, replace(k.CFG, reasoning_level="agentic", agentic_profile="balanced"))
    checkpoint = k.GenerationBudgetMonitor()
    token = k._DYNAMIC_REASONING_TURN.set(checkpoint)
    try:
        stage1 = k._dynamic_reasoning_meter(cfg, backend, stage_key="extended_initial", thinking=True)
        assert stage1 is checkpoint
        stage1.reconcile({"completion_tokens": 1000, "completion_tokens_details": {"reasoning_tokens": 700}})
        remaining = stage1.remaining_output()
        memory = k._dynamic_reasoning_meter(cfg, backend, stage_key="extended_reflection", thinking=False)
        assert memory is not checkpoint and memory.remaining_output() == 32000
        assert checkpoint.remaining_output() == remaining
        k._DYNAMIC_REASONING_TURN.set(checkpoint)
        retry = k._dynamic_reasoning_meter(cfg, backend, stage_key="extended_initial", thinking=True)
        assert retry is checkpoint and retry.remaining_output() == remaining
    finally:
        k._DYNAMIC_REASONING_TURN.reset(token)


@pytest.mark.parametrize("kind,message_name,rearmed", [
    ("admission", "COMPACTION_REQUIRED", True),
    ("admission", "MAX_CONTEXT", True),
    ("output", "MAX_OUTPUT", False),
])
def test_audit_capacity_disposition_preserves_only_admission_checkpoint(k, kind, message_name, rearmed):
    import asyncio
    import time
    async def exercise():
        active = k.KERNEL
        call_id = "audit-capacity-" + message_name
        meter = k.GenerationBudgetMonitor()
        state = k.PendingToolResume(
            resume_id=call_id, stage_key="thesis",
            history=[{"role": "user", "content": "inspect"},
                     {"role": "assistant", "content": "", "tool_calls": [
                         {"id": call_id, "type": "function", "function": {
                             "name": "read", "arguments": '{"path":"test.txt"}'}}]}],
            secondary_system="", usage={}, tools=None, tool_choice=None,
            expected_tool_call_ids=(call_id,), created_at=time.time(),
            generation_budget=meter)
        active._pending_authority.register(state)
        active._pending_tool_resumes[call_id] = state
        messages = [{"role": "tool", "tool_call_id": call_id, "content": "evidence"}]
        try:
            with pytest.raises(k.GenerationBudgetExceeded):
                async with active._request_resume_scope():
                    assert (await active._consume_pending_tool_resume(messages))[0] is state
                    raise k.GenerationBudgetExceeded(kind, message=getattr(k, message_name))
            assert not state.in_flight
            assert (call_id in active._pending_tool_resumes) is rearmed
            if rearmed:
                assert state.generation_budget is meter
                assert state.accepted_tool_results[0]["content"] == "evidence"
                async with active._request_resume_scope():
                    with pytest.raises(k.HTTPException):
                        await active._consume_pending_tool_resume([
                            {**messages[0], "content": "substituted"}])
                    assert (await active._consume_pending_tool_resume(messages))[0] is state
        finally:
            await active._retire_pending_tool_resume(state)
    asyncio.run(exercise())


def test_audit_admission_is_not_output_exhaustion_on_either_wire(k, monkeypatch):
    import asyncio
    import json
    import jack_responses_compat as compat
    async def exercise():
        async def fail_run(body):
            raise k.GenerationBudgetExceeded("admission", message=k.COMPACTION_REQUIRED)
        async def fail_stream(body):
            if False:
                yield b""
            raise k.GenerationBudgetExceeded("admission", message=k.COMPACTION_REQUIRED)
        monkeypatch.setattr(k.KERNEL, "_run_impl", fail_run)
        monkeypatch.setattr(k.KERNEL, "_stream_impl", fail_stream)
        with pytest.raises(k.HTTPException) as caught:
            await k.KERNEL.run({"messages": []})
        assert caught.value.status_code == 409
        assert caught.value.detail == k.COMPACTION_REQUIRED
        wire = [chunk async for chunk in k._safe_public_stream({"messages": []})]
        error = json.loads(wire[0].decode().splitlines()[0][6:])["error"]
        assert error["code"] == "jack_context_admission"
        assert error["message"] == k.COMPACTION_REQUIRED
        assert b'"finish_reason": "length"' not in b"".join(wire)
        response = b"".join([chunk async for chunk in compat._stream(k, {"messages": []}, {})])
        assert b"response.failed" in response
        assert b"jack_context_admission" in response
        assert k.COMPACTION_REQUIRED.encode() in response
        assert b"response.completed" not in response
    asyncio.run(exercise())

def test_omni_output_exhaustion_without_reported_usage_is_not_a_secondary_error(k, monkeypatch):
    import asyncio
    import jack_responses_compat as compat
    async def fail(_):
        raise k.GenerationBudgetExceeded("output", partial_content="Safe partial work")
    monkeypatch.setattr(k.KERNEL, "_run_impl", fail)
    result = asyncio.run(k.KERNEL.run({"messages": []}))
    assert result.finish_reason == "length"
    assert result.usage == {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    assert "Safe partial work" in result.content and k.MAX_OUTPUT in result.content
    rendered = compat._nonstream(k, result, {})
    assert rendered["status"] == "incomplete"
    assert rendered["incomplete_details"] == {"reason": "max_output_tokens"}
    assert rendered["output_text"] == result.content
    # Internal stage output is not an answer, while a genuine partial
    # nonstream answer is retained. Streaming must not duplicate it.
    for stage in ("coder_planner", "extended_reflection", "debug_pass_1"):
        interrupted = k.GenerationBudgetExceeded(
            "output", partial_content="Internal draft", stage_key=stage)
        assert interrupted.public_content() == k.MAX_OUTPUT
    partial = k.GenerationBudgetExceeded(
        "output", partial_content="Safe partial work", stage_key="thesis")
    assert partial.public_content() == "Safe partial work\n\n" + k.MAX_OUTPUT
    streamed = k.GenerationBudgetExceeded(
        "output", partial_content="Already sent", stage_key="thesis", streamed=True)
    assert streamed.public_content() == k.MAX_OUTPUT
    monkeypatch.setattr(k, "ULTRA_MODE", True)
    synthesis = k.GenerationBudgetExceeded(
        "output", partial_content="Already sent", stage_key="extended_synthesis", streamed=True)
    assert synthesis.public_content() == k.MAX_OUTPUT
    monkeypatch.setattr(k, "AGENTIC_MODE", True)
    provisional = k.GenerationBudgetExceeded(
        "output", partial_content="Uncommitted answer", stage_key="extended_initial", streamed=True)
    assert provisional.public_content() == "Uncommitted answer\n\n" + k.MAX_OUTPUT
    token = k._JSON_OBJECT_OUTPUT.set({"type": "json_object"})
    try:
        structured = k.GenerationBudgetExceeded(
            "output", partial_content='{"partial":', stage_key="thesis")
        assert structured.public_content() == '{"partial":'
    finally:
        k._JSON_OBJECT_OUTPUT.reset(token)

def test_omni_receiving_model_qualification_does_not_renew_consumed_inference(k, monkeypatch):
    import asyncio
    cfg, backend, controls = _qualified(k, monkeypatch, replace(k.CFG, reasoning_level="x-high"))
    meter = k.GenerationBudgetMonitor()
    meter.begin("thesis", True)
    meter.configure(cfg, backend)
    ledger = meter.accounting
    meter.reconcile({"completion_tokens": 50, "completion_tokens_details": {"reasoning_tokens": 40}})
    remaining = (meter.remaining_reasoning(), meter.remaining_output())
    meter.begin("thesis", True)
    backend._resolved_model = "different-model"
    meter.configure(cfg, backend)
    assert meter.accounting is ledger
    assert (meter.remaining_reasoning(), meter.remaining_output()) == remaining
    assert meter._controls is None
    with pytest.raises(k.TaskContinuationUnavailable, match="Remaining inference allowance"):
        asyncio.run(meter.prepare_request({"messages": []}, []))
    # Restoring compatible accounting is not a task/model ownership condition.
    # The original logical operation and its consumed allowance remain intact.
    backend._resolved_model = "test-model"
    meter.configure(cfg, backend)
    assert meter._controls is controls
    assert meter.accounting is ledger
    assert (meter.remaining_reasoning(), meter.remaining_output()) == remaining


def test_omni_new_inference_can_select_other_qualified_receiver(k, monkeypatch):
    import asyncio
    cfg, backend, controls = _qualified(k, monkeypatch, replace(k.CFG, reasoning_level="x-high"))
    fresh = k.GenerationBudgetMonitor()
    fresh.begin("thesis", True)
    identity = replace(controls.current, model="other-model", context=32000)
    qualification = replace(controls.qualification, identity=identity)
    receiver = replace(controls, current=identity, qualification=qualification)
    monkeypatch.setattr(k, "discover_qualified_budget_controls", lambda *_: receiver)
    cfg = replace(cfg, dynamic_reasoning_session=qualification_fingerprint(identity))
    backend._resolved_model = "other-model"
    backend.working_context_length = 32000
    fresh.configure(cfg, backend)
    assert fresh.model == "other-model"
    assert fresh.remaining_reasoning() == 31680
    assert fresh.remaining_output() == 35200
    assert asyncio.run(fresh.prepare_request({"messages": []}, []))["test_output"] == 35200


@pytest.mark.parametrize("failure", ["missing_measurement", "measurement_error",
                                    "missing_encoder", "inadequate_remaining",
                                    "unknown_usage"])
def test_omni_extended_retry_does_not_fall_back_to_fresh_conventional_allowance(
        k, monkeypatch, failure):
    import asyncio

    async def run():
        cfg, backend, controls = _qualified(
            k, monkeypatch, replace(k.CFG, reasoning_level="x-high"))
        meter = k.GenerationBudgetMonitor()
        meter.begin("thesis", True)
        meter.configure(cfg, backend)
        payload = {"messages": [{"role": "user", "content": "task"}], "max_tokens": 7}
        first = await meter.prepare_request(payload, [])
        assert first["test_output"] == 70400
        usage = {"completion_tokens": 50, "completion_tokens_details": {"reasoning_tokens": 40}}
        meter.reconcile(None if failure == "unknown_usage" else usage)
        ledger = meter.accounting
        remaining = (meter.remaining_reasoning(), meter.remaining_output())
        meter.begin("thesis", True)
        meter.configure(cfg, backend)

        async def measure(*args):
            if failure == "measurement_error":
                raise ValueError("measurement unavailable")
            if failure == "missing_measurement":
                return None
            if failure == "inadequate_remaining":
                return RequestMeasurement(1000, 63360, 70400)
            return await controls.measure(*args)

        def encode(*args):
            return None if failure == "missing_encoder" else controls.encode(*args)

        meter._controls = replace(controls, measure=measure, encode=encode)
        with pytest.raises(k.TaskContinuationUnavailable, match="Remaining inference allowance"):
            await meter.prepare_request(payload, [])
        assert meter.accounting is ledger
        assert (meter.remaining_reasoning(), meter.remaining_output()) == remaining
        assert meter.applied_output is None
        assert meter.accounting.reconciled
        # A known pre-dispatch rejection consumes nothing. Once exact controls
        # return the same logical operation may use its remaining allowance.
        meter.begin("thesis", True)
        meter.configure(cfg, backend)
        if failure == "unknown_usage":
            with pytest.raises(k.TaskContinuationUnavailable):
                await meter.prepare_request(payload, [])
        else:
            retry = await meter.prepare_request(payload, [])
            assert retry["test_reasoning"] == remaining[0]
            assert retry["test_output"] == remaining[1]
        assert payload == {"messages": [{"role": "user", "content": "task"}], "max_tokens": 7}

    asyncio.run(run())


def test_omni_fresh_measurement_failure_preserves_conventional_fallback(k, monkeypatch):
    import asyncio
    cfg, backend, controls = _qualified(
        k, monkeypatch, replace(k.CFG, reasoning_level="x-high"))
    meter = k.GenerationBudgetMonitor()
    meter.begin("thesis", True)
    meter.configure(cfg, backend)

    async def measure(*args):
        return None

    meter._controls = replace(controls, measure=measure)
    payload = {"messages": []}
    assert asyncio.run(meter.prepare_request(payload, [])) is payload
    assert not meter.requires_preserved_controls()
