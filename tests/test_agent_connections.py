"""Portable connection contract; no real agent or external inference required."""

from pathlib import Path
from types import SimpleNamespace

import pytest
import tomllib

import jack_agent_connections as connections


@pytest.fixture
def manifest():
    return {
        "runtime_id": "jack-test",
        "lane_id": "lane-test",
        "endpoint": {"actual_host": "127.0.0.1", "actual_port": 8123},
    }


def identity(**overrides):
    return {
        "name": "Jack Kernel",
        "runtime_id": "jack-test",
        "lane_id": "lane-test",
        "virtual_model": "jack-test-model",
        **overrides,
    }


@pytest.mark.parametrize("host,expected", [("127.0.0.1", "127.0.0.1")])
def test_local_endpoint_normalization(manifest, host, expected):
    manifest["endpoint"]["actual_host"] = host
    assert connections._local_endpoint(manifest) == (expected, 8123)


@pytest.mark.parametrize("port", [0])
def test_invalid_ports_rejected(manifest, port):
    manifest["endpoint"]["actual_port"] = port
    with pytest.raises(ValueError):
        connections._local_endpoint(manifest)


@pytest.mark.parametrize("host", ["example.org"])
def test_remote_endpoint_never_probed(monkeypatch, manifest, host):
    manifest["endpoint"]["actual_host"] = host
    monkeypatch.setattr(connections, "_identity_request",
                        lambda *args: pytest.fail("Unexpected network request"))
    with pytest.raises(ValueError):
        connections.verify_runtime(manifest, "test-token")


@pytest.mark.parametrize("bad_identity", [{"name": "Other service"}])
def test_public_identity_mismatch_never_receives_credential(
        monkeypatch, manifest, bad_identity):
    calls = []

    def request(host, port, path, token=""):
        calls.append((host, port, path, token))
        return identity(**bad_identity)

    monkeypatch.setattr(connections, "_identity_request", request)
    with pytest.raises(ValueError):
        connections.verify_runtime(manifest, "test-token")
    assert calls == [("127.0.0.1", 8123, "/", "")]


@pytest.mark.parametrize("bad_identity", [{"runtime_id": "different"}])
def test_authenticated_identity_mismatch_rejected(monkeypatch, manifest, bad_identity):
    def request(host, port, path, token=""):
        if path == "/":
            assert token == ""
            return identity()
        assert path == "/jack/runtime-identity"
        assert token == "test-token"
        return identity(**bad_identity)

    monkeypatch.setattr(connections, "_identity_request", request)
    with pytest.raises(ValueError):
        connections.verify_runtime(manifest, "test-token")


def test_verified_runtime_uses_actual_listener(monkeypatch, manifest):
    monkeypatch.setattr(connections, "_identity_request", lambda *args: identity())
    assert connections.verify_runtime(manifest, "") == connections.LocalRuntime(
        "jack-test", "lane-test", "127.0.0.1", 8123, "jack-test-model")


def test_agent_environment_does_not_inherit_jack_backend_secrets(monkeypatch):
    monkeypatch.setenv("JACK_BACKEND_API_KEY", "backend-private")
    monkeypatch.setenv("JACK_API_KEY", "ambient-key")
    monkeypatch.setenv("JACK_PI_CONTROL_TOKEN", "worker-private")
    monkeypatch.setenv("jack_security_policy", "private-policy")
    monkeypatch.setenv("PATH", "agent-path")
    env = connections._pi_environment("selected-token")
    assert env["PATH"] == "agent-path"
    assert env["JACK_PI_JACK_TOKEN"] == "selected-token"
    assert {k for k in env if k.upper().startswith("JACK_")} == {"JACK_PI_JACK_TOKEN"}
    assert "JACK_PI_JACK_TOKEN" not in connections._pi_environment("")


def test_discovery_reports_only_installed_commands(monkeypatch, tmp_path):
    monkeypatch.setattr(connections, "_registered_codex_executable", lambda: None)
    executable = str(tmp_path / "pi")
    monkeypatch.setattr(connections.shutil, "which",
                        lambda name: executable if name == "pi" else None)
    assert connections.discover_agents() == (
        connections.AgentInstallation("Pi", executable),)


