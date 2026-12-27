"""Local-only Security Center configuration; no model required."""
import copy
import json
import pytest
import jack_kernel as jk

@pytest.fixture
def cfg(monkeypatch, tmp_path):
    monkeypatch.delenv("JACK_PATH_POLICY_JSON", raising=False)
    monkeypatch.delenv("JACK_CANARY_POLICY_JSON", raising=False)
    monkeypatch.setattr(jk, "_config_paths", lambda: (tmp_path / "config.json", tmp_path / "old.txt"))
    monkeypatch.setattr(jk, "_legacy_config_dir", lambda: tmp_path / "legacy")
    return copy.deepcopy(jk.CLI_DEFAULTS)

def test_default_and_persisted_workspace(cfg, tmp_path):
    assert jk._security_center_policies(cfg)[0].workspace_root is None
    cfg["security_path_policy"] = {"version": 1, "workspace_root": str(tmp_path / "work"), "never_paths": [str(tmp_path / "private")]}
    jk._save_cli_config(cfg)
    loaded = jk._load_cli_config()
    assert json.loads(jk._config_to_env(loaded)["JACK_PATH_POLICY_JSON"]) == cfg["security_path_policy"]


@pytest.fixture
def factory_windows(cfg, monkeypatch):
    for name, value in {
        "SystemRoot": r"C:\Windows", "WINDIR": r"C:\Windows",
        "SystemDrive": "C:", "USERPROFILE": r"C:\Users\Operator",
        "TEMP": r"C:\Users\Operator\AppData\Local\Temp", "TMP": r"D:\Scratch",
    }.items():
        monkeypatch.setenv(name, value)
    return cfg


@pytest.mark.parametrize("target", [r"%TEMP%\jack-build\test.txt"])
def test_factory_policy_keeps_ordinary_work_and_temp_open(factory_windows, target):
    import jack_path_policy as paths
    policy = jk._security_center_policies(factory_windows)[0]
    assert policy.workspace_root is None
    assert policy.user_never_roots == ()
    call = {"type": "function", "function": {"name": "write",
            "arguments": json.dumps({"path": target, "content": "synthetic"})}}
    decision = paths.authorize_structured_tool_call(policy, call)
    assert decision.outcome is paths.PathAuthorizationOutcome.ALLOW
    facts = paths.inspect_represented_path(policy, target)
    assert facts.deterministic and facts.canonical_target is not None
    assert not facts.never_match and not facts.invalid


@pytest.mark.parametrize("target", [r"C:\Windows\SystemTemp\test.txt"])
def test_factory_os_protection_unchanged(factory_windows, target):
    import jack_path_policy as paths
    policy = jk._security_center_policies(factory_windows)[0]
    assert paths.authorize_represented_path(policy, target).outcome is paths.PathAuthorizationOutcome.HARD_INTERRUPT


@pytest.mark.parametrize("restriction", [r"%SystemRoot%"])
def test_explicit_never_overrides_factory_temp_exception(factory_windows, restriction):
    import jack_path_policy as paths
    factory_windows["security_path_policy"] = {
        "version": 1, "workspace_root": None, "never_paths": [restriction],
    }
    policy = jk._security_center_policies(factory_windows)[0]
    assert len(policy.user_never_roots) == 1
    target = r"C:\Windows\Temp\jack-build\test.txt"
    for read_only in (False, True):
        assert paths.authorize_represented_path(
            policy, target, verified_default_windows_read=read_only,
        ).outcome is paths.PathAuthorizationOutcome.HARD_INTERRUPT
    factory_windows["security_path_policy"]["never_paths"] = []
    restored = jk._security_center_policies(factory_windows)[0]
    assert paths.authorize_represented_path(restored, target).outcome is paths.PathAuthorizationOutcome.ALLOW


def test_temp_respects_explicit_workspace_lock(factory_windows):
    import jack_path_policy as paths
    factory_windows["security_path_policy"] = {
        "version": 1, "workspace_root": r"D:\Projects\Jack", "never_paths": [],
    }
    policy = jk._security_center_policies(factory_windows)[0]
    assert paths.authorize_represented_path(policy, r"C:\Windows\Temp\a.txt").outcome is paths.PathAuthorizationOutcome.DENY_AND_CONTINUE
    factory_windows["security_path_policy"]["workspace_root"] = r"C:\Windows\Temp\Jack"
    policy = jk._security_center_policies(factory_windows)[0]
    assert paths.authorize_represented_path(policy, r"C:\Windows\Temp\Jack\a.txt").outcome is paths.PathAuthorizationOutcome.ALLOW
    assert paths.authorize_represented_path(policy, r"C:\Windows\Temp\Other\a.txt").outcome is paths.PathAuthorizationOutcome.DENY_AND_CONTINUE



