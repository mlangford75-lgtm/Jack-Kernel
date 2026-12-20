"""Host-owned, opt-in agent connections for the interactive launcher.

This module is not a new execution authority. A cooperating adapter keeps
using the existing Kernel admission and lifecycle endpoints. Native agents
remain independently installed; no package or global settings are changed.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, replace
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile
import sys
import time
import uuid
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
    context_window: int | None = None
    reasoning_profile: str | None = None
    inspector_mcp: bool = False
    responses_client_tool_search: bool = False


def _registered_codex_executable() -> str | None:
    """Fallback to the current user's registered Windows Codex package.

    Do not enumerate WindowsApps by guessing a version or request elevation.
    An accessible, unambiguous stock CLI binary is still only discovery.
    """
    root = Path(os.environ.get("SystemRoot", r"C:\Windows"))
    shell = root / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    if not shell.is_absolute() or not shell.is_file():
        return None
    script = (
        "$ErrorActionPreference = 'Stop'; "
        "[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false); "
        "Get-AppxPackage -Name 'OpenAI.Codex' | "
        "Where-Object { $_.PackageFamilyName -eq 'OpenAI.Codex_2p2nqsd0c76g0' } | "
        "ForEach-Object { $_.InstallLocation }"
    )
    try:
        result = subprocess.run(
            [str(shell), "-NoProfile", "-NonInteractive", "-Command", script],
            stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8",
            errors="strict", timeout=5, check=False,
            env={k: v for k, v in os.environ.items()
                 if not k.upper().startswith(("JACK_", "CODEX_"))})
        if result.returncode:
            return None
        candidates = set()
        for line in result.stdout.splitlines():
            location = Path(line.strip())
            if not location.is_absolute():
                continue
            candidate = location / "app" / "resources" / "codex.exe"
            if candidate.is_file():
                candidates.add(str(candidate))
        return next(iter(candidates)) if len(candidates) == 1 else None
    except (OSError, UnicodeError, subprocess.SubprocessError):
        return None


def discover_agents() -> tuple[AgentInstallation, ...]:
    """Discover stock installations; presence is not a compatibility claim."""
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
            if name == "Codex CLI":
                executable = shutil.which(command + ".exe") or shutil.which(command + ".cmd")
            else:
                executable = shutil.which(command + ".cmd") or shutil.which(command + ".exe")
        executable = executable or shutil.which(command)
        if not executable and os.name == "nt" and name == "Codex CLI":
            executable = _registered_codex_executable()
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


def discover_live_runtimes(manifests):
    """List only registrations matching a live public local identity.

    Probe each endpoint once per discovery. Never send credentials while
    listing. Authenticated identity verification remains mandatory at launch.
    Registry records are left intact, including those of stopping runtimes.
    """
    observed = {}
    seen = set()
    result = []
    for item in manifests:
        if item.get("status") != "ready" or not item.get("process_alive"):
            continue
        runtime_id, lane_id = item.get("runtime_id"), item.get("lane_id")
        if (not isinstance(runtime_id, str)
                or not re.fullmatch(r"[A-Za-z0-9._-]{1,96}", runtime_id)
                or not isinstance(lane_id, str) or not lane_id):
            continue
        try:
            endpoint = _local_endpoint(item)
        except ValueError:
            continue
        if endpoint not in observed:
            try:
                observed[endpoint] = _identity_request(*endpoint, "/")
            except (ValueError, OSError):
                observed[endpoint] = {}
        identity = observed[endpoint]
        key = (endpoint, runtime_id, lane_id)
        if (key not in seen and identity.get("name") == "Jack Kernel"
                and identity.get("runtime_id") == runtime_id
                and identity.get("lane_id") == lane_id):
            result.append(item)
            seen.add(key)
    return result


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
    details = identity.get("runtime_identity")
    policy = details.get("context_policy") if isinstance(details, dict) else None
    context = policy.get("context_length") if isinstance(policy, dict) else None
    if type(context) is not int or context <= 0:
        context = None
    profile = details.get("reasoning_profile") if isinstance(details, dict) else None
    return LocalRuntime(runtime_id, lane_id, host, port, model, context,
                        profile if isinstance(profile, str) else None,
                        isinstance(details, dict) and details.get("inspector_local_mcp") is True,
                        isinstance(details, dict) and details.get("responses_client_tool_search") is True)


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
    """Launch normal configured Pi with a session-local Jack connection.

    Preserve native settings, extensions, MCP and persistent sessions. The
    separate portable launcher remains available for isolated qualification.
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
    env.update({
        "JACK_PI_MANAGED_LOCAL": "1",
        "JACK_PI_EXPECTED_LANE_ID": runtime.lane_id,
        "JACK_PI_JACK_RUNTIME_ID": runtime.runtime_id,
        "JACK_PI_JACK_RUNTIME_REGISTRY_DIR": str(registry),
    })

    # Pi deduplicates explicit/discovered extensions by path. Use the already
    # installed Jack extension when identical, not a second provider instance.
    agent_dir = Path(env.get("PI_CODING_AGENT_DIR") or
                     (Path.home() / ".pi" / "agent")).expanduser()
    if not agent_dir.is_absolute():
        agent_dir = workspace / agent_dir
    installed = agent_dir / "extensions" / "jack-kernel.ts"
    if installed.is_file():
        if installed.read_text(encoding="utf-8-sig") != provider.read_text(encoding="utf-8-sig"):
            raise ValueError(
                "The installed Pi Jack provider differs from this checkout. "
                "Refresh it with Pi/install-jack-kernel-extension.ps1, or remove "
                "only the stale Jack extension from the selected Pi profile: " + str(installed)
            )
        provider = installed.resolve()

    # Isolate only Jack connection configuration, not the user's Pi home.
    # Do not borrow the legacy provider token or grant private worker control.
    with tempfile.TemporaryDirectory(prefix="jack-pi-connection-") as temporary:
        env["JACK_PI_CONTROL_CONFIG"] = str(Path(temporary) / "jack-kernel.json")
        if os.name == "nt":
            shell = shutil.which("powershell.exe") or shutil.which("pwsh.exe")
            script = package_root / "Pi" / "start-pi-interactive.ps1"
            if not shell or not script.is_file():
                raise ValueError("The interactive Windows Pi launcher is unavailable.")
            args = [shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    str(script), "-PiExecutable", installation.executable,
                    "-Provider", str(provider), "-Model", runtime.model]
            return subprocess.run(args, cwd=workspace, env=env, check=False,
                                  creationflags=subprocess.CREATE_NEW_CONSOLE).returncode
        args = [installation.executable, "-e", str(provider),
                "--provider", "jack-kernel", "--model", runtime.model]
        return subprocess.run(args, cwd=workspace, env=env, check=False).returncode