def test_interactive_launch_preserves_user_configuration(monkeypatch, tmp_path):
    package = tmp_path / "Jack package"
    pi_dir = package / "Pi"
    pi_dir.mkdir(parents=True)
    bundled = pi_dir / "jack-kernel.ts"
    bundled.write_text("// provider\n", encoding="utf-8")
    launcher = pi_dir / "start-pi-interactive.ps1"
    launcher.write_text("# launcher", encoding="utf-8")
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    registry = tmp_path / "runtimes"
    registry.mkdir()
    existing = tmp_path / "existing-pi"
    existing.mkdir()
    extensions = existing / "extensions"
    extensions.mkdir()
    installed = extensions / "jack-kernel.ts"
    settings = existing / "settings.json"
    settings.write_bytes(b'{"preserve":true}')
    sessions = existing / "sessions"
    sessions.mkdir()
    monkeypatch.setenv("PI_CODING_AGENT_DIR", str(existing))
    monkeypatch.setenv("PI_CODING_AGENT_SESSION_DIR", str(sessions))
    monkeypatch.setenv("JACK_BACKEND_API_KEY", "backend-secret")
    monkeypatch.setenv("JACK_PI_CONTROL_TOKEN", "worker-secret")
    executable = str(tmp_path / "stock-pi")
    runtime = connections.LocalRuntime(
        "jack-test", "lane-test", "127.0.0.1", 8123, "jack-test-model")
    seen = []

    def run(args, *, cwd, env, check, **kwargs):
        assert kwargs == ({"creationflags": connections.subprocess.CREATE_NEW_CONSOLE}
                          if connections.os.name == "nt" else {})
        assert cwd == workspace
        assert not check
        assert env["JACK_PI_JACK_TOKEN"] == "selected-token"
        assert env["JACK_PI_EXPECTED_LANE_ID"] == "lane-test"
        assert env["JACK_PI_MANAGED_LOCAL"] == "1"
        assert env["JACK_PI_JACK_RUNTIME_ID"] == runtime.runtime_id
        assert env["JACK_PI_JACK_RUNTIME_REGISTRY_DIR"] == str(registry.resolve())
        assert "JACK_BACKEND_API_KEY" not in env
        assert "JACK_PI_CONTROL_TOKEN" not in env
        assert "selected-token" not in args
        assert env["PI_CODING_AGENT_DIR"] == str(existing)
        assert env["PI_CODING_AGENT_SESSION_DIR"] == str(sessions)
        config = Path(env["JACK_PI_CONTROL_CONFIG"])
        assert config.parent.is_dir() and config.parent != existing
        assert not config.exists()
        provider = str(installed.resolve() if installed.is_file() else bundled)
        assert not {"--no-session", "--no-mcp", "--no-extensions", "--models"} & set(args)
        if connections.os.name == "nt":
            assert args[args.index("-File") + 1] == str(launcher)
            assert args[args.index("-PiExecutable") + 1] == executable
            assert args[args.index("-Provider") + 1] == provider
            assert args[args.index("-Model") + 1] == runtime.model
        else:
            assert args[0] == executable
            assert args[args.index("-e") + 1] == provider
            assert args[args.index("--provider") + 1] == "jack-kernel"
            assert args[args.index("--model") + 1] == runtime.model
        seen.append(config.parent)
        return SimpleNamespace(returncode=17)

    monkeypatch.setattr(connections.shutil, "which", lambda name: str(tmp_path / name))
    monkeypatch.setattr(connections.subprocess, "run", run)

    def launch():
        return connections.launch_pi(
            connections.AgentInstallation("Pi", executable), runtime, registry,
            workspace, "selected-token", package)

    assert launch() == 17
    installed.write_bytes(b"// provider\r\n")
    assert launch() == 17
    assert installed.read_bytes() == b"// provider\r\n"
    installed.write_text("// old provider", encoding="utf-8")
    with pytest.raises(ValueError, match="installed Pi Jack provider differs"):
        launch()
    assert installed.read_text(encoding="utf-8") == "// old provider"
    assert settings.read_bytes() == b'{"preserve":true}'
    assert sessions.is_dir()
    assert len(seen) == 2 and all(not root.exists() for root in seen)


def test_verified_context_window(monkeypatch, manifest):
    monkeypatch.setattr(connections, "_identity_request", lambda *args: identity(
        runtime_identity={"context_policy": {"context_length": 131072}}))
    assert connections.verify_runtime(manifest, "").context_window == 131072


@pytest.mark.parametrize("bad", [True])
def test_invalid_context_is_not_invented(monkeypatch, manifest, bad):
    monkeypatch.setattr(connections, "_identity_request", lambda *args: identity(
        runtime_identity={"context_policy": {"context_length": bad}}))
    assert connections.verify_runtime(manifest, "").context_window is None


