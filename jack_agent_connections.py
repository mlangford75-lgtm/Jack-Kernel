"""Host-owned, opt-in agent connections for the interactive launcher.

This module is not a new execution authority. A cooperating adapter keeps
using the existing Kernel admission and lifecycle endpoints. Native agents
remain independently installed; no package or global settings are changed.
"""
from __future__ import annotations

from dataclasses import dataclass
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from typing import Mapping, Any


@dataclass(frozen=True)
class AgentInstallation:
    name: str
    executable: str


@dataclass(frozen=True)
class LocalRuntime:
    runtime_id: str
    lane_id: str
    host: str
    port: int
    model: str


def discover_agents() -> tuple[AgentInstallation, ...]:
    """Discover PATH installations; presence is not a compatibility claim."""
    found = []
    for name, command in (("Pi", "pi"), ("OpenCode", "opencode"),
                          ("Codex CLI", "codex"), ("Claude Code", "claude"),
                          ("Qwen Code", "qwen"), ("Gemini CLI", "gemini"),
                          ("goose", "goose"), ("Aider", "aider"),
                          ("Mistral Vibe", "vibe"), ("Factory Droid", "droid"),
                          ("Amp", "amp"), ("OpenClaw", "openclaw"),
                          ("OpenHands", "openhands"), ("Hermes", "hermes")):
        executable = None
        if os.name == "nt":
            executable = shutil.which(command + ".cmd") or shutil.which(command + ".exe")
        executable = executable or shutil.which(command)
        if executable:
            found.append(AgentInstallation(name, str(Path(executable).absolute())))
    return tuple(found)


def _local_endpoint(manifest: Mapping[str, Any]) -> tuple[str, int]:
    endpoint = manifest.get("endpoint")
    if not isinstance(endpoint, dict):
        raise ValueError("Runtime endpoint is unavailable.")
    host = str(endpoint.get("actual_host") or "").strip().lower().strip("[]")
    if host in {"0.0.0.0", "localhost"}:
        host = "127.0.0.1"
    elif host == "::":
        host = "::1"
    port = endpoint.get("actual_port")
    if host not in {"127.0.0.1", "::1"} or type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("This portable connector requires a local Jack listener.")
    return host, port


def _identity_request(host: str, port: int, path: str, token: str = "") -> dict:
    """Bounded, direct local HTTP; no redirect or environment proxy."""
    connection = http.client.HTTPConnection(host, port, timeout=2)
    try:
        headers = {"Accept": "application/json"}
        if token:
            headers["Authorization"] = "Bearer " + token
        connection.request("GET", path, headers=headers)
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError("Jack runtime identity could not be verified.")
        raw = response.read(256 * 1024 + 1)
        if len(raw) > 256 * 1024:
            raise ValueError("Runtime identity response exceeds the local limit.")
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            raise ValueError("Invalid runtime identity response.")
        return payload
    except (http.client.HTTPException, UnicodeError, RecursionError) as exc:
        raise ValueError("Invalid runtime identity response.") from exc
    finally:
        connection.close()


def verify_runtime(manifest: Mapping[str, Any], token: str) -> LocalRuntime:
    """Bind to the selected live identity, not merely the advertised port."""
    runtime_id = manifest.get("runtime_id")
    lane_id = manifest.get("lane_id")
    if not isinstance(runtime_id, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,96}", runtime_id):
        raise ValueError("Invalid registered runtime identity.")
    if not isinstance(lane_id, str) or not lane_id:
        raise ValueError("Invalid registered lane identity.")
    host, port = _local_endpoint(manifest)
    # Public marker first: do not send a Jack API token to an endpoint that
    # does not even report the selected Kernel identity. The local registry
    # and selected listener remain operator-trusted, not remote attestation.
    def matches(payload):
        return (payload.get("name") == "Jack Kernel"
                and payload.get("runtime_id") == runtime_id
                and payload.get("lane_id") == lane_id)
    if not matches(_identity_request(host, port, "/")):
        raise ValueError("The selected endpoint is not the registered Jack runtime.")
    identity = _identity_request(host, port, "/jack/runtime-identity", token)
    if not matches(identity):
        raise ValueError("Authenticated Jack runtime identity changed.")
    model = identity.get("virtual_model")
    if not isinstance(model, str) or not model.strip():
        raise ValueError("The runtime has no usable virtual model.")
    return LocalRuntime(runtime_id, lane_id, host, port, model)


def _pi_environment(token: str) -> dict[str, str]:
    # Do not propagate Jack-owned backend, credential or security-policy
    # settings from the launcher into the independent agent process.
    env = {key: value for key, value in os.environ.items()
           if not key.upper().startswith("JACK_")}
    if token:
        env["JACK_PI_JACK_TOKEN"] = token
    return env


def launch_pi(installation: AgentInstallation, runtime: LocalRuntime,
              registry: Path, workspace: Path, token: str,
              package_root: Path) -> int:
    """Run stock Pi in a fresh session with the bundled provider.

    Interactive provider admission is distinct from privileged worker
    control. No private bridge token is granted by this connection.
    """
    if installation.name != "Pi":
        raise ValueError("Only the Pi connection is implemented.")
    workspace = workspace.resolve(strict=True)
    if not workspace.is_dir():
        raise ValueError("The workspace is not a directory.")
    registry = registry.resolve(strict=True)
    package_root = package_root.resolve(strict=True)
    provider = package_root / "Pi" / "jack-kernel.ts"
    if not provider.is_file():
        raise ValueError("Jack's bundled Pi provider is missing.")
    env = _pi_environment(token)
    env["JACK_PI_MANAGED_LOCAL"] = "1"
    env["JACK_PI_EXPECTED_LANE_ID"] = runtime.lane_id
    # On Windows use the bundled PowerShell launcher rather than constructing
    # a cmd.exe command string around an npm shim and user paths.
    if os.name == "nt":
        shell = shutil.which("powershell.exe") or shutil.which("pwsh.exe")
        script = package_root / "Pi" / "start-pi-portable.ps1"
        if not shell or not script.is_file():
            raise ValueError("The portable Windows Pi launcher is unavailable.")
        args = [shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                str(script), "-JackRuntimeId", runtime.runtime_id,
                "-Model", runtime.model, "-Workspace", str(workspace),
                "-JackRuntimeRegistryDir", str(registry),
                "-PiExecutable", installation.executable]
        return subprocess.run(args, cwd=workspace, env=env, check=False).returncode

    with tempfile.TemporaryDirectory(prefix="jack-pi-") as temporary:
        root = Path(temporary)
        agent_dir = root / "agent"
        agent_dir.mkdir()
        env.update({
            "PI_CODING_AGENT_DIR": str(agent_dir),
            "PI_CODING_AGENT_SESSION_DIR": str(agent_dir / "sessions"),
            "JACK_PI_CONTROL_CONFIG": str(root / "jack-kernel.json"),
            "JACK_PI_JACK_RUNTIME_ID": runtime.runtime_id,
            "JACK_PI_JACK_RUNTIME_REGISTRY_DIR": str(registry),
        })
        args = [installation.executable, "--no-extensions", "--no-mcp", "-e", str(provider),
                "--no-session", "--provider", "jack-kernel", "--model", runtime.model,
                "--models", "jack-kernel/*"]
        return subprocess.run(args, cwd=workspace, env=env, check=False).returncode