def _codex_command(installation: AgentInstallation) -> list[str]:
    """Launch an installed executable, not an interpolated command string.

    The standard Windows npm shim is resolved to its installed JS entrypoint
    and Node executable. An unknown batch wrapper is not treated as trusted
    shell source. Native executables and POSIX executable launchers are direct.
    """
    if installation.name != "Codex CLI":
        raise ValueError("Only a Codex CLI installation can use this connector.")
    executable = Path(installation.executable).resolve(strict=True)
    if not executable.is_file():
        raise ValueError("The selected Codex executable is unavailable.")
    if executable.suffix.lower() in {".cmd", ".bat", ".ps1"}:
        if executable.name.lower() != "codex.cmd":
            raise ValueError("Use an installed Codex executable or standard npm shim.")
        entry = executable.parent / "node_modules" / "@openai" / "codex" / "bin" / "codex.js"
        node = shutil.which("node.exe") or shutil.which("node")
        if not entry.is_file() or not node:
            raise ValueError("The npm Codex entrypoint or Node runtime is unavailable.")
        return [str(Path(node).resolve(strict=True)), str(entry.resolve(strict=True))]
    return [str(executable)]


def _codex_environment(token: str, home: Path | None) -> dict[str, str]:
    """Supply Jack's selected credential; preserve normal home for interactive use.

    A non-None home selects the existing isolated qualification environment.
    """
    excluded = {
        "OPENAI_API_KEY", "OPENAI_BASE_URL", "OPENAI_API_BASE",
        "OPENAI_ACCESS_TOKEN", "OPENAI_ADMIN_KEY", "OPENAI_ORG_ID",
        "OPENAI_PROJECT_ID", "CHATGPT_ACCESS_TOKEN",
        "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY",
    }
    if home is None:
        # Preserve the user's normal Codex home and network configuration.
        # The selected local inference endpoint must still bypass proxies.
        excluded.difference_update({"HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY"})
        env = {k: v for k, v in os.environ.items()
               if not k.upper().startswith("JACK_")
               and (not k.upper().startswith("CODEX_") or k.upper() == "CODEX_HOME")
               and k.upper() not in excluded}
        proxy_exclusions = [v for k, v in env.items() if k.upper() == "NO_PROXY"]
        env = {k: v for k, v in env.items() if k.upper() != "NO_PROXY"}
        env["NO_PROXY"] = ",".join([*filter(None, proxy_exclusions), "127.0.0.1,localhost,::1"])
    else:
        env = {k: v for k, v in os.environ.items()
               if not k.upper().startswith(("JACK_", "CODEX_"))
               and k.upper() not in excluded}
        env["CODEX_HOME"] = str(home)
        env["NO_PROXY"] = "127.0.0.1,localhost,::1"
    if token:
        env["JACK_CODEX_API_TOKEN"] = token
    return env