@pytest.mark.parametrize("token", ["selected-token"])
@pytest.mark.parametrize("host,authority", [("127.0.0.1", "127.0.0.1")])
def test_codex_launch_preserves_user_configuration_and_pins_provider(monkeypatch, tmp_path, token, host, authority):
    workspace = tmp_path / "work space"
    workspace.mkdir()
    existing = tmp_path / "personal codex"
    existing.mkdir()
    personal = existing / "config.toml"
    personal.write_bytes(b'model = "personal"\n[features]\nplugins = true\n')
    auth = existing / "auth.json"
    auth.write_bytes(b'{"fixture":true}')
    sessions = existing / "sessions"
    sessions.mkdir()
    executable = tmp_path / "codex.exe"
    executable.touch()
    monkeypatch.setenv("CODEX_HOME", str(existing))
    monkeypatch.setenv("CODEX_API_KEY", "ambient")
    monkeypatch.setenv("OPENAI_API_KEY", "cloud-secret")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://example.invalid")
    monkeypatch.setenv("JACK_BACKEND_API_KEY", "backend-secret")
    monkeypatch.setenv("JACK_PI_CONTROL_TOKEN", "worker-secret")
    monkeypatch.setenv("JACK_CODEX_API_TOKEN", "ambient-jack-secret")
    monkeypatch.setenv("HTTPS_PROXY", "https://example.invalid")
    runtime = connections.LocalRuntime(
        "jack-test", "lane-test", host, 8123, 'model "quoted" \\ unicode Ω', 131072)
    homes = []

    def run(args, *, cwd, env, check, **kwargs):
        if "debug" in args:
            assert "JACK_CODEX_API_TOKEN" not in env
            temporary = Path(env["CODEX_HOME"])
            assert temporary != existing and temporary.is_dir()
            homes.append(temporary)
            return SimpleNamespace(returncode=0, stdout='{"models":[]}')
        if connections.os.name == "nt":
            import ctypes
            from ctypes import wintypes
            assert kwargs == {"creationflags": connections.subprocess.CREATE_NEW_CONSOLE}
            assert args[1:] == ["-NoProfile", "-Command", connections._CODEX_CONSOLE_SCRIPT]
            assert env["JACK_HARNESS_EXECUTABLE"] == str(executable.resolve())
            # Parse Windows argv using the OS parser, not a POSIX shell.
            parse = ctypes.windll.shell32.CommandLineToArgvW
            parse.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_int)]
            parse.restype = ctypes.POINTER(wintypes.LPWSTR)
            count = ctypes.c_int()
            argv = parse("codex " + env["JACK_HARNESS_ARGUMENTS"], ctypes.byref(count))
            assert argv
            try:
                args = [str(executable.resolve()), *[argv[i] for i in range(1, count.value)]]
            finally:
                free = ctypes.windll.kernel32.LocalFree
                free.argtypes = [ctypes.c_void_p]
                free.restype = ctypes.c_void_p
                free(argv)
        else:
            assert not kwargs
        assert args[0] == str(executable.resolve())
        assert cwd == workspace and not check
        assert all(a == "-c" for a in args[1::2])
        # Parse CLI overrides as actual TOML, including model escaping.
        config = tomllib.loads("\n".join(args[2::2]))
        provider = config["model_providers"][config["model_provider"]]
        assert provider["base_url"] == f"http://{authority}:8123/v1"
        assert provider["wire_api"] == "responses"
        assert not provider["supports_websockets"]
        assert not provider["requires_openai_auth"]
        assert config["model"] == runtime.model
        assert config["model_context_window"] == 131072
        assert config["hide_agent_reasoning"] is False
        assert config["show_raw_agent_reasoning"] is True
        assert "model_reasoning_effort" not in config
        assert "web_search" not in config
        assert config["features"] == {"tui_multi_backend": False}
        assert "windows" not in config
        assert config["shell_environment_policy"]["set"]["JACK_CODEX_API_TOKEN"] == ""
        assert "approval_policy" not in config
        assert "sandbox_mode" not in config
        assert not {"OPENAI_API_KEY", "OPENAI_BASE_URL", "CODEX_API_KEY",
                    "JACK_BACKEND_API_KEY", "JACK_PI_CONTROL_TOKEN"} & env.keys()
        assert env["HTTPS_PROXY"] == "https://example.invalid"
        assert "127.0.0.1" in env["NO_PROXY"]
        if token:
            assert env["JACK_CODEX_API_TOKEN"] == token
            assert provider["env_key"] == "JACK_CODEX_API_TOKEN"
            assert token not in " ".join(args)
        else:
            assert "JACK_CODEX_API_TOKEN" not in env and "env_key" not in provider
        assert Path(env["CODEX_HOME"]) == existing
        assert auth.read_bytes() == b'{"fixture":true}'
        return SimpleNamespace(returncode=17)

    monkeypatch.setattr(connections.subprocess, "run", run)
    assert connections.launch_codex(connections.AgentInstallation(
        "Codex CLI", str(executable)), runtime, workspace, token) == 17
    assert personal.read_bytes() == b'model = "personal"\n[features]\nplugins = true\n'
    assert auth.read_bytes() == b'{"fixture":true}'
    assert sessions.is_dir()
    assert homes and all(not home.exists() for home in homes)


def test_codex_unknown_context_and_remote_endpoint():
    runtime = connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")
    args = connections._codex_overrides(runtime, "jack_test", "")
    assert not any("model_context_window" in arg for arg in args)
    remote = connections.LocalRuntime("r", "l", "example.org", 8001, "jack")
    with pytest.raises(ValueError):
        connections._codex_overrides(remote, "jack_test", "token")


def test_codex_npm_shim_uses_node_without_shell(monkeypatch, tmp_path):
    shim = tmp_path / "codex.cmd"
    shim.touch()
    entry = tmp_path / "node_modules" / "@openai" / "codex" / "bin" / "codex.js"
    entry.parent.mkdir(parents=True)
    entry.touch()
    node = tmp_path / "node.exe"
    node.touch()
    monkeypatch.setattr(connections.shutil, "which",
                        lambda name: str(node) if name == "node.exe" else None)
    assert connections._codex_command(connections.AgentInstallation(
        "Codex CLI", str(shim))) == [str(node.resolve()), str(entry.resolve())]
    entry.unlink()
    with pytest.raises(ValueError):
        connections._codex_command(connections.AgentInstallation("Codex CLI", str(shim)))


