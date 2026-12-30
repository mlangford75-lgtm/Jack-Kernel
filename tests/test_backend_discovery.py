"""Backend discovery is a launcher-only, explicitly authorized operation."""
import ast
import copy
import json
import time
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import httpx
import pytest


@pytest.fixture
def discovery(monkeypatch):
    # Load the actual production functions without initializing the full kernel.
    # Integration with the secured launcher is covered by the existing suite.
    source = ast.parse((Path(__file__).resolve().parents[1] / "jack_kernel.py").read_text(encoding="utf-8"))
    wanted = {"_probe_backend_models", "_discover_local_backends", "_prepare_backend_for_start",
              "_clear_backend_credentials", "_apply_backend_preset", "_normalize_backend_profile",
              "_match_loaded_lmstudio_model", "_backend_profile_key", "_probe_ready_backend",
              "_backend_selection_choices", "_local_inference_listeners", "_select_backend_candidate"}
    assignments = {"BACKEND_PRESETS", "_BACKEND_PROFILE_ALIASES", "_BACKEND_PROBE_SELF"}
    nodes = []
    for node in source.body:
        if isinstance(node, ast.FunctionDef) and node.name in wanted:
            nodes.append(node)
        elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in assignments for t in node.targets):
            nodes.append(node)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id in assignments:
            nodes.append(node)
    class Back(Exception):
        pass
    ns = dict(Any=Any, Dict=Dict, List=List, Tuple=Tuple, httpx=httpx, json=json,
              copy=copy, time=time, sys=sys, subprocess=subprocess, _ReturnToMainMenu=Back,
              _profile_env_api_key=lambda _: "", _backend_headers_from_cli=lambda _: {"Authorization": "old-secret"})
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "<backend discovery>", "exec"), ns)
    ns["_query_lmstudio_loaded_models_cli"] = lambda _: [{"instance_id": "model", "model_key": "model"}]
    ns["_real_local_inference_listeners"] = ns["_local_inference_listeners"]
    ns["_local_inference_listeners"] = lambda: []
    return ns


def config():
    return {"port": 8001, "backend_profile": "custom", "backend_base_url": "http://127.0.0.1:8000/v1",
            "backend_model": "old", "backend_api_key": "old-secret", "backend_auth_mode": "bearer",
            "backend_extra_headers": {"X-Secret": "old-secret"}, "backend_context_length": 123,
            "api_key": "agent-secret", "agentic_profile": "coder", "coder_planner_profile": "flash"}


def test_probe_api_shape_and_no_redirects(discovery, monkeypatch):
    actual = httpx.Client
    seen = []
    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"data": [{"id": "m"}, {"id": "m"}, {"id": "n"}]})
    def client(**kwargs):
        assert kwargs["follow_redirects"] is False
        assert kwargs["trust_env"] is False
        return actual(transport=httpx.MockTransport(handler), **kwargs)
    monkeypatch.setattr(httpx, "Client", client)
    probe = discovery["_probe_backend_models"]
    assert probe("http://127.0.0.1:1234/v1", {}, local_discovery=True) == ("available", ["m", "n"])
    assert seen[0].method == "GET"
    assert str(seen[0].url) == "http://127.0.0.1:1234/v1/models"
    assert "authorization" not in seen[0].headers
    assert probe("http://example.org/v1", {}, local_discovery=True)[0] != "available"
    assert probe("http://127.0.0.1:1234/v1", {"Authorization": "secret"}, local_discovery=True)[0] != "available"
    assert len(seen) == 1


@pytest.mark.parametrize("status,payload,expected", [(302, {}, "HTTP 302"), (200, {"data": []}, "available")])
def test_probe_rejects_non_backend_responses(discovery, monkeypatch, status, payload, expected):
    actual = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda **kw: actual(
        transport=httpx.MockTransport(lambda _: httpx.Response(status, json=payload)), **kw))
    assert discovery["_probe_backend_models"]("http://127.0.0.1:1234/v1", {}, local_discovery=True) == (expected, [])


