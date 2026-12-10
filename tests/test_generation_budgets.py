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


def test_defaults_custom_disabled_and_environment(k):
    cfg = dict(k.CLI_DEFAULTS)
    backend = SimpleNamespace(context_length=64000, _resolved_model="test-model")
    assert k._dynamic_reasoning_policy(cfg) == (True, 100, 0, 150)
    assert not k._dynamic_reasoning_status(cfg, backend)["active"]
    cfg.update(backend_rolling_confirmed=True, backend_rolling_model="test-model", backend_rolling_context=64000)
    status = k._dynamic_reasoning_status(cfg, backend)
    assert (status["reasoning_limit"], status["combined_limit"]) == (64000, 96000)
    assert not k._dynamic_reasoning_status(cfg, SimpleNamespace(context_length=256000, _resolved_model="test-model"))["active"]
    large = dict(cfg, backend_rolling_context=256000)
    assert k._dynamic_reasoning_status(large, SimpleNamespace(context_length=256000, _resolved_model="test-model"))["reasoning_limit"] == 256000
    cfg.update(dynamic_reasoning_defaults=False, dynamic_reasoning_rolling=False,
               dynamic_reasoning_percent=90)
    assert not k._dynamic_reasoning_status(cfg, backend)["active"]
    cfg["dynamic_reasoning_rolling"] = True
    assert k._dynamic_reasoning_policy(cfg) == (True, 90, 0, 150)
    cfg["dynamic_reasoning_defaults"] = True
    assert k._dynamic_reasoning_policy(cfg) == (True, 100, 0, 150)
    assert cfg["dynamic_reasoning_percent"] == 90
    env = k._config_to_env(cfg)
    assert env["JACK_DYNAMIC_REASONING_PERCENT"] == "90"
    assert "JACK_OUTPUT_BUDGET_TOKENS" not in env


def test_logical_inference_meter_and_retry_lifecycle(k):
    cfg = replace(k.CFG, reasoning_level="x-high", backend_rolling_confirmed=True,
                  backend_rolling_model="test-model", backend_rolling_context=20)
    backend = SimpleNamespace(context_length=20, _resolved_model="test-model")
    meter = k.GenerationBudgetMonitor()
    token = k._DYNAMIC_REASONING_TURN.set(meter)
    try:
        m = k._dynamic_reasoning_meter(cfg, backend, stage_key="thesis", thinking=True)
        assert m.remaining_total() == 30 and m.remaining_reasoning() == 20
        m.observe("reasoning", "漢" * 10000)
        assert m.remaining_total() == 30 and m.remaining_reasoning() == 20
        m.reconcile({"completion_tokens": 15, "completion_tokens_details": {"reasoning_tokens": 10}})
        assert m.remaining_total() == 15 and m.remaining_reasoning() == 10
        m = k._dynamic_reasoning_meter(cfg, backend, stage_key="thesis", thinking=True)
        assert m.remaining_total() == 15
        m.reconcile({"completion_tokens": 15, "completion_tokens_details": {"reasoning_tokens": 10}})
        assert m.remaining_total() == 0
        with pytest.raises(RuntimeError, match="changed"):
            m.configure(cfg, SimpleNamespace(context_length=21))
        consumed = m
        m = k._dynamic_reasoning_meter(cfg, backend, stage_key="thesis", thinking=True, new_operation=True)
        assert m.remaining_total() == 30
        assert m is not consumed and consumed.remaining_total() == 0
        assert k._DYNAMIC_REASONING_TURN.get() is m
        successor = k.GenerationBudgetMonitor()
        successor.begin("thesis", True)
        successor.configure(cfg, backend)
        assert successor.remaining_total() == 30
    finally:
        k._DYNAMIC_REASONING_TURN.reset(token)


def test_wire_limit_and_exact_exhaustion(k):
    cfg = replace(k.CFG, reasoning_level="x-high", backend_rolling_confirmed=True,
                  backend_rolling_model="test-model", backend_rolling_context=20)
    backend = SimpleNamespace(context_length=20, _resolved_model="test-model")
    m = k.GenerationBudgetMonitor()
    m.begin("thesis", True)
    m.configure(cfg, backend)
    profile = replace(k.STAGES["thesis"], thinking=True)
    payload = {}
    m.apply_request_limits(payload, profile)
    assert payload == {}
    payload = {"chat_template_kwargs": {"thinking_budget": 25}}
    m.apply_request_limits(payload, profile)
    assert payload == {"chat_template_kwargs": {"thinking_budget": 20}, "max_tokens": 30}
    assert not m.exhausted("stop", {"completion_tokens": 30})
    assert not m.exhausted("length", {"completion_tokens": 29})
    assert not m.exhausted("length", {})
    assert m.exhausted("length", {"completion_tokens": 30})
    assert k.GenerationBudgetExceeded("combined", partial_content="partial").public_content() == (
        "partial\n\nJack Kernel Message: Max Output Tokens")