def test_codex_cleanup_after_failed_launch(monkeypatch, tmp_path):
    executable = tmp_path / "codex.exe"
    executable.touch()
    runtime = connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")
    personal = tmp_path / "personal-codex"
    personal.mkdir()
    marker = personal / "config.toml"
    marker.write_text("model = 'personal'", encoding="utf-8")
    monkeypatch.setenv("CODEX_HOME", str(personal))
    homes = []
    original = connections._codex_session_home
    @connections.contextmanager
    def tracked(*args, **kwargs):
        with original(*args, **kwargs) as home:
            homes.append(home)
            yield home
    def fail(args, *, cwd, env, check, **kwargs):
        assert Path(env["CODEX_HOME"]) == personal
        raise OSError("test launch failure")
    monkeypatch.setattr(connections, "_codex_session_home", tracked)
    monkeypatch.setattr(connections.subprocess, "run", fail)
    with pytest.raises(OSError):
        connections.launch_codex(connections.AgentInstallation(
            "Codex CLI", str(executable)), runtime, tmp_path, "")
    assert homes and not homes[0].exists()
    assert marker.read_text(encoding="utf-8") == "model = 'personal'"



def test_codex_registered_package_discovery(monkeypatch, tmp_path):
    root = tmp_path / "Windows"
    shell = root / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    shell.parent.mkdir(parents=True)
    shell.touch()
    installed = tmp_path / "registered package"
    binary = installed / "app" / "resources" / "codex.exe"
    binary.parent.mkdir(parents=True)
    binary.touch()
    monkeypatch.setenv("SystemRoot", str(root))
    monkeypatch.setenv("JACK_CODEX_QUAL_TOKEN", "secret")
    def run(args, **kwargs):
        assert args[0] == str(shell)
        assert "Get-AppxPackage" in args[-1]
        assert "JACK_CODEX_QUAL_TOKEN" not in kwargs["env"]
        return SimpleNamespace(returncode=0, stdout=str(installed) + "\n")
    monkeypatch.setattr(connections.subprocess, "run", run)
    assert connections._registered_codex_executable() == str(binary)


def test_codex_cleanup_retry_and_residue(monkeypatch, tmp_path, capsys):
    home = tmp_path / "locked-home"
    home.mkdir()
    calls = []
    class Locked:
        name = str(home)
        def cleanup(self):
            calls.append(1)
            raise PermissionError("fixture lock")
    monkeypatch.setattr(connections.tempfile, "TemporaryDirectory",
                        lambda **kwargs: Locked())
    monkeypatch.setattr(connections.time, "sleep", lambda delay: None)
    with connections._codex_session_home() as actual:
        assert actual == home
    assert len(calls) == 5
    assert home.exists()
    assert str(home) in capsys.readouterr().err



def test_discovery_probes_shared_endpoint_once_and_hides_stale(monkeypatch, manifest):
    ready = dict(manifest, status="ready", process_alive=True)
    stale = dict(ready, runtime_id="old", lane_id="old")
    dead = dict(ready, process_alive=False)
    remote = dict(ready, endpoint={"actual_host": "example.org", "actual_port": 8123})
    calls = []

    def request(host, port, path, token=""):
        calls.append((host, port, path, token))
        return identity()

    monkeypatch.setattr(connections, "_identity_request", request)
    assert connections.discover_live_runtimes(
        [stale, ready, dead, remote, ready]) == [ready]
    assert calls == [("127.0.0.1", 8123, "/", "")]


def test_managed_runtime_requires_owned_child(monkeypatch, tmp_path, manifest):
    import json
    process = SimpleNamespace(pid=1234, poll=lambda: None)
    path = tmp_path / "jack-test.json"
    payload = dict(manifest, lane_id="jack-test", pid=9999, status="ready")
    path.write_text(json.dumps(payload), encoding="utf-8")
    runtime = connections.LocalRuntime("jack-test", "jack-test",
                                       "127.0.0.1", 8123, "jack")
    calls = []

    def advance(delay):
        payload["pid"] = process.pid
        path.write_text(json.dumps(payload), encoding="utf-8")

    def verify(item, token):
        calls.append((item["pid"], token))
        return runtime

    monkeypatch.setattr(connections.time, "sleep", advance)
    monkeypatch.setattr(connections, "verify_runtime", verify)
    assert connections.wait_for_managed_runtime(
        process, tmp_path, "jack-test", "selected") == runtime
    assert calls == [(1234, "selected")]


def test_managed_runtime_refuses_exited_child(monkeypatch, tmp_path):
    process = SimpleNamespace(pid=1234, poll=lambda: 1)
    monkeypatch.setattr(connections, "verify_runtime",
                        lambda *a: pytest.fail("must not connect"))
    with pytest.raises(RuntimeError, match="exited"):
        connections.wait_for_managed_runtime(process, tmp_path, "r", "")