def test_admin_environment_precedence(cfg, monkeypatch, tmp_path):
    cfg["security_path_policy"] = {"version": 1, "workspace_root": str(tmp_path / "saved"), "never_paths": []}
    raw = json.dumps({"version": 1, "workspace_root": str(tmp_path / "admin"), "never_paths": []})
    monkeypatch.setenv("JACK_PATH_POLICY_JSON", raw)
    assert jk._config_to_env(cfg)["JACK_PATH_POLICY_JSON"] == raw

def test_invalid_policy_refuses_start(cfg, monkeypatch):
    cfg["security_path_policy"] = {"version": 1, "workspace_root": "relative", "never_paths": []}
    with pytest.raises(RuntimeError, match="Invalid security policy"):
        jk._config_to_env(cfg)
    calls = []
    monkeypatch.setattr(jk.subprocess, "run", lambda *a, **k: calls.append(1))
    jk._start_server_from_cli(cfg)
    assert calls == []

def test_session_canary_not_persisted_or_displayed(cfg, monkeypatch, capsys):
    token = "SESSION-CANARY-TEST-991"
    inputs = iter(["5", token, "7", "s"])
    flags = []
    def prompt(label, *, secret=False):
        flags.append(secret)
        return next(inputs)
    monkeypatch.setattr(jk, "_cli_input", prompt)
    jk._run_transactional_editor(jk._edit_security_center, cfg)
    assert True in flags
    assert token not in capsys.readouterr().out
    assert token not in jk._config_paths()[0].read_text(encoding="utf-8")
    assert json.loads(jk._config_to_env(cfg)["JACK_CANARY_POLICY_JSON"])["patterns"][0]["value"] == token