def _codex_overrides(runtime: LocalRuntime, provider: str, token: str,
                     *, isolated: bool = True) -> list[str]:
    """Use CLI precedence for the selected model and whole provider table.

    Per-session provider IDs avoid merging an unrelated project provider table.
    The credential is supplied through env_key, never TOML or argv.
    """
    host, port = _local_endpoint({"endpoint": {
        "actual_host": runtime.host, "actual_port": runtime.port}})
    authority = "[::1]" if host == "::1" else host
    if not isinstance(runtime.model, str) or not runtime.model.strip():
        raise ValueError("The runtime has no usable virtual model.")
    def quoted(value: str) -> str:
        # JSON basic-string escaping is compatible with TOML for these values.
        # Escape DEL explicitly, since it is not permitted literally in TOML.
        return json.dumps(value, ensure_ascii=False).replace(chr(127), r"\u007f")
    fields = [
        'name = "Jack Kernel"',
        "base_url = " + quoted(f"http://{authority}:{port}/v1"),
        'wire_api = "responses"',
        "requires_openai_auth = false",
        "supports_websockets = false",
    ]
    if token:
        fields.append('env_key = "JACK_CODEX_API_TOKEN"')
    values = [
        "model_provider=" + quoted(provider),
        "model=" + quoted(runtime.model),
        "model_providers." + provider + "={" + ", ".join(fields) + "}",
        # A remembered TUI host preference can otherwise select Codex Cloud
        # even with a local provider override. Keep this Jack-owned connection
        # local; do not edit the user's saved host preferences or global config.
        "features.tui_multi_backend=false",
        # Presentation only: Jack remains the sole reasoning authority.
        "hide_agent_reasoning=false",
        "show_raw_agent_reasoning=true",
    ]
    if isolated:
        # Retain the reproducible qualification profile, not the user's home.
        values.extend(['web_search="disabled"', "features.plugins=false"])
        if os.name == "nt":
            values.append('windows.sandbox="unelevated"')
    elif token:
        # Override only the selected credential in native shell children.
        # Do not replace the user's existing exclude/include policy or map.
        # Codex applies shell_environment_policy.set after inherited variables.
        values.append('shell_environment_policy.set.JACK_CODEX_API_TOKEN=""')
    # Both normal and isolated sessions register the real local inspection
    # service only after the verified runtime advertises it. The native
    # sandbox/approval settings and the isolated profile remain unchanged.
    if runtime.inspector_mcp:
        fields = ["url = " + quoted(f"http://{authority}:{port}/jack/inspector/mcp")]
        if token:
            fields.append('bearer_token_env_var = "JACK_CODEX_API_TOKEN"')
        values.append("mcp_servers.jack_inspector={" + ", ".join(fields) + "}")
    if type(runtime.context_window) is int and runtime.context_window > 0:
        values.append("model_context_window=" + str(runtime.context_window))
    return [arg for value in values for arg in ("-c", value)]