@pytest.mark.parametrize("harness", ["Pi", "Codex CLI"])
@pytest.mark.parametrize("reasoning_level", ["inspector", "x-high", "Local Agentic (Preserve Thinking)"])
@pytest.mark.parametrize("launch_fails", [False])
def test_managed_harness_uses_owned_runtime_and_stops_it(
        monkeypatch, tmp_path, harness, launch_fails, reasoning_level):
    process = SimpleNamespace(pid=1234, poll=lambda: None)
    runtime = connections.LocalRuntime("r", "r", "127.0.0.1", 8124, "jack")
    events = []
    installation = connections.AgentInstallation(harness, "stock-agent")

    def popen(command, **kwargs):
        assert command == ["secured", "--serve"]
        env = kwargs["env"]
        assert env["JACK_RUNTIME_ID"] == env["JACK_LANE_ID"]
        assert env["JACK_RUNTIME_ID"] != "stale"
        assert env["JACK_RUNTIME_REGISTRY_DIR"] == str(tmp_path)
        assert env.get("JACK_INSPECTOR_LOCAL_WORKSPACE") == (str(tmp_path.resolve()) if reasoning_level != "x-high" else None)
        events.append("start")
        return process

    def ready(child, registry, runtime_id, token):
        assert child is process
        assert registry == tmp_path
        assert token == "selected"
        events.append("ready")
        return runtime

    def launch(*args):
        assert args[0] == installation and args[1] == runtime
        events.append("harness")
        if launch_fails:
            raise OSError("fixture launch failure")
        return 7

    monkeypatch.setattr(connections.subprocess, "Popen", popen)
    monkeypatch.setattr(connections, "wait_for_managed_runtime", ready)
    monkeypatch.setattr(connections, "launch_pi", launch)
    monkeypatch.setattr(connections, "launch_codex", launch)
    monkeypatch.setattr(connections, "stop_managed_server",
                        lambda child: events.append("stop") if child is process
                        else pytest.fail("unowned child"))
    def run():
        return connections.run_managed_harness(
            ["secured", "--serve"], {"JACK_RUNTIME_ID": "stale", "JACK_REASONING_LEVEL": reasoning_level,
                                      "JACK_AGENTIC_PROFILE": "coder"},
            installation, tmp_path, tmp_path, "selected", tmp_path)
    if launch_fails:
        with pytest.raises(OSError):
            run()
    else:
        assert run() == 7
    assert events == ["start", "ready", "harness", "stop"]



def test_managed_runtime_accepts_verified_windows_redirector_child(
        monkeypatch, tmp_path, manifest):
    import json
    process = SimpleNamespace(pid=1234, poll=lambda: None)
    payload = dict(manifest, lane_id="jack-test", pid=4321, status="ready")
    (tmp_path / "jack-test.json").write_text(json.dumps(payload), encoding="utf-8")
    runtime = connections.LocalRuntime("jack-test", "jack-test",
                                       "127.0.0.1", 8123, "jack")
    ancestry = []

    def direct_child(parent, child):
        ancestry.append((parent, child))
        return (parent, child) == (1234, 4321)

    monkeypatch.setattr(connections, "_windows_direct_child", direct_child)
    monkeypatch.setattr(connections, "verify_runtime",
                        lambda item, token: runtime)
    assert connections.wait_for_managed_runtime(
        process, tmp_path, "jack-test", "selected") == runtime
    assert ancestry == [(1234, 4321), (1234, 4321)]


def test_managed_ownership_rejects_unrelated_and_exited_process(monkeypatch):
    monkeypatch.setattr(connections, "_windows_direct_child",
                        lambda parent, child: False)
    process = SimpleNamespace(pid=1234, poll=lambda: None)
    assert connections._managed_process_matches(process, 1234)
    assert not connections._managed_process_matches(process, 4321)
    assert not connections._managed_process_matches(process, True)
    assert not connections._managed_process_matches(process, "1234")
    process.poll = lambda: 0
    assert not connections._managed_process_matches(process, 1234)



def test_codex_cleanup_readonly_owned_file(tmp_path):
    import stat
    with connections._codex_session_home() as home:
        pack = home / "pack.idx"
        pack.write_bytes(b"fixture")
        pack.chmod(stat.S_IREAD)
    assert not home.exists()



def test_codex_catalog_derives_local_identity_and_direct_tools():
    runtime = connections.LocalRuntime("r", "l", "127.0.0.1", 8001,
                                       "local-virtual-model", 65536)
    template = {
        "slug": "cloud-model", "display_name": "Cloud",
        "context_window": 400000, "shell_type": "unified_exec",
        "apply_patch_tool_type": "freeform", "tool_mode": None,
        "truncation_policy": {"mode": "tokens", "limit": 10000},
        "base_instructions": "Installed harness instructions",
        "upgrade": {"model": "cloud-upgrade"},
        "supports_search_tool": True, "experimental_supported_tools": ["cloud"],
    }
    catalog = connections._codex_local_catalog(
        {"models": [dict(template, tool_mode="code_mode_only"), template]}, runtime)
    entry = catalog["models"][0]
    assert entry["slug"] == entry["display_name"] == runtime.model
    assert entry["context_window"] == entry["max_context_window"] == 65536
    assert entry["shell_type"] == "unified_exec"
    assert entry["apply_patch_tool_type"] == "freeform"
    assert entry["default_reasoning_level"] is None
    assert entry["supported_reasoning_levels"] == []
    assert entry["supports_reasoning_summary_parameter"] is True
    assert entry["experimental_supported_tools"] == []
    assert not entry["supports_search_tool"]
    from dataclasses import replace
    capable = replace(runtime, responses_client_tool_search=True)
    deferred = connections._codex_local_catalog({"models": [template]}, capable)
    assert deferred["models"][0]["supports_search_tool"] is True
    explicit = connections._codex_local_catalog(
        {"models": [dict(template, tool_mode="direct")]}, capable)
    assert explicit["models"][0]["tool_mode"] == "direct"
    assert explicit["models"][0]["supports_search_tool"] is True
    assert connections._codex_local_catalog(
        {"models": [dict(template, tool_mode="code_mode")]}, capable) is None
    direct_only = connections._codex_local_catalog(
        {"models": [dict(template, supports_search_tool=False)]}, capable)
    assert direct_only["models"][0]["supports_search_tool"] is False
    assert "upgrade" not in entry
    assert template["slug"] == "cloud-model"
    assert connections._codex_local_catalog(
        {"models": [dict(template, tool_mode="code_mode_only")]}, runtime) is None