def test_discovery_never_reuses_credentials_or_probes_listener(discovery):
    cfg = config()
    cfg["port"] = 8080
    seen = []
    def probe(base, headers, *, local_discovery=False):
        seen.append(base)
        assert headers == {} and local_discovery
        return ("available", ["model"])
    discovery["_probe_backend_models"] = probe
    discovery["_profile_env_api_key"] = lambda p: "secret" if p == "ollama" else ""
    choices = discovery["_discover_local_backends"](cfg)
    assert ("lmstudio", "http://127.0.0.1:1234/v1", ["model"]) in choices
    assert all(not any(":" + port + "/" in url for port in ("8000", "8080", "11434")) for url in seen)
    assert len(seen) == len(set(seen))


def test_healthy_config_does_not_prompt_or_switch(discovery):
    cfg = config()
    before = copy.deepcopy(cfg)
    discovery["_probe_backend_models"] = lambda *a, **k: ("available", ["old"])
    discovery["_cli_input"] = lambda _: pytest.fail("Unexpected prompt")
    assert discovery["_prepare_backend_for_start"](cfg)
    assert cfg == before


@pytest.mark.parametrize("answer", ["", "9" * 5000])
def test_decline_leaves_configuration_unchanged(discovery, answer):
    cfg = config()
    before = copy.deepcopy(cfg)
    discovery["_probe_backend_models"] = lambda *a, **k: ("unreachable", [])
    discovery["_discover_local_backends"] = lambda _: [("lmstudio", "http://127.0.0.1:1234/v1", ["m"])]
    discovery["_cli_input"] = lambda _: answer
    assert not discovery["_prepare_backend_for_start"](cfg)
    assert cfg == before


@pytest.mark.parametrize("profile,port,answers,model", [("lmstudio", 1234, ["1", "2", "yes"], "second")])
def test_confirmed_switch_preserves_agent_and_clears_credentials(discovery, profile, port, answers, model):
    cfg = config()
    target = f"http://127.0.0.1:{port}/v1"
    def probe(url, headers, *, local_discovery=False):
        if url == target:
            assert headers == {} and local_discovery
            return "available", ["first", "second"]
        return "unreachable", []
    discovery["_probe_backend_models"] = probe
    discovery["_query_lmstudio_loaded_models_cli"] = lambda _: [
        {"instance_id": "first", "model_key": "first"},
        {"instance_id": "second", "model_key": "second"}]
    discovery["_discover_local_backends"] = lambda _: [(profile, target, ["first", "second"])]
    replies = iter(answers)
    discovery["_cli_input"] = lambda _: next(replies)
    assert discovery["_prepare_backend_for_start"](cfg)
    assert cfg["backend_base_url"] == target and cfg["backend_model"] == model
    assert cfg["backend_profile"] == profile and cfg["backend_context_length"] == 0
    assert cfg["backend_api_key"] == "" and cfg["backend_extra_headers"] == {}
    assert cfg["api_key"] == "agent-secret" and cfg["port"] == 8001
    assert cfg["agentic_profile"] == "coder" and cfg["coder_planner_profile"] == "flash"


def test_disappearing_candidate_cannot_be_committed(discovery):
    cfg = config()
    before = copy.deepcopy(cfg)
    discovery["_probe_backend_models"] = lambda *a, **k: ("unreachable", [])
    discovery["_discover_local_backends"] = lambda _: [("lmstudio", "http://127.0.0.1:1234/v1", ["m"])]
    replies = iter(["1", "yes"])
    discovery["_cli_input"] = lambda _: next(replies)
    assert not discovery["_prepare_backend_for_start"](cfg)
    assert cfg == before


def test_known_jack_endpoint_cannot_be_kept(discovery):
    cfg = config()
    discovery["_probe_backend_models"] = lambda *a, **k: (discovery["_BACKEND_PROBE_SELF"], [])
    discovery["_discover_local_backends"] = lambda _: []
    discovery["_cli_input"] = lambda _: "0"
    assert not discovery["_prepare_backend_for_start"](cfg)


def test_lmstudio_loaded_instance_id_precedes_shared_family_key(discovery):
    match = discovery["_match_loaded_lmstudio_model"]
    first = {"model_key": "ling", "instance_id": "ling", "context_length": 32768}
    second = {"model_key": "ling", "instance_id": "ling:2", "context_length": 65536}
    for candidates in ([first, second], [second, first]):
        assert match(candidates, "ling") == [first]
        assert match(candidates, "ling:2") == [second]
        assert match(candidates, "") == []
        assert match(candidates, "not-loaded") == []
    # A family-only selector with multiple loaded instances remains ambiguous.
    family_only = [{**first, "instance_id": "ling:1"}, second]
    assert match(family_only, "ling") == family_only
    assert match(family_only[:1], "ling") == family_only[:1]
    # Duplicate exact identities are never resolved arbitrarily.
    duplicate = {**first, "context_length": 16384}
    assert match([first, second, duplicate], "ling") == [first, duplicate]