def test_staged_dispatch_memory_and_debugger(k):
    backend = SimpleNamespace(working_context_length=64000, _resolved_model="model",
                              rolling_evidence="observed_native", logical_sequence_limit=0)
    cfg = dict(k.CLI_DEFAULTS, reasoning_level="agentic", agentic_profile="coder")
    s = k._dynamic_reasoning_status(cfg, backend, stage_key="coder_planner")
    assert s["reasoning_limit"] == 0 and s["combined_limit"] == 96000
    s = k._dynamic_reasoning_status(cfg, backend, stage_key="extended_initial")
    assert s["adaptive"] and s["reasoning_limit"] == 64000
    m = k.GenerationBudgetMonitor()
    m.begin("extended_initial", True)
    m.configure(cfg, backend)
    payload = {"chat_template_kwargs": {"thinking_budget": 80000}}
    m.apply_request_limits(payload, replace(k.STAGES["thesis"], thinking=True))
    assert payload == {"chat_template_kwargs": {"thinking_budget": 80000}}
    m.begin("extended_reflection", False)
    m.configure(cfg, backend)
    assert m.remaining_total() is None and m.remaining_reasoning() is None
    cfg["reasoning_level"] = "code-debugging"
    s = k._dynamic_reasoning_status(cfg, backend, stage_key="debug_pass_1")
    assert (s["reasoning_limit"], s["combined_limit"]) == (73600, 105600)
    s = k._dynamic_reasoning_status(cfg, backend, stage_key="debug_summary")
    assert (s["reasoning_limit"], s["combined_limit"]) == (64000, 96000)
    assert not k._dynamic_reasoning_status(cfg, backend, stage_key="debug_intake")["active"]


def test_locked_menu_does_not_prompt_for_disabled_budgets(k, monkeypatch):
    cfg = dict(k.CLI_DEFAULTS)
    inputs = iter(["3", "1", "2", "3", "4", "5", "2", "3", "90", ""])
    monkeypatch.setattr(k, "_cli_input", lambda prompt: next(inputs))
    k._edit_dynamic_reasoning(cfg)
    assert cfg["dynamic_reasoning_defaults"] is False
    assert cfg["dynamic_reasoning_rolling"] is True
    assert cfg["dynamic_reasoning_percent"] == 90
    assert cfg["dynamic_reasoning_cap"] == 0
    assert cfg["dynamic_generation_percent"] == 150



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


def test_native_observation_adapts_next_turn_and_does_not_trust_prompt_sum(k):
    import asyncio
    cfg = replace(k.CFG, reasoning_level="x-high", dynamic_reasoning_defaults=True, backend_rolling_confirmed=False,
                  backend_rolling_probe="", backend_context_length=0)
    backend = k.OpenAICompatibleBackend(cfg)
    try:
        backend._resolved_model = "test-model"
        backend._set_working_context(64000, "loaded-config-a")
        meter = k.GenerationBudgetMonitor()
        meter.configure(cfg, backend)
        assert meter.remaining_total() is None
        backend._observe_native_rolling("test-model", {"prompt_tokens": 63000, "completion_tokens": 2000},
                                        primary=True, terminal=True)
        assert not k._dynamic_reasoning_status(cfg, backend)["active"]
        backend._observe_native_rolling("test-model", {"completion_tokens": 64001},
                                        primary=False, terminal=True)
        assert not k._dynamic_reasoning_status(cfg, backend)["active"]
        backend._observe_native_rolling("test-model", {"completion_tokens": 64001},
                                        primary=True, terminal=True)
        status = k._dynamic_reasoning_status(cfg, backend)
        assert (status["rolling_status"], status["reasoning_limit"], status["combined_limit"]) == (
            "observed_native", 64000, 96000)
        meter.configure(cfg, backend)
        assert meter.remaining_total() is None  # no mid-turn replenishment or activation
        fresh = k.GenerationBudgetMonitor()
        fresh.configure(cfg, backend)
        assert fresh.remaining_total() == 96000
        backend._set_working_context(32000, "loaded-config-b")
        assert not k._dynamic_reasoning_status(cfg, backend)["active"]
        assert k._dynamic_reasoning_status(cfg, backend)["requested_combined_limit"] == 48000
        backend._observe_native_rolling("test-model", {"completion_tokens": 32001},
                                        primary=True, terminal=True)
        assert k._dynamic_reasoning_status(cfg, backend)["combined_limit"] == 48000
    finally:
        asyncio.run(backend.close())


