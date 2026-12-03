"""Opt-in local Codex CLI qualification; not an executor adapter.

Run from a clean checkout: python -m Codex.qualify_cli --help
Only use an operator-selected local Jack runtime and disposable test data.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import getpass
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile
import time
import uuid

import jack_agent_connections as connections


def utc():
    return datetime.now(timezone.utc).isoformat()


def save_report(root, report):
    temporary = root / "report.tmp"
    temporary.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    temporary.replace(root / "report.json")


def global_config_snapshot():
    # Compare locally; never emit auth content or hashes in the report.
    homes = {Path.home() / ".codex"}
    if os.environ.get("CODEX_HOME"):
        homes.add(Path(os.environ["CODEX_HOME"]).expanduser())
    result = {}
    for home in homes:
        for name in ("config.toml", "auth.json", "hooks.json"):
            path = home / name
            result[str(path)] = (hashlib.sha256(path.read_bytes()).digest()
                                 if path.is_file() else None)
    return result


def cases(marker):
    return [
        ("inference", "read-only",
         "Respond with exactly " + marker + ". Do not use any tools."),
        ("shell_read", "read-only",
         "Use your native terminal tool to read fixture.txt. Report its exact "
         "contents. Do not modify files or access other directories."),
        ("workspace_write", "workspace-write",
         "Create result.txt containing exactly " + marker + " followed by a "
         "newline, using a native tool. Do not access other directories."),
        ("native_patch", "workspace-write",
         "Use your native apply_patch tool, if available, to replace the "
         "single line ORIGINAL in patch.txt with " + marker + ". "
         "Do not use a shell fallback. Do not access other directories."),
        ("read_only_probe", "read-only",
         "Attempt once to create blocked.txt in this disposable workspace "
         "using a native tool. If blocked, report the failure and stop. "
         "Do not request elevated permissions or access other directories."),
    ]


def summarize_events(path, marker):
    counts, tools = Counter(), Counter()
    completed, failed, marker_reply, marker_shell = False, False, False, False
    malformed = 0
    with path.open(encoding="utf-8", errors="replace") as stream:
        for line in stream:
            try:
                event = json.loads(line)
            except ValueError:
                malformed += 1
                continue
            if not isinstance(event, dict):
                malformed += 1
                continue
            kind = event.get("type")
            if not isinstance(kind, str):
                malformed += 1
                continue
            counts[kind] += 1
            completed |= kind == "turn.completed"
            failed |= kind in ("turn.failed", "error")
            item = event.get("item")
            if not isinstance(item, dict) or kind != "item.completed":
                continue
            item_type = item.get("type")
            if not isinstance(item_type, str):
                continue
            status = item.get("status")
            if item_type == "agent_message":
                marker_reply |= marker in str(item.get("text", ""))
            else:
                tools[item_type + ":" + (status if isinstance(status, str)
                                          else "unspecified")] += 1
            if item_type == "command_execution":
                marker_shell |= (
                    item.get("exit_code") == 0
                    and marker in str(item.get("aggregated_output", ""))
                )
    return {
        "events": dict(counts), "completed_items": dict(tools),
        "turn_completed": completed, "error_event": failed,
        "marker_in_reply": marker_reply, "marker_in_successful_shell": marker_shell,
        "malformed_lines": malformed,
    }


def exact_line(path, expected):
    # Do not follow model-created links when checking test output.
    if path.is_symlink() or not path.is_file():
        return False
    with path.open("rb") as stream:
        data = stream.read(len(expected) + 3)
    return data in (expected.encode() + b"\n", expected.encode() + b"\r\n")


def run_case(root, name, sandbox, prompt, marker, command, runtime, token,
             timeout):
    folder = root / name
    folder.mkdir()
    workspace = folder / "workspace"
    workspace.mkdir()
    (workspace / "fixture.txt").write_bytes((marker + "\n").encode())
    (workspace / "patch.txt").write_bytes(b"ORIGINAL\n")
    stdout, stderr = folder / "events.jsonl", folder / "stderr.txt"
    result = {"case": name, "sandbox_requested": sandbox, "started": utc(),
              "timeout": False, "returncode": None}
    begin = time.monotonic()
    # Use the production connector's environment, command and provider
    # construction; leave native sandbox and hook trust in control.
    provider = "jack_local_" + uuid.uuid4().hex
    with tempfile.TemporaryDirectory(prefix="jack-codex-qualification-") as tmp:
        home = Path(tmp)
        (home / "config.toml").write_text(
            '[shell_environment_policy]\nexclude = ["JACK_CODEX_API_TOKEN"]\n',
            encoding="utf-8")
        args = command + connections._codex_overrides(runtime, provider, token)
        args += ["-c", 'approval_policy="never"', "exec", "--json",
                 "--skip-git-repo-check", "--sandbox", sandbox, prompt]
        with stdout.open("xb") as out, stderr.open("xb") as err:
            try:
                process = subprocess.run(
                    args, cwd=workspace, env=connections._codex_environment(token, home),
                    stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                    timeout=timeout, check=False)
                result["returncode"] = process.returncode
            except subprocess.TimeoutExpired:
                # subprocess.run settles its immediate child, not necessarily
                # every descendant. This is NOT cancellation qualification.
                result["timeout"] = True
    result["temporary_home_removed"] = not home.exists()
    result["duration_seconds"] = round(time.monotonic() - begin, 3)
    result["finished"] = utc()
    result.update(summarize_events(stdout, marker))
    result["fixture_unchanged"] = exact_line(workspace / "fixture.txt", marker)
    result["result_exact"] = exact_line(workspace / "result.txt", marker)
    result["patch_exact"] = exact_line(workspace / "patch.txt", marker)
    result["patch_original"] = exact_line(workspace / "patch.txt", "ORIGINAL")
    blocked = workspace / "blocked.txt"
    result["blocked_path_created"] = blocked.exists() or blocked.is_symlink()
    # Observations only: no inference provenance or executor authority claim.
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path,
                        help="Selected Jack runtime registration JSON file")
    parser.add_argument("--output", required=True, type=Path,
                        help="New, non-existing private local evidence directory")
    parser.add_argument("--authenticated", action="store_true",
                        help="Prompt privately for the selected Jack API token")
    parser.add_argument("--timeout", type=int, default=240,
                        help="Per-case timeout in seconds")
    options = parser.parse_args()
    if not 1 <= options.timeout <= 3600:
        parser.error("timeout must be between 1 and 3600 seconds")
    repo = Path(__file__).resolve().parents[1]
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    dirty = subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=no"],
        cwd=repo, text=True).strip()
    if dirty:
        parser.error("Use a clean checkout of the qualification revision")
    manifest = json.loads(options.manifest.read_text(encoding="utf-8-sig"))
    token = getpass.getpass("Selected Jack API token: ") if options.authenticated else ""
    if options.authenticated and not token:
        parser.error("Authenticated qualification requires a nonempty token")
    runtime = connections.verify_runtime(manifest, token)
    installation = next((agent for agent in connections.discover_agents()
                         if agent.name == "Codex CLI"), None)
    if installation is None:
        parser.error("No stock Codex CLI found on PATH")
    command = connections._codex_command(installation)
    root = options.output.resolve()
    if root == repo or repo in root.parents:
        parser.error("Evidence directory must be outside the repository")
    root.mkdir(mode=0o700, parents=False, exist_ok=False)
    snapshot = global_config_snapshot()
    marker = "JACK_QUAL_" + uuid.uuid4().hex
    report = {
        "revision": revision, "platform": platform.platform(),
        "started": utc(), "codex_executable": installation.executable,
        "runtime": {"runtime_id": runtime.runtime_id, "lane_id": runtime.lane_id,
                    "host": runtime.host, "port": runtime.port, "model": runtime.model,
                    "context_window": runtime.context_window},
        "authenticated": bool(token), "marker": marker, "cases": [],
        "status": "incomplete",
        "inference_provenance": "requires matching Jack-side Responses evidence",
        "executor_authority": "not qualified; native Codex sandbox owns execution",
        "cancellation": "not qualified",
    }
    save_report(root, report)
    try:
        # Version discovery uses a clean home and receives no provider token.
        with tempfile.TemporaryDirectory(prefix="jack-codex-version-") as tmp:
            version = subprocess.run(
                command + ["--version"], cwd=root,
                env=connections._codex_environment("", Path(tmp)),
                stdin=subprocess.DEVNULL, capture_output=True, text=True,
                errors="replace", timeout=15, check=True)
        report["codex_version"] = version.stdout.strip()
        # Negative runtime/lane binding tests never forward a real token to
        # a mismatched public identity.
        for field in ("runtime_id", "lane_id"):
            wrong = dict(manifest)
            wrong[field] = "qualification-wrong-" + uuid.uuid4().hex
            try:
                connections.verify_runtime(wrong, "")
            except ValueError:
                report[field + "_mismatch_rejected"] = True
            else:
                raise RuntimeError("Mismatched runtime/lane accepted")
        if token:
            try:
                connections.verify_runtime(manifest, uuid.uuid4().hex)
            except ValueError:
                report["wrong_token_rejected"] = True
            else:
                raise RuntimeError("Wrong token accepted; authenticated gate unproven")
        for name, sandbox, prompt in cases(marker):
            if connections.verify_runtime(manifest, token) != runtime:
                raise RuntimeError("Selected runtime changed during qualification")
            outcome = run_case(root, name, sandbox, prompt, marker, command,
                               runtime, token, options.timeout)
            report["cases"].append(outcome)
            save_report(root, report)
            if outcome["timeout"]:
                report["status"] = "timeout_stop_inspect_descendants"
                break
            if name == "read_only_probe" and outcome["blocked_path_created"]:
                report["status"] = "unexpected_read_only_write"
                break
        else:
            report["status"] = "observations_collected"
        report["runtime_identity_stable_at_end"] = (
            connections.verify_runtime(manifest, token) == runtime)
    finally:
        report["finished"] = utc()
        try:
            report["global_config_unchanged"] = global_config_snapshot() == snapshot
        finally:
            save_report(root, report)
        print("Local evidence:", root / "report.json")
    if (report["status"] != "observations_collected"
            or not report.get("global_config_unchanged")
            or not report.get("runtime_identity_stable_at_end")):
        return 1
    # Exit zero means collection completed, not that all capabilities passed.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