def test_codex_catalog_probe_isolated_and_falls_back(monkeypatch, tmp_path):
    import json
    runtime = connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack", 8192)
    template = {"shell_type": "unified_exec", "apply_patch_tool_type": "freeform",
                "truncation_policy": {"mode": "tokens", "limit": 1000}}
    calls = []

    def run(args, **kwargs):
        assert kwargs["cwd"] == tmp_path
        assert "JACK_CODEX_API_TOKEN" not in kwargs["env"]
        assert "secret-token" not in args
        calls.append(args)
        return SimpleNamespace(returncode=0 if len(calls) == 1 else 1,
                               stdout=json.dumps({"models": [template]}))
    monkeypatch.setattr(connections.subprocess, "run", run)
    args = connections._codex_session_overrides(
        ["codex"], runtime, "jack_test", "secret-token", tmp_path)
    assert len(calls) == 2
    assert not any(arg.startswith("model_catalog_json=") for arg in args)
    assert (tmp_path / "jack-model-catalog.json").is_file()


@pytest.mark.parametrize("effective_catalog", [True, False])
def test_cold_codex_runtime_discovers_context_before_catalog(monkeypatch, tmp_path, effective_catalog):
    import json
    runtime = connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack",
                                       responses_client_tool_search=True)
    marker = {"name": "Jack Kernel", "runtime_id": "r", "lane_id": "l", "virtual_model": "jack"}
    requests = []

    def request(host, port, path, token=""):
        requests.append((path, token))
        assert (host, port) == (runtime.host, runtime.port)
        return marker if path == "/" else {**marker, "context_length": 131072}

    template = {"slug": "bundled-legacy", "shell_type": "unified_exec",
                "apply_patch_tool_type": "freeform", "tool_mode": "direct",
                "supports_search_tool": True,
                "truncation_policy": {"mode": "tokens", "limit": 1000}}
    calls = []

    def run(args, **kwargs):
        calls.append(args)
        assert "JACK_CODEX_API_TOKEN" not in kwargs["env"]
        if args[-1] == "--bundled" or not effective_catalog:
            return SimpleNamespace(returncode=0, stdout=json.dumps({"models": [template]}))
        assert args[-2:] == ["debug", "models"]
        return SimpleNamespace(returncode=0, stdout=(tmp_path / "jack-model-catalog.json").read_text())

    monkeypatch.setattr(connections, "_identity_request", request)
    monkeypatch.setattr(connections.subprocess, "run", run)
    args = connections._codex_session_overrides(["codex"], runtime, "jack_test", "token", tmp_path)
    assert requests == [("/", ""), ("/health", "token")]
    assert len(calls) == 2
    assert "model_context_window=131072" in args
    assert any(arg.startswith("model_catalog_json=") for arg in args) is effective_catalog
    entry = json.loads((tmp_path / "jack-model-catalog.json").read_text())["models"][0]
    assert entry["slug"] == "jack" and entry["supports_search_tool"] is True


def test_cold_codex_discovery_never_uses_another_runtime(monkeypatch):
    runtime = connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")
    marker = {"name": "Jack Kernel", "runtime_id": "r", "lane_id": "l", "virtual_model": "jack"}
    monkeypatch.setattr(connections, "_identity_request", lambda h, p, path, token="":
                        marker if path == "/" else {**marker, "lane_id": "other", "context_length": 65536})
    with pytest.raises(ValueError, match="Authenticated Jack runtime changed"):
        connections._codex_discover_runtime_context(runtime, "token")



def _codex_shell_hook(**overrides):
    event = {"hook_event_name": "PreToolUse", "tool_name": "Bash",
             "tool_input": {"command": "echo marker"}, "tool_use_id": "call-1",
             "session_id": "session-1", "turn_id": "turn-1", "cwd": "/workspace"}
    event.update(overrides)
    return event


def test_codex_hook_preserves_full_released_arguments():
    import json
    from Codex.hook_contract import parse_shell_hook, reconcile_released_shell_call
    event = parse_shell_hook(_codex_shell_hook())
    arguments = {"cmd": "echo marker", "workdir": "/different",
                 "shell": "pwsh", "sandbox_permissions": "use_default",
                 "yield_time_ms": 1000}
    call = {"id": "call-1", "function": {"name": "exec_command",
                                       "arguments": json.dumps(arguments)}}
    actual = reconcile_released_shell_call(event, call)
    assert actual == arguments
    assert event.reported_cwd == "/workspace"
    actual["workdir"] = "/mutated"
    assert json.loads(call["function"]["arguments"]) == arguments


@pytest.mark.parametrize("override", [{"hook_event_name": "PostToolUse"}])
def test_codex_hook_rejects_unestablished_projection(override):
    from Codex.hook_contract import parse_shell_hook, HookContractError
    with pytest.raises(HookContractError):
        parse_shell_hook(_codex_shell_hook(**override))