def test_transient_probe_is_bound_to_endpoint_loaded_identity_and_not_saved(k):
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
        assert k._dynamic_reasoning_status(cfg, backend)["rolling_status"] == "boundary_probe"
        backend._set_working_context(4096, "changed-config")
        assert not k._dynamic_reasoning_status(cfg, backend)["active"]
        assert "_rolling_probe" not in k.CLI_DEFAULTS
    finally:
        asyncio.run(backend.close())


@pytest.mark.parametrize("family,category", [
    ("lmstudio", "native"), ("llamacpp", "native"), ("ollama", "native"), ("jan", "native"),
    ("localai", "native"), ("textgen", "native"), ("koboldcpp", "conditional"),
    ("tensorrt", "cyclic"), ("mlx", "conditional"), ("vllm", "cyclic"), ("sglang", "cyclic"),
    ("tgi", "restricted"), ("tabbyapi", "restricted"), ("strata", "restricted"), ("basalt", "restricted"),
])
def test_backend_family_matrix(k, family, category):
    cfg = dict(k.CLI_DEFAULTS, backend_profile="custom", backend_rolling_family=family)
    backend = SimpleNamespace(working_context_length=64000, _resolved_model="model",
                              rolling_evidence="observed_native", logical_sequence_limit=176000)
    status = k._dynamic_reasoning_status(cfg, backend)
    assert status["compatibility"] == category
    assert status["active"] is (category != "restricted")
    if status["active"]:
        assert status["combined_limit"] == 96000
    else:
        assert status["combined_limit"] is None
    cfg.update(dynamic_reasoning_defaults=False, dynamic_reasoning_rolling=False)
    assert not k._dynamic_reasoning_status(cfg, backend)["active"]


def test_cyclic_limits_are_independent_and_per_request(k):
    cfg = dict(k.CLI_DEFAULTS, backend_profile="custom", backend_rolling_family="vllm")
    backend = SimpleNamespace(working_context_length=64000, _resolved_model="model",
                              rolling_evidence="observed_native", logical_sequence_limit=0)
    assert not k._dynamic_reasoning_status(cfg, backend)["active"]
    backend.logical_sequence_limit = 128000
    meter = k.GenerationBudgetMonitor()
    meter.configure(cfg, backend)
    assert meter.remaining_total() == 96000
    assert meter.logical_limit == 128000
    assert k._rolling_request_limit(meter.remaining_total(), meter.logical_limit, meter.context) == 64000
    assert k._rolling_request_limit(20000, 128000, 64000) == 20000
    assert k._rolling_logical_limit("vllm", {"max_model_len": 176000}, None, 200000) == 176000
    assert k._rolling_logical_limit("sglang", {}, {"context_length": 176000}, 0) == 176000
    assert k._rolling_logical_limit("sglang", {}, {"max_total_num_tokens": 200000}, 0) == 0


def test_kobold_and_localai_capacity_distinction(k):
    assert k._koboldcpp_working_context({"value": 64000}, "m")[0] == 64000
    assert k._koboldcpp_working_context({"max_context_length": 64000}, "m") == (0, "")
    assert k._localai_reported_context({"data": [{"id": "m", "context_size": 64000}]}, "m") == 64000
    assert k._localai_reported_context({"data": [{"id": "other", "context_size": 64000}]}, "m") == 0



