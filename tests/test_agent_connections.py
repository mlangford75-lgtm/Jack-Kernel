"""Portable connection contract; no real agent or external inference required."""

from pathlib import Path
from types import SimpleNamespace

import pytest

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


@pytest.mark.parametrize("host,expected", [
    ("127.0.0.1", "127.0.0.1"),
    ("localhost", "127.0.0.1"),
    ("0.0.0.0", "127.0.0.1"),
    ("[::]", "::1"),
    ("::1", "::1"),
])
def test_local_endpoint_normalization(manifest, host, expected):
    manifest["endpoint"]["actual_host"] = host
    assert connections._local_endpoint(manifest) == (expected, 8123)


@pytest.mark.parametrize("port", [0, -1, 65536, True, "8123", None])
def test_invalid_ports_rejected(manifest, port):
    manifest["endpoint"]["actual_port"] = port
    with pytest.raises(ValueError):
        connections._local_endpoint(manifest)


@pytest.mark.parametrize("host", ["example.org", "192.168.1.1", "127.0.0.1.example.org"])
def test_remote_endpoint_never_probed(monkeypatch, manifest, host):
    manifest["endpoint"]["actual_host"] = host
    monkeypatch.setattr(connections, "_identity_request",
                        lambda *args: pytest.fail("Unexpected network request"))
    with pytest.raises(ValueError):
        connections.verify_runtime(manifest, "test-token")


@pytest.mark.parametrize("bad_identity", [
    {"name": "Other service"}, {"runtime_id": "different"},
    {"lane_id": "different"},
])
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


@pytest.mark.parametrize("bad_identity", [
    {"runtime_id": "different"}, {"lane_id": "different"},
    {"name": "Other service"}, {"virtual_model": ""},
])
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
    executable = str(tmp_path / "pi")
    monkeypatch.setattr(connections.shutil, "which",
                        lambda name: executable if name == "pi" else None)
    assert connections.discover_agents() == (
        connections.AgentInstallation("Pi", executable),)


def test_portable_launch_preserves_user_configuration(monkeypatch, tmp_path):
    package = tmp_path / "Jack package"
    pi_dir = package / "Pi"
    pi_dir.mkdir(parents=True)
    (pi_dir / "jack-kernel.ts").write_text("// provider", encoding="utf-8")
    (pi_dir / "start-pi-portable.ps1").write_text("# launcher", encoding="utf-8")
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    registry = tmp_path / "runtimes"
    registry.mkdir()
    existing = tmp_path / "existing-pi"
    existing.mkdir()
    settings = existing / "settings.json"
    settings.write_bytes(b'{"preserve":true}')
    monkeypatch.setenv("PI_CODING_AGENT_DIR", str(existing))
    monkeypatch.setenv("JACK_BACKEND_API_KEY", "backend-secret")
    monkeypatch.setenv("JACK_PI_CONTROL_TOKEN", "worker-secret")
    executable = str(tmp_path / "stock-pi")
    runtime = connections.LocalRuntime(
        "jack-test", "lane-test", "127.0.0.1", 8123, "jack-test-model")
    seen = []

    def run(args, *, cwd, env, check):
        assert cwd == workspace
        assert not check
        assert env["JACK_PI_JACK_TOKEN"] == "selected-token"
        assert env["JACK_PI_EXPECTED_LANE_ID"] == "lane-test"
        assert env["JACK_PI_MANAGED_LOCAL"] == "1"
        assert "JACK_BACKEND_API_KEY" not in env
        assert "JACK_PI_CONTROL_TOKEN" not in env
        assert "selected-token" not in args
        if connections.os.name == "nt":
            assert args[args.index("-PiExecutable") + 1] == executable
            assert args[args.index("-JackRuntimeId") + 1] == runtime.runtime_id
            assert args[args.index("-Model") + 1] == runtime.model
        else:
            assert args[0] == executable
            agent_dir = Path(env["PI_CODING_AGENT_DIR"])
            assert agent_dir.is_dir() and agent_dir != existing
            assert not Path(env["JACK_PI_CONTROL_CONFIG"]).exists()
            assert "--no-session" in args
            assert args[args.index("-e") + 1] == str(pi_dir / "jack-kernel.ts")
            assert args[args.index("--provider") + 1] == "jack-kernel"
            assert args[args.index("--model") + 1] == runtime.model
            seen.append(agent_dir.parent)
        return SimpleNamespace(returncode=17)

    monkeypatch.setattr(connections.shutil, "which", lambda name: str(tmp_path / name))
    monkeypatch.setattr(connections.subprocess, "run", run)
    assert connections.launch_pi(
        connections.AgentInstallation("Pi", executable), runtime, registry,
        workspace, "selected-token", package) == 17
    assert settings.read_bytes() == b'{"preserve":true}'
    for root in seen:
        assert not root.exists()
