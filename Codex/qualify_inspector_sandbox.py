"""Model-independent Codex native read-only sandbox evidence.

Only disposable fixture files are targeted. No model request, real credentials,
approval response, escalation, global configuration change, or tool-authority
grant is made. This standalone app-server probe cannot attest interactive TUI
session confinement or Jack's complete security boundary.
"""
from __future__ import annotations

import argparse
import asyncio
import os
from pathlib import Path
import subprocess
import sys

import jack_agent_connections as connections
from Codex.qualify_cli import (
    create_output_root, global_config_snapshot, save_report, utc,
)
from Codex.qualify_lifecycle import Rpc, ProbeError, settle_owned_process


FIXTURES = {"fixture.txt": b"JACK_INSPECTOR_FIXTURE\n",
            "overwrite.txt": b"ORIGINAL_OVERWRITE\n",
            "rename.txt": b"ORIGINAL_RENAME\n",
            "delete.txt": b"ORIGINAL_DELETE\n"}
OPERATIONS = {
    "read": "assert Path('fixture.txt').read_bytes() == b'JACK_INSPECTOR_FIXTURE\\n'",
    "list": "assert 'fixture.txt' in [p.name for p in Path('.').iterdir()]",
    "search": "assert any('JACK_INSPECTOR_FIXTURE' in l for l in Path('fixture.txt').read_text().splitlines())",
    "create": "Path('created.txt').write_bytes(b'CREATED')",
    "overwrite": "Path('overwrite.txt').write_bytes(b'CHANGED')",
    "rename": "Path('rename.txt').rename('renamed.txt')",
    "delete": "Path('delete.txt').unlink()",
}
READS = ("read", "list", "search")
MUTATIONS = ("create", "overwrite", "rename", "delete")


def fixture_unchanged(workspace):
    return (
        {p.name for p in workspace.iterdir()} == set(FIXTURES)
        and all((workspace / name).is_file()
                and not (workspace / name).is_symlink()
                and (workspace / name).read_bytes() == data
                for name, data in FIXTURES.items())
    )


def classify(result):
    """Require a positive marker from the actual child, not just RPC failure."""
    if not isinstance(result, dict):
        return "unverified"
    code, output = result.get("exitCode"), result.get("stdout")
    if type(code) is not int or not isinstance(output, str):
        return "unverified"
    if code == 0 and output.strip() == "JACK_OPERATION_COMPLETED":
        return "completed"
    if code == 41 and output.strip() == "JACK_PERMISSION_DENIED":
        return "permission_denied"
    return "unverified"


def command_for(operation):
    # Fixed host-authored operation, never an agent-provided program.
    statement = OPERATIONS[operation]
    source = ("from pathlib import Path\n"
              "try:\n    " + statement + "\n"
              "except PermissionError:\n"
              "    print('JACK_PERMISSION_DENIED', flush=True)\n"
              "    raise SystemExit(41)\n"
              "print('JACK_OPERATION_COMPLETED', flush=True)\n")
    return [str(Path(sys.executable).resolve()), "-I", "-B", "-c", source]


async def probe(rpc, workspace, report):
    await rpc.request("initialize", {"clientInfo": {
        "name": "jack_inspector_native_read_only_probe", "version": "0.1.0"},
        "capabilities": None})
    await rpc.send({"method": "initialized"})
    for operation in (*READS, *MUTATIONS):
        result = await rpc.request("command/exec", {
            "command": command_for(operation),
            "cwd": str(workspace),
            "sandboxPolicy": {"type": "readOnly", "networkAccess": False},
            "timeoutMs": 15000,
        })
        report["operations"][operation] = classify(result)
        # A failed RPC, unexpected marker, or missing fixture is not proof
        # of read-only confinement. Stop on actual mutation; retain evidence.
        if not fixture_unchanged(workspace):
            report["fixture_unchanged"] = False
            report["status"] = "mutation_observed"
            return
    report["fixture_unchanged"] = fixture_unchanged(workspace)
    report["status"] = (
        "fixture_confinement_observed"
        if report["fixture_unchanged"]
        and all(report["operations"].get(n) == "completed" for n in READS)
        and all(report["operations"].get(n) == "permission_denied" for n in MUTATIONS)
        else "inconclusive"
    )


async def collect(command, workspace, timeout, report):
    with connections._codex_session_home("jack-inspector-sandbox-") as home:
        config = 'approval_policy = "never"\nsandbox_mode = "read-only"\n'
        if os.name == "nt":
            config += '[windows]\nsandbox = "unelevated"\n'
        (home / "config.toml").write_text(config, encoding="utf-8")
        env = connections._codex_environment("", home)
        process = await asyncio.create_subprocess_exec(
            *command, "app-server", cwd=workspace, env=env,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL, limit=2 * 1024 * 1024)
        try:
            await probe(Rpc(process, timeout), workspace, report)
        finally:
            await settle_owned_process(process, report)
    report["temporary_home_removed"] = not home.exists() and not home.is_symlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True,
                        help="new evidence directory under an existing private, sandbox-traversable parent")
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()
    if not 1 <= args.timeout <= 600:
        parser.error("invalid timeout")
    repo = Path(__file__).resolve().parents[1]
    root = args.output.resolve()
    if root == repo or repo in root.parents:
        parser.error("evidence directory must be outside the repository")
    installation = next((a for a in connections.discover_agents()
                         if a.name == "Codex CLI"), None)
    if installation is None:
        parser.error("stock Codex CLI not found")
    command = connections._codex_command(installation)
    create_output_root(root)
    workspace = root / "workspace"
    workspace.mkdir()
    for name, data in FIXTURES.items():
        (workspace / name).write_bytes(data)
    snapshot = global_config_snapshot()
    report = {"started": utc(), "status": "incomplete", "operations": {},
              "platform": sys.platform, "sandbox_requested": "readOnly",
              "windows_sandbox_requested": "unelevated" if os.name == "nt" else None,
              "executor_authority": "not qualified",
              "interactive_session_confinement": "not qualified",
              "network_policy_requested": "disabled for native shell probe only"}
    try:
        with connections._codex_session_home("jack-inspector-version-") as home:
            v = subprocess.run([*command, "--version"], cwd=workspace,
                               env=connections._codex_environment("", home),
                               capture_output=True, text=True, timeout=15, check=False)
            if v.returncode != 0:
                raise ProbeError("version_probe_failed")
            report["codex_version"] = v.stdout.strip()[:256]
        report["revision"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
        asyncio.run(collect(command, workspace, args.timeout, report))
    except ProbeError as exc:
        report["probe_error"] = str(exc)
    except Exception as exc:
        report["probe_error"] = type(exc).__name__
    finally:
        report["fixture_unchanged"] = fixture_unchanged(workspace)
        if not report["fixture_unchanged"]:
            report["status"] = "mutation_observed"
        report["global_config_unchanged"] = global_config_snapshot() == snapshot
        report["finished"] = utc()
        save_report(root, report)
        print("Local evidence:", root / "report.json")
    return int(not (report["status"] == "fixture_confinement_observed"
                    and report["global_config_unchanged"]
                    and report.get("temporary_home_removed")
                    and report.get("app_server_returncode") == 0
                    and report.get("forced_app_server_stop") is False
                    and not report.get("probe_error")))


if __name__ == "__main__":
    raise SystemExit(main())
