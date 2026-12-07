"""One operator-driven Ling campaign, using the existing Codex evidence runners.

Antigravity runs this on the test host. No production settings are changed.
A collected report is not a security qualification or proof of execution.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys

import jack_agent_connections as connections
from Harness_Launcher.Codex.qualify_cli import (
    create_output_root, global_config_snapshot, runtime_binding, save_report,
    select_runtime_manifest, selected_token, utc, verify_backend_model,
)

LING = "ling-3.0-tiny"


def run_phase(module, root, port, timeout, token, extra=()):
    # The selected token is passed only through the existing runner's private
    # environment option. Do not persist argv, the environment or raw errors.
    env = dict(os.environ)
    env.pop("JACK_CODEX_QUAL_TOKEN", None)
    args = [sys.executable, "-m", module, "--port", str(port),
            "--expected-backend-model", LING, "--output", str(root),
            "--timeout", str(timeout), *extra]
    if token:
        env["JACK_CODEX_QUAL_TOKEN"] = token
        args.append("--token-from-env")
    result = subprocess.run(args, env=env, stdin=subprocess.DEVNULL,
                            check=False)
    try:
        evidence = json.loads((root / "report.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        evidence = {}
    runtime = evidence.get("runtime")
    if not isinstance(runtime, dict):
        runtime = evidence
    return {
        "directory": root.name, "exit_code": result.returncode,
        "status": evidence.get("status", "missing_report"),
        "revision": evidence.get("revision"),
        "runtime_id": runtime.get("runtime_id"),
        "lane_id": runtime.get("lane_id"),
        "global_config_unchanged": evidence.get("global_config_unchanged"),
        "fixture_process_observed": evidence.get("fixture_process_observed"),
        "fixture_process_alive_after_interrupt": evidence.get(
            "fixture_process_alive_after_interrupt"),
        "followup_marker_observed": evidence.get("followup_marker_observed"),
        "interrupted_turn_status": evidence.get("interrupted_turn_status"),
        "native_process_settlement": evidence.get("native_process_settlement"),
    }


def phase_complete(row, revision, runtime):
    return (row["exit_code"] == 0
            and row["status"] == "observations_collected"
            and row["revision"] == revision
            and row["runtime_id"] == runtime.runtime_id
            and row["lane_id"] == runtime.lane_id
            and row["global_config_unchanged"] is True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True, type=int)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--timeout", type=int, default=240)
    auth = parser.add_mutually_exclusive_group()
    auth.add_argument("--authenticated", action="store_true")
    auth.add_argument("--token-from-env", action="store_true")
    options = parser.parse_args()
    if not 1 <= options.port <= 65535 or not 1 <= options.timeout <= 3600:
        parser.error("invalid port or timeout")
    try:
        import psutil  # noqa: F401; required only for native process evidence
    except ImportError:
        parser.error("install psutil in the test environment before starting")
    repo = Path(__file__).resolve().parents[2]
    root = options.output.resolve()
    if root == repo or repo in root.parents:
        parser.error("evidence directory must be outside the repository")
    if subprocess.check_output(["git", "status", "--porcelain",
                                "--untracked-files=no"], cwd=repo, text=True).strip():
        parser.error("use a clean checkout")
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    try:
        token = selected_token(options.authenticated, options.token_from_env)
        manifest = select_runtime_manifest(options.port, token)
        runtime = connections.verify_runtime(manifest, token)
        verify_backend_model(runtime, token, LING)
        backend = manifest.get("backend")
        limit = backend.get("max_concurrent_requests") if isinstance(backend, dict) else None
        if type(limit) is not int or limit < 6:
            raise ValueError("six request slots required")
    except (ValueError, OSError):
        parser.error("selected Ling runtime, authentication or concurrency not verified")

    create_output_root(root)
    snapshot = global_config_snapshot()
    report = {"revision": revision, "runtime_id": runtime.runtime_id,
              "lane_id": runtime.lane_id, "backend_model": LING,
              "started": utc(), "status": "incomplete", "phases": [],
              "executor_authority": "not qualified",
              "acceptance": "requires Antigravity and Jack-side evidence"}
    save_report(root, report)

    def check_runtime():
        current = connections.verify_runtime(manifest, token)
        if runtime_binding(current) != runtime_binding(runtime):
            raise RuntimeError("runtime binding changed")
        verify_backend_model(current, token, LING)

    def collect(name, module, extra=()):
        return run_phase(module, root / name, options.port,
                         options.timeout, token, extra)

    def record(rows):
        report["phases"].extend(rows)
        save_report(root, report)
        return all(phase_complete(row, revision, runtime) for row in rows)

    try:
        # One server, no overlapping waves. The established CLI runner
        # includes the native tool wave and three sustained inference rounds.
        check_runtime()
        if not record([collect("cli-six", "Harness_Launcher.Codex.qualify_cli",
                               ("--concurrency", "6", "--sustained-rounds", "3"))]):
            report["status"] = "cli_incomplete_inspect_before_continuing"
            return 1
        for name, extra in (("inference-cancel", ()),
                            ("native-process-cancel", ("--native-process",))):
            check_runtime()
            # Each existing runner owns and settles its own app-server.
            # Do not retry automatically after timeout, unexpected effects,
            # incomplete evidence or suspected residual children.
            with ThreadPoolExecutor(max_workers=6) as pool:
                futures = [pool.submit(collect, f"{name}-{i+1}",
                                       "Harness_Launcher.Codex.qualify_lifecycle", extra)
                           for i in range(6)]
                rows = [future.result() for future in futures]
            if not record(rows):
                report["status"] = name + "_incomplete_inspect_before_continuing"
                return 1
        check_runtime()
        report["runtime_identity_stable_at_end"] = True
        report["status"] = "observations_collected"
    except (OSError, ValueError, RuntimeError) as exc:
        report["status"] = "campaign_incomplete"
        report["error_type"] = type(exc).__name__
        return 1
    finally:
        report["finished"] = utc()
        report["global_config_unchanged"] = global_config_snapshot() == snapshot
        save_report(root, report)
        print("Campaign evidence:", root / "report.json")
    return int(not report["global_config_unchanged"])


if __name__ == "__main__":
    raise SystemExit(main())