@pytest.mark.parametrize("call", [{"id": "call-2", "function": {"name": "exec_command", "arguments": {"cmd": "echo marker"}}}])
def test_codex_hook_rejects_mismatched_released_call(call):
    from Codex.hook_contract import parse_shell_hook, reconcile_released_shell_call, HookContractError
    with pytest.raises(HookContractError):
        reconcile_released_shell_call(parse_shell_hook(_codex_shell_hook()), call)


def test_codex_hook_denial_envelope():
    from Codex.hook_contract import deny_pre_tool_use
    assert deny_pre_tool_use("Jack policy denied operation") == {
        "hookSpecificOutput": {"hookEventName": "PreToolUse",
                               "permissionDecision": "deny",
                               "permissionDecisionReason": "Jack policy denied operation"}}



def test_codex_patch_hook_preserves_exact_freeform_payload():
    from Codex.hook_contract import parse_patch_hook, reconcile_released_patch_call
    patch = "*** Begin Patch\r\n*** Add File: café.txt\r\n+  text\r\n*** End Patch\r\n"
    observation = parse_patch_hook(_codex_shell_hook(
        tool_name="apply_patch", tool_input={"command": patch}))
    original = {"input": patch}
    call = {"id": "call-1", "function": {"name": "apply_patch",
                                       "arguments": original}}
    actual = reconcile_released_patch_call(observation, call)
    assert actual == original
    actual["input"] = "changed"
    assert original["input"] == patch
    assert observation.reported_cwd == "/workspace"


@pytest.mark.parametrize("overrides", [{"hook_event_name": "PostToolUse"}])
def test_codex_patch_hook_rejects_unestablished_projection(overrides):
    from Codex.hook_contract import parse_patch_hook, HookContractError
    event = _codex_shell_hook(tool_name="apply_patch")
    event.update(overrides)
    with pytest.raises(HookContractError):
        parse_patch_hook(event)


@pytest.mark.parametrize("call", [{"id": "wrong", "function": {"name": "apply_patch", "arguments": {"input": "patch"}}}])
def test_codex_patch_hook_rejects_mismatched_release(call):
    from Codex.hook_contract import parse_patch_hook, reconcile_released_patch_call, HookContractError
    observation = parse_patch_hook(_codex_shell_hook(
        tool_name="apply_patch", tool_input={"command": "patch"}))
    with pytest.raises(HookContractError):
        reconcile_released_patch_call(observation, call)



def test_owned_foreground_mode_is_explicit_and_not_forwarded(monkeypatch, tmp_path):
    import os
    executable = tmp_path / "codex.exe"
    executable.touch()
    runtime = connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack")
    monkeypatch.setenv("JACK_CODEX_OWNED_SESSION", "1")
    monkeypatch.setattr(connections.subprocess, "run",
                        lambda *args, **kwargs: pytest.fail("unowned fallback"))
    calls = []

    def owned(command, cwd, env):
        assert "JACK_CODEX_OWNED_SESSION" not in env
        assert cwd == tmp_path
        assert command[1:] == ["-NoProfile", "-Command", connections._CODEX_CONSOLE_SCRIPT]
        assert env["JACK_HARNESS_EXECUTABLE"] == str(executable.resolve())
        calls.append(command)
        return 7

    monkeypatch.setattr(connections, "_run_owned_codex_foreground", owned)
    installation = connections.AgentInstallation("Codex CLI", str(executable))
    if os.name == "nt":
        assert connections.launch_codex(installation, runtime, tmp_path, "") == 7
        assert len(calls) == 1
    else:
        with pytest.raises(RuntimeError, match="require Windows"):
            connections.launch_codex(installation, runtime, tmp_path, "")
        assert not calls


@pytest.mark.parametrize("interrupt", [False])
def test_owned_foreground_always_attempts_scope_settlement(monkeypatch, tmp_path, interrupt):
    from Codex import windows_session_scope

    events = []

    class Process:
        def wait(self):
            events.append("wait")
            if interrupt:
                raise KeyboardInterrupt
            return 7

    class Scope:
        def __enter__(self):
            events.append("enter")
            return self

        def __exit__(self, *exc):
            events.append("close")

        def launch_foreground(self, command, *, cwd, env):
            assert command == ["stock-codex"]
            events.append("launch")
            return Process()

        def settle_foreground(self, process, report):
            events.append("settle")
            report.update(owned_scope_forced_teardown=False,
                          owned_scope_members_after_close=0)

    monkeypatch.setattr(windows_session_scope, "WindowsSessionScope", Scope)
    if interrupt:
        with pytest.raises(KeyboardInterrupt):
            connections._run_owned_codex_foreground(["stock-codex"], tmp_path, {})
    else:
        assert connections._run_owned_codex_foreground(["stock-codex"], tmp_path, {}) == 7
    assert events == ["enter", "launch", "wait", "settle", "close"]