def _codex_local_catalog(bundled: Any, runtime: LocalRuntime) -> dict | None:
    """Describe the local gateway using a native direct-tool profile.

    Do not inherit cloud model identity, context sizes, reasoning presets,
    upgrade targets, service tiers or extra hosted tool capabilities.
    """
    if type(runtime.context_window) is not int or runtime.context_window <= 0:
        return None
    models = bundled.get("models") if isinstance(bundled, dict) else None
    if not isinstance(models, list):
        return None
    # Prefer an installed direct-tool template with search support when Jack
    # has the corresponding runtime capability; otherwise retain direct tools.
    candidates = sorted(models, key=lambda item: not (
        runtime.responses_client_tool_search and isinstance(item, dict)
        and item.get("supports_search_tool") is True))
    for item in candidates:
        if (not isinstance(item, dict)
                or item.get("tool_mode") not in (None, "direct")
                or item.get("shell_type") != "unified_exec"
                or item.get("apply_patch_tool_type") != "freeform"
                or item.get("use_responses_lite", False) is not False):
            continue
        truncation = item.get("truncation_policy")
        if not isinstance(truncation, dict):
            continue
        entry = {
            "slug": runtime.model,
            "display_name": runtime.model,
            "description": "Local Jack Kernel gateway",
            "supported_reasoning_levels": [],
            "default_reasoning_level": None,
            "shell_type": item["shell_type"],
            "apply_patch_tool_type": item["apply_patch_tool_type"],
            "visibility": "list",
            "supported_in_api": True,
            "priority": 0,
            "support_verbosity": False,
            # Jack supplies reasoning telemetry; any requested summary/effort
            # is ignored by the Responses-to-Chat authority boundary.
            "supports_reasoning_summary_parameter": True,
            # Advertise the gateway's actual client-search bridge only when the
            # installed harness has a matching direct-tool search profile.
            "supports_search_tool": (runtime.responses_client_tool_search
                                     and item.get("supports_search_tool") is True),
            "truncation_policy": truncation,
            "experimental_supported_tools": [],
            "context_window": runtime.context_window,
            "max_context_window": runtime.context_window,
            "use_responses_lite": False,
        }
        # Preserve explicit direct mode from newer installed catalogs; older
        # catalogs omit it. Do not import Code Mode.
        if item.get("tool_mode") == "direct":
            entry["tool_mode"] = "direct"
        # Retain the installed harness's instructions for its direct tools,
        # not instructions copied from an unrelated cloud model externally.
        if isinstance(item.get("base_instructions"), str):
            entry["base_instructions"] = item["base_instructions"]
        elif isinstance(item.get("model_messages"), dict):
            entry["model_messages"] = item["model_messages"]
        else:
            entry["base_instructions"] = "Assist the user with their coding tasks."
        return {"models": [entry]}
    return None


def _codex_discover_runtime_context(runtime: LocalRuntime, token: str) -> LocalRuntime:
    """Resolve cold-start metadata before choosing the installed tool profile.

    Runtime identity deliberately does not resolve the backend. The existing
    authenticated health endpoint does, without an inference or tool call.
    Leave an unavailable context honestly unknown; never guess a capacity.
    """
    if type(runtime.context_window) is int and runtime.context_window > 0:
        return runtime
    host, port = _local_endpoint({"endpoint": {
        "actual_host": runtime.host, "actual_port": runtime.port}})

    def matches(payload):
        return (payload.get("name") == "Jack Kernel"
                and payload.get("runtime_id") == runtime.runtime_id
                and payload.get("lane_id") == runtime.lane_id
                and payload.get("virtual_model") == runtime.model)

    try:
        public = _identity_request(host, port, "/")
    except (OSError, ValueError):
        return runtime
    if not matches(public):
        raise ValueError("Jack runtime changed before Codex metadata discovery.")
    try:
        health = _identity_request(host, port, "/health", token)
    except (OSError, ValueError):
        return runtime
    if not matches(health):
        raise ValueError("Authenticated Jack runtime changed during Codex metadata discovery.")
    context = health.get("context_length")
    if type(context) is int and context > 0:
        return replace(runtime, context_window=context)
    return runtime