def test_custom_listening_ports_and_unloaded_lmstudio(discovery):
    cfg = config()
    discovery["_local_inference_listeners"] = lambda: [
        ("llamacpp", "http://127.0.0.1:18088/v1"),
        ("lmstudio", "http://127.0.0.1:19000/v1"),
        ("llamacpp", "http://127.0.0.1:8001/v1")]
    discovery["_probe_backend_models"] = lambda *a, **kw: ("available", ["downloaded"])
    discovery["_query_lmstudio_loaded_models_cli"] = lambda c: (
        [] if ":19000/" in c["backend_base_url"] else [{"instance_id": "loaded"}])
    choices = discovery["_discover_local_backends"](cfg)
    assert ("llamacpp", "http://127.0.0.1:18088/v1", ["downloaded"]) in choices
    assert ("lmstudio", "http://127.0.0.1:1234/v1", ["loaded"]) in choices
    assert not any(":19000/" in x[1] or ":8001/" in x[1] for x in choices)


def test_reachable_server_with_missing_model_offers_recovery(discovery):
    cfg = config()
    discovery["_probe_backend_models"] = lambda *a, **kw: ("available", ["new"])
    discovery["_discover_local_backends"] = lambda _: []
    replies = iter(["1", "yes"])
    discovery["_cli_input"] = lambda _: next(replies)
    assert discovery["_prepare_backend_for_start"](cfg)
    assert cfg["backend_model"] == "new"
    assert cfg["backend_api_key"] == "old-secret"
    assert cfg["backend_context_length"] == 0


def test_reachable_lmstudio_without_loaded_model_offers_backup(discovery):
    cfg = config()
    cfg.update(backend_profile="lmstudio", backend_base_url="http://127.0.0.1:1234/v1",
               backend_model="")
    discovery["_probe_backend_models"] = lambda *a, **kw: ("available", ["advertised"])
    discovery["_query_lmstudio_loaded_models_cli"] = lambda _: []
    discovery["_discover_local_backends"] = lambda _: [("llamacpp", "http://127.0.0.1:18088/v1", ["advertised"])]
    replies = iter(["1", "yes"])
    discovery["_cli_input"] = lambda _: next(replies)
    assert discovery["_prepare_backend_for_start"](cfg)
    assert cfg["backend_profile"] == "llamacpp"
    assert cfg["backend_model"] == "advertised"


def test_detected_model_selection_choices_include_configured_endpoint(discovery):
    cfg = config()
    discovery["_probe_backend_models"] = lambda *a, **kw: ("available", ["old", "new"])
    discovery["_discover_local_backends"] = lambda _: [("llamacpp", "http://127.0.0.1:18088/v1", ["backup"])]
    assert discovery["_backend_selection_choices"](cfg) == [
        ("custom", cfg["backend_base_url"], ["old", "new"]),
        ("llamacpp", "http://127.0.0.1:18088/v1", ["backup"])]

def test_windows_listener_inventory_uses_only_loopback_inference_processes(discovery, monkeypatch):
    from types import SimpleNamespace
    discovery["sys"] = SimpleNamespace(platform="win32")
    def run(argv, **kw):
        assert argv[0] == "powershell.exe"
        assert kw["timeout"] == 5
        return SimpleNamespace(stdout=(
            "0.0.0.0|18088|llama-server\n"
            "127.0.0.1|19234|LM Studio\n"
            "::1|11435|ollama\n"
            "127.0.0.1|7777|python\n"
            "192.168.1.10|12345|llama-server\n"
            "127.0.0.1|99999|llama-server\n"))
    discovery["subprocess"] = SimpleNamespace(run=run, SubprocessError=subprocess.SubprocessError)
    assert discovery["_real_local_inference_listeners"]() == [
        ("llamacpp", "http://127.0.0.1:18088/v1"),
        ("lmstudio", "http://127.0.0.1:19234/v1"),
        ("ollama", "http://[::1]:11435/v1")]