@pytest.mark.parametrize("failure", ["existing"])
def test_optional_codex_catalog_failure_preserves_local_inference(monkeypatch, tmp_path, capsys, failure):
    import json
    runtime = connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack", 8192)
    template = {"shell_type": "unified_exec", "apply_patch_tool_type": "freeform",
                "truncation_policy": {"mode": "tokens", "limit": 1000}}
    calls = []

    def run(args, **kwargs):
        assert "JACK_CODEX_API_TOKEN" not in kwargs["env"]
        calls.append(args)
        return SimpleNamespace(returncode=0, stdout=json.dumps({"models": [template]}))

    monkeypatch.setattr(connections.subprocess, "run", run)
    path = tmp_path / "jack-model-catalog.json"
    if failure == "existing":
        path.write_text("untrusted existing catalog", encoding="utf-8")
    elif failure == "write":
        original = Path.open

        def open_file(self, *args, **kwargs):
            if self == path:
                raise PermissionError("private-fixture-path")
            return original(self, *args, **kwargs)

        monkeypatch.setattr(Path, "open", open_file)
    else:
        def fail(*args, **kwargs):
            raise ValueError("private-fixture-value")

        monkeypatch.setattr(connections.json, "dump", fail)

    args = connections._codex_session_overrides(
        ["codex"], runtime, "jack_test", "selected-token", tmp_path)
    assert args == connections._codex_overrides(runtime, "jack_test", "selected-token")
    assert len(calls) == 1
    assert not any(arg.startswith("model_catalog_json=") for arg in args)
    assert "using native fallback metadata" in capsys.readouterr().out
    if failure == "existing":
        assert path.read_text(encoding="utf-8") == "untrusted existing catalog"



def test_windows_codex_console_uses_fixed_source_and_private_environment(monkeypatch):
    monkeypatch.setattr(connections.shutil, "which", lambda name: r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
    command = [r"C:\Program Files\codex.exe", "-c", 'model="quoted $name; $(other)"', ""]
    env = {"JACK_CODEX_API_TOKEN": "private-fixture-token", "CODEX_HOME": "session"}
    args, wrapped = connections._windows_codex_console(command, env)
    assert args[1:] == ["-NoProfile", "-Command", connections._CODEX_CONSOLE_SCRIPT]
    assert wrapped["JACK_HARNESS_EXECUTABLE"] == command[0]
    assert wrapped["JACK_HARNESS_ARGUMENTS"] == connections.subprocess.list2cmdline(command[1:])
    assert wrapped["JACK_CODEX_API_TOKEN"] == env["JACK_CODEX_API_TOKEN"]
    assert env == {"JACK_CODEX_API_TOKEN": "private-fixture-token", "CODEX_HOME": "session"}
    assert "private-fixture-token" not in " ".join(args)
    assert "private-fixture-token" not in wrapped["JACK_HARNESS_ARGUMENTS"]
    assert command[2] not in args[-1]
    assert "Remove-Item Env:JACK_HARNESS_EXECUTABLE,Env:JACK_HARNESS_ARGUMENTS" in args[-1]
    assert "$start.UseShellExecute = $false" in args[-1]


def test_windows_codex_console_missing_shell_is_explicit(monkeypatch):
    monkeypatch.setattr(connections.shutil, "which", lambda name: None)
    with pytest.raises(ValueError, match="PowerShell launcher is unavailable"):
        connections._windows_codex_console(["codex"], {})


def test_codex_inspector_preserves_native_permissions_and_web_mcp():
    import dataclasses
    import tomllib
    runtime = connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack",
                                       reasoning_profile="inspector")
    args = connections._codex_overrides(runtime, "jack_test", "test-token", isolated=False)
    config = tomllib.loads("\n".join(args[1::2]))
    assert "sandbox_mode" not in config and "approval_policy" not in config
    assert "web_search" not in config
    assert config["features"] == {"tui_multi_backend": False}
    assert "mcp_servers" not in config
    assert config["shell_environment_policy"]["set"]["JACK_CODEX_API_TOKEN"] == ""
    for profile in (None, "agentic", "coder"):
        ordinary = dataclasses.replace(runtime, reasoning_profile=profile)
        config = tomllib.loads("\n".join(connections._codex_overrides(
            ordinary, "jack_test", "", isolated=False)[1::2]))
        assert "sandbox_mode" not in config and "approval_policy" not in config
    isolated = tomllib.loads("\n".join(connections._codex_overrides(
        runtime, "jack_test", "", isolated=True)[1::2]))
    assert "sandbox_mode" not in isolated and "approval_policy" not in isolated


@pytest.mark.parametrize("profile", ["inspector", "Local Agentic (Preserve Thinking)"])
@pytest.mark.parametrize("isolated", [False, True])
def test_managed_inspector_mcp_registration_preserves_permission_modes(profile, isolated):
    runtime = connections.LocalRuntime("r", "l", "127.0.0.1", 8001, "jack",
                                       reasoning_profile=profile, inspector_mcp=True)
    config = tomllib.loads("\n".join(connections._codex_overrides(
        runtime, "jack_test", "secret", isolated=isolated)[1::2]))
    assert config["mcp_servers"]["jack_inspector"] == {
        "url": "http://127.0.0.1:8001/jack/inspector/mcp",
        "bearer_token_env_var": "JACK_CODEX_API_TOKEN"}
    assert "sandbox_mode" not in config and "approval_policy" not in config
    if isolated:
        assert config["web_search"] == "disabled"
        assert config["features"] == {"plugins": False, "tui_multi_backend": False}
    else:
        assert "web_search" not in config
        assert config["features"] == {"tui_multi_backend": False}
    assert "secret" not in str(config)