def test_cancelled_edits_leave_policy_unchanged(cfg, monkeypatch):
    before = copy.deepcopy(cfg)
    inputs = iter(["1", "D:/Jack/work", "m"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **k: next(inputs))
    with pytest.raises(jk._ReturnToMainMenu):
        jk._run_transactional_editor(jk._edit_security_center, cfg)
    assert cfg == before

def test_invalid_settings_file_is_not_reset(cfg):
    path, _ = jk._config_paths()
    path.write_text("{", encoding="utf-8")
    with pytest.raises(RuntimeError):
        jk._load_cli_config()
    assert path.read_text(encoding="utf-8") == "{"

def test_current_config_resource_is_distinct():
    from jack_credential_resource_guard import _resource_id_for_path
    assert _resource_id_for_path(r"c:\users\test\appdata\roaming\jackkernel\config.json") == "resource:jack-current-config"
    assert _resource_id_for_path(r"c:\users\test\appdata\roaming\jackkernellmstudio\config.json") == "resource:jack-config"

def test_splash_menu_names_feature_not_build_phase(capsys):
    jk._print_main_menu_options()
    canonical = capsys.readouterr().out
    jk._print_compact_main_commands()
    returned = capsys.readouterr().out
    assert returned.strip() == canonical.strip()
    assert "Security Center" in canonical
    assert "Harness Launcher" in canonical
    assert "Phase" not in canonical
    assert "Agent Connections" not in canonical

def test_irq_settings_persist_but_values_and_overrides_do_not(cfg, monkeypatch, capsys):
    long_value = "a" * 1024
    short_value = "b" * 128
    inputs = iter(["9", "custom", "9", "y",
                   "5", long_value, "5", short_value, "10", "1", "25",
                   "7", "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **k: next(inputs))
    jk._run_transactional_editor(jk._edit_security_center, cfg)
    policy = jk._security_center_policies(cfg)[1]
    assert policy.sensitivity_percent == 9
    assert policy.canaries.required_window == 255
    by_length = {len(item.value): item for item in policy.canaries._patterns}
    assert by_length[1024].sensitivity_percent == 25
    assert by_length[128].sensitivity_percent == 9
    out = capsys.readouterr().out
    assert "Canary 1: 1024 characters / 25% / 256 consecutive characters" in out
    assert "Canary 2: 128 characters / 9% / 12 consecutive characters" in out
    saved = jk._config_paths()[0].read_text(encoding="utf-8")
    assert long_value not in out and long_value not in saved
    assert short_value not in out and short_value not in saved
    restored = jk._load_cli_config()
    assert restored["security_irq_settings"] == {"sensitivity_percent": 9}
    assert jk._security_center_policies(restored)[1].canaries.count == 0


def test_irq_admin_override_keeps_resolved_settings_authoritative(cfg, monkeypatch):
    cfg["security_irq_settings"] = {"sensitivity_percent": 9, "max_window": 4096}
    admin = json.dumps({"version": 1, "patterns": [], "sensitivity_percent": 100, "max_window": 2048})
    monkeypatch.setenv("JACK_CANARY_POLICY_JSON", admin)
    policy = jk._security_center_policies(cfg)[1]
    assert policy.sensitivity_percent == 100
    assert jk._config_to_env(cfg)["JACK_CANARY_POLICY_JSON"] == admin


def test_adaptive_default_and_saved_exact_override(cfg, monkeypatch, capsys):
    policy = jk._security_center_policies(cfg)[1]
    assert policy.sensitivity_percent is None
    jk._security_center_summary(cfg)
    assert "Adaptive (25%, minimum 16; short values exact)" in capsys.readouterr().out
    cfg["security_irq_settings"] = {"sensitivity_percent": 100, "max_window": 4096}
    assert jk._security_center_policies(cfg)[1].sensitivity_percent == 100
    token = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz+-"
    inputs = iter(["9", "adaptive", "5", token, "7", "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **k: next(inputs))
    jk._run_transactional_editor(jk._edit_security_center, cfg)
    assert cfg["security_irq_settings"] == {}
    policy = jk._security_center_policies(cfg)[1]
    assert policy.sensitivity_percent is None
    assert policy.canaries._patterns[0].match_chars == 16
    raw = json.loads(jk._config_to_env(cfg)["JACK_CANARY_POLICY_JSON"])
    assert "sensitivity_percent" not in raw
    out = capsys.readouterr().out
    assert "Canary 1: 64 characters / Adaptive / 16 consecutive characters" in out
    assert token not in out
    restored = jk._load_cli_config()
    assert restored["security_irq_settings"] == {}
    assert jk._security_center_policies(restored)[1].sensitivity_percent is None


def test_adaptive_and_individual_override_round_trip(cfg, monkeypatch):
    token = "ABCDEFGHIJKLMNOP"
    inputs = iter(["5", token, "10", "1", "25", "y", "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **k: next(inputs))
    jk._run_transactional_editor(jk._edit_security_center, cfg)
    policy = jk._security_center_policies(cfg)[1]
    assert policy.sensitivity_percent is None
    assert policy.canaries._patterns[0].match_chars == 4
    inputs = iter(["10", "1", "inherit", "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **k: next(inputs))
    jk._run_transactional_editor(jk._edit_security_center, cfg)
    assert jk._security_center_policies(cfg)[1].canaries._patterns[0].match_chars == 16


@pytest.mark.parametrize("source", ["kernel"])
def test_v5_security_center_rejects_credential_collision_before_child(cfg, monkeypatch, capsys, source):
    import base64

    secret = "synthetic-collision-test-value"
    monkeypatch.setattr(jk, "_load_pi_control_bridge", lambda: {"token": ""})
    if source == "kernel":
        cfg["api_key"] = secret
    elif source == "backend":
        cfg["backend_api_key"] = secret
    elif source == "alias":
        cfg["backend_profile"] = "lmstudio"
        cfg["backend_api_key"] = ""
        monkeypatch.setenv("JACK_LMSTUDIO_API_KEY", secret)
    elif source == "extra":
        cfg["backend_extra_headers"] = {"X-Custom-Secret": secret}
        cfg["backend_secret_header_names"] = ["X-Custom-Secret"]
    elif source == "pi":
        monkeypatch.setattr(jk, "_load_pi_control_bridge", lambda: {"token": secret})
    else:
        cfg["backend_username"] = "user"
        cfg["backend_password"] = "synthetic-test-password"
        secret = "Basic " + base64.b64encode(
            b"user:synthetic-test-password").decode("ascii")
    # A conflicting custom value must be rejected even with a different
    # sensitivity. The existing credential authority is not reconfigured.
    inputs = iter(["5", secret, "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **k: next(inputs))
    jk._run_transactional_editor(jk._edit_security_center, cfg)
    assert jk._security_center_policies(cfg)[1].canaries.count == 0
    output = capsys.readouterr().out
    assert "Invalid or conflicting security setting" in output
    assert secret not in output
    # Environment override is checked too, without exposing the value.
    raw = json.dumps({"version": 1, "patterns": [
        {"id": "session:test", "tier": "B", "value": secret,
         "sensitivity_percent": 10}], "max_window": 4096})
    monkeypatch.setenv("JACK_CANARY_POLICY_JSON", raw)
    with pytest.raises(RuntimeError, match="Invalid security policy") as caught:
        jk._config_to_env(cfg)
    assert secret not in str(caught.value)

def test_restore_factory_path_defaults_preserves_other_settings(factory_windows, monkeypatch, capsys):
    factory_windows["security_path_policy"] = {
        "version": 1, "workspace_root": r"D:\Projects\Jack",
        "never_paths": [r"D:\Projects\Private"],
    }
    factory_windows["security_irq_settings"] = {"max_window": 4096, "sensitivity_percent": 25}
    jk._security_center_summary(factory_windows)
    assert "LOCAL SETTINGS" in capsys.readouterr().out
    inputs = iter(["11", "y", "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **kw: next(inputs))
    jk._edit_security_center(factory_windows)
    assert factory_windows["security_path_policy"] is None
    assert factory_windows["security_irq_settings"]["sensitivity_percent"] == 25
    loaded = jk._load_cli_config()
    active = jk._security_center_policies(loaded)[0]
    assert active.workspace_root is None and active.user_never_roots == ()
    jk._security_center_summary(loaded)
    assert "FACTORY DEFAULTS" in capsys.readouterr().out


def test_factory_path_reset_does_not_override_admin_policy(factory_windows, monkeypatch):
    raw = json.dumps({"version": 1, "workspace_root": "D:/Admin", "never_paths": []})
    monkeypatch.setenv("JACK_PATH_POLICY_JSON", raw)
    inputs = iter(["11", "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **kw: next(inputs))
    jk._edit_security_center(factory_windows)
    assert jk._security_center_policies(factory_windows)[0].workspace_root == r"d:\admin"


def test_short_effective_canary_warning_does_not_disclose_or_change_policy(cfg, capsys, monkeypatch):
    import jack_evidence_guard as evidence
    monkeypatch.setattr(jk, "_load_pi_control_bridge", lambda: {})
    secret = "zQ7m"
    cfg["api_key"] = secret
    _, custom, _, _ = jk._security_center_policies(cfg)
    effective = jk._security_center_effective_canaries(cfg, custom)
    assert effective.canaries.short_match_count() >= 1
    assert evidence._find_canary_in_evidence_value(effective.canaries, secret) is not None
    jk._security_center_summary(cfg)
    output = capsys.readouterr().out
    assert "threshold below 8 characters" in output
    assert secret not in output


def test_new_workspace_needs_no_parser_mode_selection(factory_windows, monkeypatch):
    inputs = iter(["1", r"D:\Projects\Jack", "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **kw: next(inputs))
    jk._edit_security_center(factory_windows)
    assert jk._security_center_policies(factory_windows)[0].filesystem_protection.value == "represented"


def test_existing_workspace_migrates_without_disabling_lock(factory_windows, monkeypatch):
    factory_windows["security_path_policy"] = {
        "version": 1, "workspace_root": r"D:\Old", "never_paths": [],
    }
    assert jk._security_center_policies(factory_windows)[0].filesystem_protection.value == "represented"
    inputs = iter(["1", r"D:\New", "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **kw: next(inputs))
    jk._edit_security_center(factory_windows)
    active = jk._security_center_policies(factory_windows)[0]
    assert active.filesystem_protection.value == "represented"
    assert active.workspace_enabled
    assert active.workspace_root == active.normalize(r"D:\New")


def test_discard_after_workspace_coverage_selection(factory_windows, monkeypatch):
    before = copy.deepcopy(factory_windows)
    inputs = iter(["1", r"D:\Projects\Jack", "m"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **kw: next(inputs))
    with pytest.raises(jk._ReturnToMainMenu):
        jk._run_transactional_editor(jk._edit_security_center, factory_windows)
    assert factory_windows == before


def test_global_irq_short_effective_match_requires_confirmation(cfg, monkeypatch, capsys):
    monkeypatch.setattr(jk, "_load_pi_control_bridge", lambda: {})
    cfg["api_key"] = "synthetic-credential"
    inputs = iter(["9", "maximum", "y", "n", "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **k: next(inputs))
    before = cfg.get("security_irq_settings")
    jk._run_transactional_editor(jk._edit_security_center, cfg)
    assert cfg.get("security_irq_settings") == before
    out = capsys.readouterr().out
    assert "Shortest effective Canary match:" in out
    assert "false positives likely" in out
    assert cfg["api_key"] not in out



def test_harness_launcher_configures_without_starting_server(monkeypatch, tmp_path, capsys):
    import jack_agent_connections as connections
    prompts = []
    answers = iter(["2", str(tmp_path)])

    def ask(prompt):
        prompts.append(prompt)
        return next(answers)

    monkeypatch.setattr(jk, "_cli_input", ask)
    monkeypatch.setattr(jk, "_list_runtime_manifests",
                        lambda: pytest.fail("must not discover runtimes"))
    monkeypatch.setattr(connections, "discover_agents", lambda: (
        connections.AgentInstallation("Codex CLI", "codex"),))
    monkeypatch.setattr(connections, "run_managed_harness",
                        lambda *args: pytest.fail("must not start server"))
    settings = {}
    jk._connect_agent_from_cli(settings)
    assert prompts == ["Harness: ", "Workspace directory (0 Back): "]
    assert "Normal Codex settings and history are preserved." in capsys.readouterr().out
    assert settings == {"harness_name": "Codex CLI",
                        "harness_workspace": str(tmp_path.resolve())}
    monkeypatch.setattr(jk, "_cli_input", lambda prompt: "n")
    jk._connect_agent_from_cli(settings)
    assert settings == {"harness_name": "", "harness_workspace": ""}


def test_harness_launcher_back_preserves_selection(monkeypatch):
    import jack_agent_connections as connections
    monkeypatch.setattr(connections, "discover_agents", lambda: (
        connections.AgentInstallation("Pi", "pi"),))
    answers = iter(["1", "0"])
    monkeypatch.setattr(jk, "_cli_input", lambda prompt: next(answers))
    settings = {"harness_name": "Codex CLI", "harness_workspace": "old"}
    jk._connect_agent_from_cli(settings)
    assert settings == {"harness_name": "Codex CLI", "harness_workspace": "old"}


@pytest.mark.parametrize("choice", ["1", "3", "4", "5", "6", "0"])
def test_harness_launcher_fixed_scope_and_unavailable_selection(monkeypatch, capsys, choice):
    import jack_agent_connections as connections
    monkeypatch.setattr(connections, "discover_agents", lambda: (
        connections.AgentInstallation("OpenClaw", "openclaw"),
        connections.AgentInstallation("OpenCode", "opencode"),
        connections.AgentInstallation("OpenHands", "openhands"),
        connections.AgentInstallation("Codex CLI", "codex"),
    ))
    prompts = iter([choice])
    monkeypatch.setattr(jk, "_cli_input", lambda prompt: next(prompts))
    settings = {"harness_name": "Codex CLI", "harness_workspace": "old"}
    jk._connect_agent_from_cli(settings)
    assert settings == {"harness_name": "Codex CLI", "harness_workspace": "old"}
    output = capsys.readouterr().out
    assert [line for line in output.splitlines() if line.startswith("  ")] == [
        "  1  Pi [not detected]",
        "  2  Codex CLI",
        "  3  OpenCode [coming soon]",
        "  4  Jan.ai [coming soon]",
        "  5  Odysseus [coming soon]",
        "  N  None (server only)",
        "  0  Back",
    ]


def test_legacy_local_quarantine_ceiling_is_retired_without_changing_sensitivity(cfg, monkeypatch, capsys):
    cfg["security_irq_settings"] = {"max_window": 1, "sensitivity_percent": 100}
    value = "z" * 5000
    inputs = iter(["5", value, "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **kw: next(inputs))
    jk._run_transactional_editor(jk._edit_security_center, cfg)
    policy = jk._security_center_policies(cfg)[1]
    assert policy.canaries.required_window == policy.canaries.max_window == 4999
    assert policy.sensitivity_percent == 100
    assert "max_window" not in json.loads(jk._config_to_env(cfg)["JACK_CANARY_POLICY_JSON"])
    assert jk._load_cli_config()["security_irq_settings"] == {"sensitivity_percent": 100}
    jk._security_center_summary(cfg)
    out = capsys.readouterr().out
    assert "4999 chars (automatic)" in out
    assert "ceiling" not in out
    assert value not in out


def test_atomic_launcher_save_failure_preserves_previous_configuration(cfg, monkeypatch):
    jk._save_cli_config(cfg)
    path, _ = jk._config_paths()
    before = path.read_bytes()
    cfg["security_irq_settings"] = {"sensitivity_percent": 100}
    def fail_replace(source, destination):
        assert path.read_bytes() == before
        assert json.loads(source.read_text(encoding="utf-8"))["security_irq_settings"] == {"sensitivity_percent": 100}
        raise OSError("synthetic replace failure")
    monkeypatch.setattr(jk.os, "replace", fail_replace)
    with pytest.raises(OSError):
        jk._save_cli_config(cfg)
    assert path.read_bytes() == before
    assert not list(path.parent.glob(".config.json.*.tmp"))


def test_omni_security_center_reports_collision_without_releasing_or_exposing_credentials(
        cfg, monkeypatch, capsys):
    monkeypatch.setattr(jk, "_load_pi_control_bridge", lambda: {})
    cfg["api_key"] = "admin"
    jk._security_center_summary(cfg)
    out = capsys.readouterr().out
    assert "STARTUP BLOCKED: configured credentials collide" in out
    assert "admin" not in out.lower()
    with pytest.raises(RuntimeError, match="Replace the affected configured credentials"):
        jk._config_to_env(cfg)
    assert cfg["api_key"] == "admin"
    # The configuration remains inspectable and repairable without reducing
    # the existing Canary sensitivity or disabling any security boundary.
    cfg["api_key"] = "q7K9v2P4x8R6n3T5"
    env = jk._config_to_env(cfg)
    assert env["JACK_API_KEY"] == cfg["api_key"]


def test_omni_security_center_can_inspect_and_repair_existing_enrollment_conflict(
        cfg, monkeypatch, capsys):
    monkeypatch.setattr(jk, "_load_pi_control_bridge", lambda: {})
    secret = "v7Q2k9R4z6X8n3T5"
    cfg["api_key"] = secret
    cfg["_security_session_canaries"] = {"version": 1, "patterns": [
        {"id": "session:conflict", "tier": "B", "value": secret}]}
    # The invalid effective policy cannot be published or launched.
    with pytest.raises(RuntimeError, match="Invalid security policy"):
        jk._config_to_env(cfg)
    with pytest.raises(RuntimeError, match="Invalid security policy"):
        jk._save_cli_config(cfg)
    jk._security_center_summary(cfg)
    out = capsys.readouterr().out
    assert "STARTUP BLOCKED: effective credential/Canary configuration" in out
    assert secret not in out

    # Explicit removal of the redundant custom session pattern is repair,
    # not a bypass: the automatic credential remains fully enrolled.
    inputs = iter(["7", "6", "1", "y", "s"])
    monkeypatch.setattr(jk, "_cli_input", lambda *a, **kw: next(inputs))
    jk._run_transactional_editor(jk._edit_security_center, cfg)
    assert cfg["api_key"] == secret
    assert jk._security_center_policies(cfg)[1].canaries.count == 0
    effective = jk._security_center_effective_canaries(
        cfg, jk._security_center_policies(cfg)[1])
    assert effective.canaries.find(secret) is not None
    assert jk._config_to_env(cfg)["JACK_API_KEY"] == secret
    assert secret not in capsys.readouterr().out


def test_omni_admin_enrollment_conflict_keeps_launcher_inspectable_but_blocks_start(
        cfg, monkeypatch, capsys):
    monkeypatch.setattr(jk, "_load_pi_control_bridge", lambda: {})
    secret = "v7Q2k9R4z6X8n3T5"
    cfg["api_key"] = secret
    jk._save_cli_config(cfg)
    monkeypatch.setenv("JACK_CANARY_POLICY_JSON", json.dumps({
        "version": 1, "patterns": [
            {"id": "admin:conflict", "tier": "B", "value": secret}]}))
    loaded = jk._load_cli_config()
    assert loaded["api_key"] == secret
    jk._security_center_summary(loaded)
    output = capsys.readouterr().out
    assert "STARTUP BLOCKED" in output
    assert secret not in output
    with pytest.raises(RuntimeError, match="Invalid security policy"):
        jk._config_to_env(loaded)