def _codex_session_overrides(command: list[str], runtime: LocalRuntime,
                             provider: str, token: str, home: Path,
                             *, isolated: bool = True) -> list[str]:
    """Build session-local settings shared by launch and qualification.

    The bundled diagnostic is optional, bounded, credential-free and does
    not refresh a remote catalog. Unsupported clients keep inference using
    their native fallback metadata; do not invent a compatible tool profile.
    """
    runtime = _codex_discover_runtime_context(runtime, token)
    overrides = _codex_overrides(runtime, provider, token, isolated=isolated)
    if type(runtime.context_window) is not int or runtime.context_window <= 0:
        print("Codex tool catalog unavailable: Jack context window is not known; "
              "using native fallback metadata.", flush=True)
        return overrides
    try:
        result = subprocess.run(
            command + ["debug", "models", "--bundled"],
            cwd=home, env=_codex_environment("", home), stdin=subprocess.DEVNULL,
            capture_output=True, encoding="utf-8", errors="strict",
            timeout=15, check=False)
        catalog = (_codex_local_catalog(json.loads(result.stdout), runtime)
                   if result.returncode == 0 else None)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        catalog = None
    if catalog is None:
        print("Codex direct-tool catalog unavailable; using native fallback metadata.",
              flush=True)
        return overrides
    path = home / "jack-model-catalog.json"
    try:
        with path.open("x", encoding="utf-8") as stream:
            json.dump(catalog, stream, ensure_ascii=False)
    except (OSError, UnicodeError, ValueError, TypeError, RecursionError):
        # This file is only optional compatibility metadata. Do not stop an
        # otherwise usable local provider or disclose its private pathname.
        # Never pass a partial or pre-existing catalog to the native client.
        print("Codex local catalog could not be prepared; using native fallback metadata.",
              flush=True)
        return overrides
    # --bundled deliberately ignores config and the generated file. Inspect
    # the effective catalog instead. The explicit local catalog uses Codex's
    # static model manager in the credential-free diagnostic home.
    catalog_arg = "model_catalog_json=" + json.dumps(str(path), ensure_ascii=False)
    try:
        check = subprocess.run(
            command + ["-c", catalog_arg, "debug", "models"],
            cwd=home, env=_codex_environment("", home), stdin=subprocess.DEVNULL,
            capture_output=True, timeout=15, check=False)
        effective = json.loads(check.stdout) if check.returncode == 0 else {}
        models = effective.get("models", []) if isinstance(effective, dict) else []
        expected = catalog["models"][0]
        # Verify actual selection and discovery support, not only exit status.
        if (not isinstance(models, list) or len(models) != 1
                or not isinstance(models[0], dict)
                or any(models[0].get(key) != expected.get(key) for key in (
                    "slug", "context_window", "max_context_window", "supports_search_tool",
                    "shell_type", "apply_patch_tool_type", "use_responses_lite", "tool_mode"))):
            print("Codex rejected the local catalog settings; using native fallback metadata.",
                  flush=True)
            return overrides
    except (OSError, ValueError, subprocess.TimeoutExpired):
        print("Codex catalog compatibility check unavailable; using native fallback metadata.",
              flush=True)
        return overrides
    search = catalog["models"][0]["supports_search_tool"]
    print("Codex local direct-tool catalog configured "
          f"(client search advertised: {'yes' if search else 'no'}; "
          "native execution remains Codex-owned).", flush=True)
    return overrides + ["-c", catalog_arg]