@pytest.mark.parametrize("level,profile,sensitive,reasoning,total", [
    ("Local Agentic (Preserve Thinking)", "coder", True, 100, 150),
    ("agentic", "flash", True, 0, 150),
    ("agentic", "balanced", True, 100, 150),
    ("agentic", "thorough", True, 100, 150),
    ("inspector", "balanced", True, 100, 150),
    ("code-debugging", "balanced", True, 115, 165),
    ("debug-deep", "balanced", True, 115, 165),
    ("x-high", "balanced", False, 100, 150),
    ("medium", "balanced", False, 100, 150),
    ("low", "balanced", False, 100, 150),
    ("off", "balanced", False, 0, 150),
])
def test_agent_aware_defaults_cutoff_and_custom_override(k, level, profile, sensitive, reasoning, total):
    cfg = dict(k.CLI_DEFAULTS, reasoning_level=level, agentic_profile=profile,
               backend_rolling_confirmed=False, backend_rolling_probe="")
    backend = SimpleNamespace(working_context_length=31999, _resolved_model="model",
                              rolling_evidence="observed_native", logical_sequence_limit=0)
    status = k._dynamic_reasoning_status(cfg, backend)
    assert status["active"] is (not sensitive)
    assert status["rolling_requested"] is True
    assert status["rolling_effectively_requested"] is (not sensitive)
    assert status["agent_minimum_context"] == (32000 if sensitive else None)
    if sensitive:
        assert status["rolling_status"] == "below_agent_context_minimum"
        assert status["reasoning_limit"] is None
        assert status["combined_limit"] is None
        assert status["requested_combined_limit"] is None
    backend.working_context_length = 32000
    status = k._dynamic_reasoning_status(cfg, backend)
    assert status["active"]
    assert (status["reasoning_limit"], status["combined_limit"]) == (32000*reasoning//100, 32000*total//100)
    backend.working_context_length = 64000
    assert k._dynamic_reasoning_status(cfg, backend)["combined_limit"] == 64000*total//100
    backend.working_context_length = 0
    assert k._dynamic_reasoning_status(cfg, backend)["rolling_status"] == "awaiting_loaded_context"
    backend.working_context_length = 4096
    cfg.update(dynamic_reasoning_defaults=False, dynamic_reasoning_rolling=True)
    status = k._dynamic_reasoning_status(cfg, backend)
    assert status["active"]
    assert status["agent_minimum_context"] is None
    assert (status["reasoning_limit"], status["combined_limit"]) == (4096 if reasoning else 0, 6144)
    cfg["dynamic_reasoning_rolling"] = False
    assert k._dynamic_reasoning_status(cfg, backend)["rolling_status"] == "disabled"


@pytest.mark.parametrize("level,profile", [("agentic", "translated"), ("translator", "balanced")])
def test_out_of_scope_stages_not_extended(k, level, profile):
    cfg = dict(k.CLI_DEFAULTS, reasoning_level=level, agentic_profile=profile)
    backend = SimpleNamespace(working_context_length=64000, _resolved_model="model",
                              rolling_evidence="observed_native")
    assert not k._dynamic_reasoning_status(cfg, backend)["active"]


def test_agent_cutoff_adapts_between_turns(k):
    cfg = replace(k.CFG, reasoning_level="agentic", agentic_profile="coder",
                  dynamic_reasoning_defaults=True)
    backend = SimpleNamespace(working_context_length=16000, _resolved_model="model",
                              rolling_evidence="observed_native", logical_sequence_limit=0)
    meter = k.GenerationBudgetMonitor()
    meter.configure(cfg, backend)
    assert meter.remaining_total() is None
    backend.working_context_length = 64000
    meter.configure(cfg, backend)
    assert meter.remaining_total() is None
    new_turn = k.GenerationBudgetMonitor()
    new_turn.configure(cfg, backend)
    assert new_turn.remaining_total() == 96000
    assert "OFF below 32,000 loaded tokens" in k._dynamic_reasoning_display(
        dict(k.CLI_DEFAULTS, reasoning_level="agentic", agentic_profile="coder"))


def test_stage_transition_does_not_replenish_checkpoint_ledger(k):
    cfg = replace(k.CFG, reasoning_level="agentic", agentic_profile="balanced",
                  dynamic_reasoning_defaults=False, backend_rolling_confirmed=True,
                  backend_rolling_model="test-model", backend_rolling_context=64000)
    backend = SimpleNamespace(context_length=64000, _resolved_model="test-model")
    checkpoint = k.GenerationBudgetMonitor()
    token = k._DYNAMIC_REASONING_TURN.set(checkpoint)
    try:
        stage1 = k._dynamic_reasoning_meter(cfg, backend, stage_key="extended_initial", thinking=True)
        assert stage1 is checkpoint
        stage1.reconcile({"completion_tokens": 1000, "completion_tokens_details": {"reasoning_tokens": 700}})
        remaining = stage1.remaining_total()
        memory = k._dynamic_reasoning_meter(cfg, backend, stage_key="extended_reflection", thinking=False)
        assert memory is not checkpoint
        assert memory.remaining_total() is None
        assert checkpoint.remaining_total() == remaining
        assert checkpoint.stage_key == "extended_initial"
        # An authenticated transport retry restoring the old checkpoint still
        # sees the original consumption, even after another stage was dispatched.
        k._DYNAMIC_REASONING_TURN.set(checkpoint)
        retry = k._dynamic_reasoning_meter(cfg, backend, stage_key="extended_initial", thinking=True)
        assert retry is checkpoint and retry.remaining_total() == remaining
    finally:
        k._DYNAMIC_REASONING_TURN.reset(token)
