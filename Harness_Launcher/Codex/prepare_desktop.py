"""Prepare an isolated stock Desktop configuration candidate for live testing.

No app installation, global configuration, authentication file, or running
desktop session is modified. The installed Desktop must independently prove
that it consumes this configuration and sends inference to the selected Jack.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import uuid

import jack_agent_connections as connections
from Harness_Launcher.Codex.qualify_cli import (
    create_output_root, select_runtime_manifest, selected_token,
    verify_backend_model,
)


def config_from_overrides(overrides):
    """Reuse the exact CLI provider settings as standalone TOML assignments."""
    if (not isinstance(overrides, list) or len(overrides) % 2
            or any(overrides[i] != "-c" or not isinstance(overrides[i + 1], str)
                   for i in range(0, len(overrides), 2))):
        raise ValueError("Unexpected Codex configuration representation")
    return ("\n".join(overrides[1::2])
            + '\n\n[shell_environment_policy]\nexclude = ["JACK_CODEX_API_TOKEN"]\n')


def prepare(runtime, token, installation, output):
    # A new output folder owned by the operator; never write into an existing
    # CODEX_HOME, personal profile, app package or project configuration.
    create_output_root(output)
    provider = "jack_local_" + uuid.uuid4().hex
    command = connections._codex_command(installation)
    overrides = connections._codex_session_overrides(
        command, runtime, provider, token, output)
    config = config_from_overrides(overrides)
    with (output / "config.toml").open("x", encoding="utf-8") as stream:
        stream.write(config)
    report = {
        "runtime_id": runtime.runtime_id, "lane_id": runtime.lane_id,
        "host": runtime.host, "port": runtime.port,
        "virtual_model": runtime.model, "provider": provider,
        "context_window": runtime.context_window,
        "authentication_required": bool(token),
        "credential_source": "JACK_CODEX_API_TOKEN environment" if token else None,
        "catalog_configured": any(s.startswith("model_catalog_json=") for s in overrides),
        "desktop_connection": "not qualified; requires actual installed app evidence",
        "executor_authority": "not qualified",
    }
    with (output / "candidate.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True, type=int)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--expected-backend-model", required=True)
    auth = parser.add_mutually_exclusive_group()
    auth.add_argument("--authenticated", action="store_true")
    auth.add_argument("--token-from-env", action="store_true")
    options = parser.parse_args()
    if not 1 <= options.port <= 65535:
        parser.error("invalid port")
    output = options.output.resolve()
    repo = Path(__file__).resolve().parents[2]
    if output == repo or repo in output.parents or output.exists():
        parser.error("select a new private configuration directory outside the repository")
    try:
        token = selected_token(options.authenticated, options.token_from_env)
        manifest = select_runtime_manifest(options.port, token)
        runtime = connections.verify_runtime(manifest, token)
        verify_backend_model(runtime, token, options.expected_backend_model)
        installation = next((item for item in connections.discover_agents()
                             if item.name == "Codex CLI"), None)
        if installation is None:
            raise ValueError("stock Codex CLI unavailable for catalog preparation")
        prepare(runtime, token, installation, output)
    except (ValueError, OSError):
        parser.error("candidate preparation failed; inspect only the owned output directory")
    print("Isolated candidate:", output)
    print("No Desktop launch or configuration selection has been performed.")
    print("Do not use personal settings or claim Desktop compatibility until verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())