@contextmanager
def _codex_session_home(prefix: str = "jack-codex-"):
    """Retain case outcomes even if a native background child locks its home.

    Bounded best-effort cleanup, never force termination or relax permissions
    outside the owned temporary directory. Report any residual home locally.
    """
    # CPython's TemporaryDirectory cleanup already handles read-only files
    # and avoids following directory junctions. Do not recursively chmod
    # model-controlled paths ourselves. Surface failures rather than silently
    # ignoring them, while retaining the existing bounded retries.
    directory = tempfile.TemporaryDirectory(prefix=prefix, ignore_cleanup_errors=False)
    home = Path(directory.name)
    try:
        yield home
    finally:
        failure = None
        for attempt in range(5):
            try:
                directory.cleanup()
            except OSError as exc:
                failure = (getattr(exc, "winerror", None), exc.errno)
            if not home.exists() and not home.is_symlink():
                break
            if attempt < 4:
                time.sleep(0.25 * (attempt + 1))
        else:
            print("Codex temporary session cleanup incomplete; inspect after "
                  "native processes settle: " + str(home), file=sys.stderr)
            if failure is not None:
                print(f"Cleanup error codes: winerror={failure[0]}, "
                      f"errno={failure[1]}", file=sys.stderr)


# Fixed PowerShell source, not assembled from executable paths or arguments.
# ProcessStartInfo passes the already-quoted native argument string directly
# to Windows, avoiding PowerShell 5.1's native argument re-quoting.
_CODEX_CONSOLE_SCRIPT = (
    "$ErrorActionPreference = 'Stop'; "
    "$start = New-Object System.Diagnostics.ProcessStartInfo; "
    "$start.FileName = $env:JACK_HARNESS_EXECUTABLE; "
    "$start.Arguments = $env:JACK_HARNESS_ARGUMENTS; "
    "Remove-Item Env:JACK_HARNESS_EXECUTABLE,Env:JACK_HARNESS_ARGUMENTS; "
    "$start.UseShellExecute = $false; "
    "$start.WorkingDirectory = [Environment]::CurrentDirectory; "
    "$child = [Diagnostics.Process]::Start($start); "
    "try { $child.WaitForExit(); $code = $child.ExitCode } "
    "finally { $child.Dispose() }; exit $code"
)


def _windows_codex_console(command: list[str], env: dict[str, str]):
    """Prepare a separate PowerShell host without evaluating native argv."""
    shell = shutil.which("powershell.exe") or shutil.which("pwsh.exe")
    if not shell:
        raise ValueError("A Windows PowerShell launcher is unavailable.")
    child_env = dict(env)
    child_env["JACK_HARNESS_EXECUTABLE"] = command[0]
    child_env["JACK_HARNESS_ARGUMENTS"] = subprocess.list2cmdline(command[1:])
    return [shell, "-NoProfile", "-Command", _CODEX_CONSOLE_SCRIPT], child_env


def launch_codex(installation: AgentInstallation, runtime: LocalRuntime,
                 workspace: Path, token: str) -> int:
    """Experimental inference connection, not a verified executor adapter.

    Preserve the normal Codex home, settings, plugins, MCP and history.
    Only connection metadata is temporary. Native sandbox and approvals remain
    user-configured for every Jack profile, including Inspector.
    CLI overrides pin initial inference to the verified Jack endpoint.
    Qualification runners retain their separate isolated homes.
    """
    workspace = workspace.resolve(strict=True)
    if not workspace.is_dir():
        raise ValueError("The workspace is not a directory.")
    command = _codex_command(installation)
    provider = "jack_local_" + uuid.uuid4().hex
    with _codex_session_home("jack-codex-connection-") as home:
        # Only the bundled-model diagnostic and optional catalog use this
        # directory. The foreground harness keeps its ordinary CODEX_HOME.
        overrides = _codex_session_overrides(
            command, runtime, provider, token, home, isolated=False)
        env = _codex_environment(token, None)
        print("Codex connection: inference and represented-path checks only. "
              "Native executor admission is not qualified; Codex sandbox and approvals remain in charge.",
              flush=True)
        if runtime.reasoning_profile == "inspector":
            print("Inspector: native Codex permission settings are preserved. "
                  "Jack local-file restrictions remain active; unrestricted native execution is withheld.",
                  flush=True)
            if not runtime.inspector_mcp:
                print("Inspector: managed local inspection service unavailable.", flush=True)
        native_command = command + overrides
        if os.name == "nt":
            native_command, env = _windows_codex_console(native_command, env)
        if os.environ.get("JACK_CODEX_OWNED_SESSION") == "1":
            if os.name != "nt":
                raise RuntimeError("Owned Codex foreground sessions require Windows")
            return _run_owned_codex_foreground(native_command, workspace, env)
        console = ({"creationflags": subprocess.CREATE_NEW_CONSOLE}
                   if os.name == "nt" else {})
        return subprocess.run(native_command, cwd=workspace,
                              env=env, check=False, **console).returncode


