"""Dynamic Reasoning policy, cumulative meter and configuration dependencies."""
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
    assert k._dynamic_reasoning_policy(cfg) == (True, 85, 128000, 175)
    assert not k._dynamic_reasoning_status(cfg, backend)["active"]
    cfg.update(backend_rolling_confirmed=True, backend_rolling_model="test-model", backend_rolling_context=64000)
    status = k._dynamic_reasoning_status(cfg, backend)
    assert (status["reasoning_limit"], status["combined_limit"]) == (54400, 112000)
    assert not k._dynamic_reasoning_status(cfg, SimpleNamespace(context_length=256000, _resolved_model="test-model"))["active"]
    large = dict(cfg, backend_rolling_context=256000)
    assert k._dynamic_reasoning_status(large, SimpleNamespace(context_length=256000, _resolved_model="test-model"))["reasoning_limit"] == 128000
    cfg.update(dynamic_reasoning_defaults=False, dynamic_reasoning_rolling=False,
               dynamic_reasoning_percent=90)
    assert not k._dynamic_reasoning_status(cfg, backend)["active"]
    cfg["dynamic_reasoning_rolling"] = True
    assert k._dynamic_reasoning_policy(cfg) == (True, 90, 128000, 175)
    cfg["dynamic_reasoning_defaults"] = True
    assert k._dynamic_reasoning_policy(cfg) == (True, 85, 128000, 175)
    assert cfg["dynamic_reasoning_percent"] == 90
    env = k._config_to_env(cfg)
    assert env["JACK_DYNAMIC_REASONING_PERCENT"] == "90"
    assert "JACK_OUTPUT_BUDGET_TOKENS" not in env


def test_turn_meter_shared_across_inferences_and_combined_ceiling(k):
    cfg = replace(k.CFG, backend_rolling_confirmed=True, backend_rolling_model="test-model",
                  backend_rolling_context=20, dynamic_reasoning_defaults=True)
    backend = SimpleNamespace(context_length=20, _resolved_model="test-model")
    meter = k.GenerationBudgetMonitor()
    token = k._DYNAMIC_REASONING_TURN.set(meter)
    try:
        m = k._dynamic_reasoning_meter(cfg, backend)
        m.begin()
        m.observe("reasoning", "abcd" * 10)
        m.observe("output", "abcd" * 5)
        assert k._dynamic_reasoning_meter(cfg, backend) is m
        m.begin()
        m.observe("reasoning", "abcd" * 7)
        m.observe("output", "abcd" * 13)
        assert m.remaining_total() == 0
        with pytest.raises(k.GenerationBudgetExceeded, match="combined"):
            m.observe("output", "x")
        with pytest.raises(RuntimeError, match="changed"):
            m.configure(cfg, SimpleNamespace(context_length=21))
    finally:
        k._DYNAMIC_REASONING_TURN.reset(token)
    assert k._dynamic_reasoning_meter(cfg, backend).used("reasoning") == 0


def test_meter_usage_reconciliation_and_reasoning_ceiling(k):
    cfg = replace(k.CFG, backend_rolling_confirmed=True, backend_rolling_model="test-model",
                  backend_rolling_context=20, dynamic_reasoning_defaults=True)
    m = k.GenerationBudgetMonitor()
    m.configure(cfg, SimpleNamespace(context_length=20, _resolved_model="test-model"))
    m.begin()
    m.observe("reasoning", "abcd" * 4)
    m.observe("output", "abcd" * 3)
    m.reconcile({"completion_tokens": 10, "completion_tokens_details": {"reasoning_tokens": 6}})
    assert (m.used("reasoning"), m.used("output")) == (6, 4)
    m.begin()
    m.observe("reasoning", "abcd" * 11)
    assert m.remaining_reasoning() == 0
    with pytest.raises(k.GenerationBudgetExceeded, match="reasoning"):
        m.observe("reasoning", "x")


def test_locked_menu_does_not_prompt_for_disabled_budgets(k, monkeypatch):
    cfg = dict(k.CLI_DEFAULTS)
    inputs = iter(["3", "1", "2", "3", "4", "5", "2", "3", "90", ""])
    monkeypatch.setattr(k, "_cli_input", lambda prompt: next(inputs))
    k._edit_dynamic_reasoning(cfg)
    assert cfg["dynamic_reasoning_defaults"] is False
    assert cfg["dynamic_reasoning_rolling"] is True
    assert cfg["dynamic_reasoning_percent"] == 90
    assert cfg["dynamic_reasoning_cap"] == 128000
    assert cfg["dynamic_generation_percent"] == 175