def _run_owned_codex_foreground(command, workspace, env):
    """Explicitly opt-in whole-session disposal, not native tool admission."""
    from Codex.windows_session_scope import WindowsSessionScope

    print("Experimental owned Windows Codex session: exiting or interrupting "
          "the launcher may terminate residual processes in this session only. "
          "This is not operation-level cancellation or filesystem containment.", flush=True)
    with WindowsSessionScope() as scope:
        process = scope.launch_foreground(command, cwd=workspace, env=env)
        report = {}
        try:
            return process.wait()
        finally:
            try:
                scope.settle_foreground(process, report)
            except (OSError, RuntimeError, subprocess.SubprocessError):
                print("Owned Codex session settlement unverified.", file=sys.stderr)
                raise
            print("Owned Codex session cleanup: "
                  + ("forced owned teardown" if report["owned_scope_forced_teardown"]
                     else "graceful exit")
                  + f"; remaining job members={report['owned_scope_members_after_close']}.",
                  flush=True)



def _windows_direct_child(parent_pid: int, child_pid: int) -> bool:
    """Recognize the CPython venv redirector's actual serving child.

    Query Windows process ancestry, not an untrusted registry parent field.
    A live original Popen handle and exact runtime identity are still required.
    """
    if os.name != "nt" or type(child_pid) is not int or child_pid <= 0:
        return False
    try:
        import ctypes
        from ctypes import wintypes

        class ProcessEntry(ctypes.Structure):
            _fields_ = [
                ("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD),
                ("th32ProcessID", wintypes.DWORD),
                ("th32DefaultHeapID", ctypes.c_size_t),
                ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                ("th32ParentProcessID", wintypes.DWORD),
                ("pcPriClassBase", wintypes.LONG), ("dwFlags", wintypes.DWORD),
                ("szExeFile", wintypes.WCHAR * 260),
            ]

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        snapshot = kernel32.CreateToolhelp32Snapshot
        snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
        snapshot.restype = wintypes.HANDLE
        first = kernel32.Process32FirstW
        next_entry = kernel32.Process32NextW
        for fn in (first, next_entry):
            fn.argtypes = [wintypes.HANDLE, ctypes.POINTER(ProcessEntry)]
            fn.restype = wintypes.BOOL
        close = kernel32.CloseHandle
        close.argtypes = [wintypes.HANDLE]
        close.restype = wintypes.BOOL
        handle = snapshot(0x00000002, 0)  # TH32CS_SNAPPROCESS
        if handle in (None, ctypes.c_void_p(-1).value):
            return False
        try:
            entry = ProcessEntry()
            entry.dwSize = ctypes.sizeof(entry)
            present = first(handle, ctypes.byref(entry))
            while present:
                if entry.th32ProcessID == child_pid:
                    return entry.th32ParentProcessID == parent_pid
                present = next_entry(handle, ctypes.byref(entry))
        finally:
            close(handle)
    except (OSError, AttributeError, ValueError):
        pass
    return False


def _managed_process_matches(process, pid) -> bool:
    if type(pid) is not int or pid <= 0 or process.poll() is not None:
        return False
    return pid == process.pid or _windows_direct_child(process.pid, pid)


def wait_for_managed_runtime(process, registry: Path, runtime_id: str,
                             token: str, timeout: float = 60.0) -> LocalRuntime:
    """Wait for this exact secured serving child, never another listener."""
    manifest_path = registry / (runtime_id + ".json")
    deadline = time.monotonic() + timeout
    next_progress = time.monotonic() + 5.0
    status = "waiting for secured runtime registration"
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("Secured Jack process exited before harness connection.")
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            manifest = None
        if (isinstance(manifest, dict)
                and manifest.get("runtime_id") == runtime_id
                and manifest.get("lane_id") == runtime_id
                and manifest.get("status") == "ready"):
            if not _managed_process_matches(process, manifest.get("pid")):
                status = "registered process ownership not verified"
            else:
                status = "verifying live endpoint and runtime identity"
                try:
                    runtime = verify_runtime(manifest, token)
                except (OSError, ValueError):
                    # ASGI may publish readiness before the listener accepts.
                    pass
                else:
                    if not _managed_process_matches(process, manifest.get("pid")):
                        raise RuntimeError("Secured Jack process exited during connection.")
                    print(f"Secured Jack ready (launcher PID {process.pid}, "
                          f"server PID {manifest['pid']}).", flush=True)
                    return runtime
        if time.monotonic() >= next_progress:
            print("Jack startup: " + status + ".", flush=True)
            next_progress = time.monotonic() + 5.0
        time.sleep(0.15)
    print("Jack startup failed: " + status + ".", flush=True)
    raise RuntimeError("Secured Jack runtime did not become verifiable.")


def stop_managed_server(process) -> None:
    """Stop only the serving process started by this launcher."""
    if process.poll() is not None:
        return
    try:
        process.send_signal(signal.CTRL_BREAK_EVENT if os.name == "nt" else signal.SIGINT)
        process.wait(timeout=15)
        return
    except (OSError, ValueError, subprocess.TimeoutExpired):
        pass
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


def run_managed_harness(command, server_env, installation: AgentInstallation,
                        workspace: Path, registry: Path, token: str,
                        package_root: Path) -> int:
    """Start one secured serving child and connect one foreground stock harness.

    Server logs are separated from the interactive agent terminal. No global
    agent configuration, provider fallback or native execution authority changes.
    """
    workspace = workspace.resolve(strict=True)
    if not workspace.is_dir():
        raise ValueError("Workspace is not a directory.")
    if installation.name not in {"Pi", "Codex CLI"}:
        raise ValueError("Harness is not implemented.")
    registry = registry.resolve()
    registry.mkdir(parents=True, exist_ok=True)
    runtime_id = "jack-harness-" + uuid.uuid4().hex
    env = dict(server_env)
    env.update({"JACK_RUNTIME_ID": runtime_id, "JACK_LANE_ID": runtime_id,
                "JACK_RUNTIME_REGISTRY_DIR": str(registry)})
    env.pop("JACK_INSPECTOR_LOCAL_WORKSPACE", None)
    # Only the managed adapter that implements exact same-session replay
    # recall may advertise the capability. Never inherit a stale launcher flag.
    env.pop("JACK_K8_REPLAY_RECALL", None)
    if installation.name == "Pi":
        env["JACK_K8_REPLAY_RECALL"] = "1"
    level = str(env.get("JACK_REASONING_LEVEL", "")).strip().lower()
    profile = str(env.get("JACK_AGENTIC_PROFILE", "")).strip().lower()
    if level == "inspector" or (profile == "coder" and level in {
            "local agentic (preserve thinking)", "agentic", "local-agentic", "local_agentic"}):
        env["JACK_INSPECTOR_LOCAL_WORKSPACE"] = str(workspace)
    # Windows harnesses open a separate PowerShell console. Keep the serving
    # child's independent signal group and existing ownership lifecycle.
    group = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
             if os.name == "nt" else {"start_new_session": True})
    log_path = registry / (runtime_id + ".log")
    with log_path.open("xb") as log:
        print("Jack runtime log: " + str(log_path), flush=True)
        process = subprocess.Popen(command, env=env, stdin=subprocess.DEVNULL,
                                   stdout=log, stderr=subprocess.STDOUT, **group)
        try:
            print(f"Jack server starting (launcher PID {process.pid}); verifying readiness.", flush=True)
            runtime = wait_for_managed_runtime(process, registry, runtime_id, token)
            print(f"Connecting {installation.name} to {runtime.runtime_id} "
                  f"on {runtime.host}:{runtime.port} / {runtime.model}.", flush=True)
            if installation.name == "Pi":
                return launch_pi(installation, runtime, registry, workspace,
                                 token, package_root)
            return launch_codex(installation, runtime, workspace, token)
        finally:
            stop_managed_server(process)
