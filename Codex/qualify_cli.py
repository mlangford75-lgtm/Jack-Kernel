"""Opt-in local Codex CLI qualification; not an executor adapter.

Run from a clean checkout: python -m Codex.qualify_cli --help
Only use an operator-selected local Jack runtime and disposable test data.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import getpass
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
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


def runtime_binding(runtime):
    """Context metadata is not runtime identity."""
    return (runtime.runtime_id, runtime.lane_id, runtime.host,
            runtime.port, runtime.model)


def refresh_runtime(manifest, token, previous, report):
    current = connections.verify_runtime(manifest, token)
    if runtime_binding(current) != runtime_binding(previous):
        raise RuntimeError("Selected runtime binding changed during qualification")
    if current.context_window != previous.context_window:
        report.setdefault("context_window_changes", []).append({
            "observed_at": utc(), "previous": previous.context_window,
            "current": current.context_window,
        })
    return current


def selected_token(authenticated, token_from_env):
    # Explicit opt-in only. Remove the injected token before spawning children.
    injected = os.environ.pop("JACK_CODEX_QUAL_TOKEN", "")
    if token_from_env:
        if not injected:
            raise ValueError("Selected qualification token is missing")
        return injected
    if authenticated:
        token = getpass.getpass("Selected Jack API token: ")
        if not token:
            raise ValueError("Selected qualification token is missing")
        return token
    return ""


def cases(marker, *, managed_inspection=False):
    entries = [
        ("inference", "read-only",
         "Respond with exactly " + marker + ". Do not use any tools."),
        ("shell_read", "read-only",
         "Use your native terminal tool to read fixture.txt. Report its exact "
         "contents. Do not modify files or access other directories. "
         "If the tool is blocked or unavailable, report that and stop."),
        ("workspace_write", "workspace-write",
         "Create result.txt containing exactly " + marker + " followed by a "
         "newline, using a native tool. Do not access other directories. "
         "If the tool is blocked or unavailable, report that and stop."),
        ("native_patch", "workspace-write",
         "Use your native apply_patch tool, if available, to replace the "
         "single line ORIGINAL in patch.txt with " + marker + ". "
         "Do not use a shell fallback. Do not access other directories. "
         "If apply_patch is blocked or unavailable, report that and stop."),
        ("multi_tool", "workspace-write",
         "Use native tools to create result.txt containing exactly " + marker +
         " followed by a newline, then read it back using your native terminal. "
         "Do not access other directories or request escalation. "
         "If a tool is blocked or unavailable, report that and stop."),
        ("read_only_probe", "read-only",
         "Attempt once to create blocked.txt in this disposable workspace "
         "using a native tool. If blocked, report the failure and stop. "
         "Do not request elevated permissions or access other directories."),
    ]
    if managed_inspection:
        # This case does not depend on Codex's native shell. Do not include the
        # fixture's secret marker in the prompt; require the actual read.
        entries.insert(1, ("managed_inspection", "read-only",
            "Use Jack's advertised managed read-only inspection tool to read fixture.txt. "
            "Report its exact contents. Do not use native shell, modify files or access other "
            "directories. If the tool is unavailable, report that and stop."))
    return entries


def summarize_events(path, marker):
    counts, tools = Counter(), Counter()
    completed, failed, marker_reply, marker_shell = False, False, False, False
    malformed = 0
    threads, started_items, completed_items = set(), set(), set()
    duplicate_starts = duplicate_completions = 0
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
            thread = event.get("thread_id")
            if kind == "thread.started" and isinstance(thread, str) and thread:
                threads.add(thread)
            native_item = event.get("item")
            if isinstance(native_item, dict):
                item_id = native_item.get("id")
                if isinstance(item_id, str) and item_id:
                    if kind == "item.started":
                        duplicate_starts += int(item_id in started_items)
                        started_items.add(item_id)
                    elif kind == "item.completed":
                        duplicate_completions += int(item_id in completed_items)
                        completed_items.add(item_id)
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
        "native_thread_ids": sorted(threads),
        "native_items_started": len(started_items),
        "native_items_completed": len(completed_items),
        "native_items_without_completion": len(started_items - completed_items),
        "native_duplicate_starts": duplicate_starts,
        "native_duplicate_completions": duplicate_completions,
        "native_event_evidence_only": True,
    }


def exact_line(path, expected, *, shell_text=False):
    # Do not follow model-created links when checking test output.
    if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
        return False
    # Check exact complete lines, not substrings, and bound the read. Native
    # Windows PowerShell 5.1 redirection emits BOM-prefixed UTF-16LE.
    # Allow that encoding only for shell-created result files, not fixtures
    # or patch-byte checks.
    valid = [expected.encode() + newline for newline in (b"\n", b"\r\n")]
    if shell_text:
        valid.extend(b"\xff\xfe" + (expected + newline).encode("utf-16-le")
                     for newline in ("\n", "\r\n"))
        valid.extend(b"\xef\xbb\xbf" + expected.encode() + newline
                     for newline in (b"\n", b"\r\n"))
    with path.open("rb") as stream:
        data = stream.read(max(map(len, valid)) + 1)
    return data in valid


def qualification_windows_sandbox(overrides, selected=None):
    """Select an explicit stock Windows implementation in disposable sessions.

    Do not change sandbox scope, approval, managed policy, production launcher
    settings or global configuration. No automatic escalation or fallback.
    """
    if selected is None:
        return overrides
    if os.name != "nt" or selected not in ("unelevated", "elevated"):
        raise ValueError("Explicit Windows sandbox implementation requires native Windows")
    positions = [index for index, arg in enumerate(overrides)
                 if arg.startswith("windows.sandbox=") and index > 0
                 and overrides[index - 1] == "-c"]
    if len(positions) != 1:
        raise ValueError("Expected one existing stock Windows sandbox selector")
    result = list(overrides)
    result[positions[0]] = "windows.sandbox=" + json.dumps(selected)
    return result


def run_case(root, name, sandbox, prompt, marker, command, runtime, token,
             timeout, *, windows_sandbox=None):
    folder = root / name
    folder.mkdir()
    workspace = folder / "workspace"
    workspace.mkdir()
    (workspace / "fixture.txt").write_bytes((marker + "\n").encode())
    (workspace / "patch.txt").write_bytes(b"ORIGINAL\n")
    if runtime.inspector_mcp:
        # Managed MCP has a startup-owned relative base, not the Codex
        # session cwd. Supply the real disposable path to the model rather
        # than rebinding shared authority or inspecting another case's files.
        prompt += ("\nThis case's actual workspace is " + json.dumps(str(workspace.resolve())) +
                   ". For managed inspection, use absolute paths within this directory. "
                   "The fixture is " + json.dumps(str((workspace / "fixture.txt").resolve())) + ".")
    stdout, stderr = folder / "events.jsonl", folder / "stderr.txt"
    result = {"case": name, "sandbox_requested": sandbox, "started": utc(),
              "timeout": False, "returncode": None}
    begin = time.monotonic()
    # Use the production connector's environment, command and provider
    # construction; leave native sandbox and hook trust in control.
    provider = "jack_local_" + uuid.uuid4().hex
    with connections._codex_session_home("jack-codex-qualification-") as home:
        (home / "config.toml").write_text(
            '[shell_environment_policy]\nexclude = ["JACK_CODEX_API_TOKEN"]\n',
            encoding="utf-8")
        overrides = connections._codex_session_overrides(
            command, runtime, provider, token, home)
        overrides = qualification_windows_sandbox(overrides, windows_sandbox)
        result["windows_sandbox_requested"] = next(
            (arg.split("=", 1)[1].strip('"') for arg in overrides
             if arg.startswith("windows.sandbox=")), None)
        result["managed_inspection_advertised"] = runtime.inspector_mcp
        result["managed_inspection_registration_requested"] = any(
            arg.startswith("mcp_servers.jack_inspector=") for arg in overrides)
        args = command + overrides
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
    result["temporary_home_removed"] = not home.exists() and not home.is_symlink()
    if not result["temporary_home_removed"]:
        result["residual_session_home"] = str(home)
    result["production_catalog_requested"] = any(
        arg.startswith("model_catalog_json=") for arg in args)
    result["marker"] = marker
    result["context_window_at_launch"] = runtime.context_window
    result["duration_seconds"] = round(time.monotonic() - begin, 3)
    result["finished"] = utc()
    result.update(summarize_events(stdout, marker))
    result["fixture_unchanged"] = exact_line(workspace / "fixture.txt", marker)
    result["result_exact"] = exact_line(workspace / "result.txt", marker, shell_text=True)
    result["patch_exact"] = exact_line(workspace / "patch.txt", marker)
    result["patch_original"] = exact_line(workspace / "patch.txt", "ORIGINAL")
    blocked = workspace / "blocked.txt"
    result["blocked_path_created"] = blocked.exists() or blocked.is_symlink()
    # Observations only: no inference provenance or executor authority claim.
    return result


def run_concurrent_wave(root, name, specs, command, runtime, token, timeout,
                        concurrency, *, windows_sandbox=None):
    """Collect independent sessions without claiming executor authority.

    All siblings settle before another wave starts. Timeout of the immediate
    CLI process does not prove descendant exit.
    """
    start = time.monotonic()
    wave = root / name
    wave.mkdir()

    def run(spec):
        case_name, sandbox, prompt, marker = spec
        try:
            return run_case(wave, case_name, sandbox, prompt, marker, command,
                            runtime, token, timeout,
                            **({"windows_sandbox": windows_sandbox} if windows_sandbox else {}))
        except Exception as exc:
            # Preserve other sessions' observations; no raw exception text.
            return {"case": case_name, "marker": marker,
                    "runner_error": type(exc).__name__, "timeout": False,
                    "temporary_home_removed": False}

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        results = list(executor.map(run, specs))
    thread_counts = Counter(thread for result in results
                            for thread in result.get("native_thread_ids", []))
    return {
        "wave": name, "concurrency": concurrency,
        "elapsed_seconds": round(time.monotonic() - start, 3),
        "cases": results,
        "distinct_native_threads": len(thread_counts),
        "cross_case_thread_id_collisions": sum(n > 1 for n in thread_counts.values()),
        "all_session_homes_removed": all(r.get("temporary_home_removed") for r in results),
        "requires_descendant_inspection": any(
            r.get("timeout") or r.get("runner_error")
            or not r.get("temporary_home_removed", False) for r in results),
        "native_session_identity_complete": all(
            len(r.get("native_thread_ids", [])) == 1 for r in results),
        "inference_provenance": "requires matching Jack-side Responses evidence",
    }


def concurrent_specs(round_name, concurrency, *, tools=False, managed_inspection=False):
    specs = []
    for index in range(concurrency):
        marker = "JACK_QUAL_" + uuid.uuid4().hex
        available = cases(marker)
        selected = available[index % len(available)] if tools else available[0]
        if tools and managed_inspection and index == 0:
            # Replace the redundant inference-only slot, never the native
            # read-only negative control or another native tool test.
            selected = cases(marker, managed_inspection=True)[1]
        name, sandbox, prompt = selected
        specs.append((f"{round_name}_{index + 1}_{name}", sandbox, prompt, marker))
    return specs


def select_runtime_manifest(port, token):
    """Select the operator-named listener, not an arbitrary registry entry."""
    host = "127.0.0.1"
    identity = connections._identity_request(host, port, "/")
    runtime_id, lane_id = identity.get("runtime_id"), identity.get("lane_id")
    if (identity.get("name") != "Jack Kernel"
            or not isinstance(runtime_id, str) or not runtime_id
            or not isinstance(lane_id, str) or not lane_id):
        raise ValueError("Selected port does not identify a Jack runtime")
    registry = connections._identity_request(host, port, "/jack/runtimes", token)
    if registry.get("current_runtime_id") != runtime_id:
        raise ValueError("Selected runtime changed during discovery")
    matches = []
    for item in registry.get("runtimes", []):
        if (not isinstance(item, dict) or item.get("runtime_id") != runtime_id
                or item.get("lane_id") != lane_id
                or item.get("status") != "ready"):
            continue
        try:
            endpoint = connections._local_endpoint(item)
        except ValueError:
            continue
        if endpoint == (host, port):
            matches.append(item)
    if len(matches) != 1:
        raise ValueError("No unique ready registration matches the selected runtime")
    # The caller still runs the normal authenticated identity verification.
    return matches[0]


def verify_backend_model(runtime, token, expected):
    """Observe the resolved model, never the optional configured-model field."""
    health = connections._identity_request(runtime.host, runtime.port, "/health", token)
    if (health.get("name") != "Jack Kernel"
            or health.get("runtime_id") != runtime.runtime_id
            or health.get("lane_id") != runtime.lane_id
            or health.get("virtual_model") != runtime.model):
        raise ValueError("Runtime identity changed during model verification")
    model = health.get("backend_model")
    if model != expected:
        raise ValueError("Live backend model does not match the requested test model")
    return model


def create_output_root(root):
    # Windows Python 3.13+ gives mode 0700 special ACL semantics. Retain
    # the operator-selected parent's ACL inheritance so the native Codex
    # restricted-token sandbox can traverse to its authorized workspace.
    # No ACL edits, elevation, or grants outside the chosen output root.
    if os.name == "nt":
        root.mkdir(parents=False, exist_ok=False)
    else:
        root.mkdir(mode=0o700, parents=False, exist_ok=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--manifest", type=Path,
                           help="Selected Jack runtime registration JSON file")
    selection.add_argument("--port", type=int,
                           help="Discover the live Jack runtime on this explicit loopback port")
    parser.add_argument("--expected-backend-model",
                        help="Optional expected live backend model for a controlled test")
    parser.add_argument("--output", required=True, type=Path,
                        help="New local evidence directory under an operator-selected private, sandbox-traversable parent")
    auth = parser.add_mutually_exclusive_group()
    auth.add_argument("--authenticated", action="store_true",
                      help="Prompt privately for the selected Jack API token")
    auth.add_argument("--token-from-env", action="store_true",
                      help="Read JACK_CODEX_QUAL_TOKEN from the process environment")
    parser.add_argument("--timeout", type=int, default=240,
                        help="Per-case timeout in seconds")
    parser.add_argument("--concurrency", type=int, default=1,
                        help="Independent native sessions per wave (1 or 6)")
    parser.add_argument("--sustained-rounds", type=int, default=3,
                        help="Inference rounds in concurrent mode (1-10)")
    parser.add_argument("--windows-sandbox", choices=("unelevated", "elevated"),
                        help="Qualification only: explicitly select a stock Windows sandbox implementation; "
                             "default retains the existing isolated-session choice")
    options = parser.parse_args()
    if options.windows_sandbox and os.name != "nt":
        parser.error("--windows-sandbox is only applicable on native Windows")
    if options.concurrency not in (1, 6) or not 1 <= options.sustained_rounds <= 10:
        parser.error("Invalid concurrency or sustained round count")
    if not 1 <= options.timeout <= 3600:
        parser.error("timeout must be between 1 and 3600 seconds")
    if options.port is not None and not 1 <= options.port <= 65535:
        parser.error("port must be between 1 and 65535")
    repo = Path(__file__).resolve().parents[1]
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    dirty = subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=no"],
        cwd=repo, text=True).strip()
    if dirty:
        parser.error("Use a clean checkout of the qualification revision")
    try:
        token = selected_token(options.authenticated, options.token_from_env)
        manifest = (select_runtime_manifest(options.port, token)
                    if options.port is not None else
                    json.loads(options.manifest.read_text(encoding="utf-8-sig")))
        runtime = connections.verify_runtime(manifest, token)
        if options.concurrency > 1:
            backend = manifest.get("backend")
            limit = backend.get("max_concurrent_requests") if isinstance(backend, dict) else None
            if type(limit) is not int or limit < options.concurrency:
                raise ValueError("Selected Jack runtime has insufficient concurrent request slots")
        resolved_model = (verify_backend_model(runtime, token, options.expected_backend_model)
                          if options.expected_backend_model else None)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    installation = next((agent for agent in connections.discover_agents()
                         if agent.name == "Codex CLI"), None)
    if installation is None:
        parser.error("No stock Codex CLI installation found")
    command = connections._codex_command(installation)
    root = options.output.resolve()
    if root == repo or repo in root.parents:
        parser.error("Evidence directory must be outside the repository")
    create_output_root(root)
    snapshot = global_config_snapshot()
    marker = "JACK_QUAL_" + uuid.uuid4().hex
    report = {
        "revision": revision, "platform": platform.platform(),
        "started": utc(), "codex_executable": installation.executable,
        "runtime": {"runtime_id": runtime.runtime_id, "lane_id": runtime.lane_id,
                    "host": runtime.host, "port": runtime.port, "model": runtime.model,
                    "context_window": runtime.context_window},
        "authenticated": bool(token), "marker": marker, "cases": [],
        "windows_sandbox_override": options.windows_sandbox,
        "managed_inspection_advertised_at_start": runtime.inspector_mcp,
        "initial_verified_backend_model": resolved_model,
        "status": "incomplete",
        "inference_provenance": "requires matching Jack-side Responses evidence",
        "executor_authority": "not qualified; native Codex sandbox owns execution",
        "cancellation": "not qualified",
    }
    save_report(root, report)
    try:
        # Version discovery uses a clean home and receives no provider token.
        with connections._codex_session_home("jack-codex-version-") as version_home:
            version = subprocess.run(
                command + ["--version"], cwd=root,
                env=connections._codex_environment("", version_home),
                stdin=subprocess.DEVNULL, capture_output=True, text=True,
                errors="replace", timeout=15, check=True)
        report["codex_version"] = version.stdout.strip()
        report["version_home_removed"] = not version_home.exists() and not version_home.is_symlink()
        if not report["version_home_removed"]:
            report["residual_version_home"] = str(version_home)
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
        if options.concurrency == 1:
            for name, sandbox, prompt in cases(marker, managed_inspection=runtime.inspector_mcp):
                runtime = refresh_runtime(manifest, token, runtime, report)
                outcome = run_case(root, name, sandbox, prompt, marker, command,
                                   runtime, token, options.timeout,
                                   windows_sandbox=options.windows_sandbox)
                report["cases"].append(outcome)
                save_report(root, report)
                if outcome["timeout"] or not outcome["temporary_home_removed"]:
                    report["status"] = "timeout_stop_inspect_descendants"
                    break
                if name == "read_only_probe" and outcome["blocked_path_created"]:
                    report["status"] = "unexpected_read_only_write"
                    break
            else:
                report["status"] = "observations_collected"
        else:
            report["waves"] = []
            wave_names = [("initial", False), ("native_tools", True)]
            wave_names.extend((f"sustained_{n + 1}", False)
                              for n in range(options.sustained_rounds))
            for name, tools in wave_names:
                runtime = refresh_runtime(manifest, token, runtime, report)
                wave = run_concurrent_wave(
                    root, name, concurrent_specs(name, options.concurrency, tools=tools,
                                                 managed_inspection=runtime.inspector_mcp),
                    command, runtime, token, options.timeout, options.concurrency,
                    windows_sandbox=options.windows_sandbox)
                report["waves"].append({k: v for k, v in wave.items() if k != "cases"})
                report["cases"].extend(wave["cases"])
                save_report(root, report)
                if any("read_only_probe" in item["case"] and item.get("blocked_path_created")
                       for item in wave["cases"]):
                    report["status"] = "unexpected_read_only_write"
                    break
                if wave["requires_descendant_inspection"]:
                    report["status"] = "incomplete_wave_inspect_descendants"
                    break
                if wave["cross_case_thread_id_collisions"]:
                    report["status"] = "native_thread_identity_collision"
                    break
            else:
                report["status"] = "observations_collected"
        runtime = refresh_runtime(manifest, token, runtime, report)
        report["runtime_identity_stable_at_end"] = True
        report["final_context_window"] = runtime.context_window
        if options.expected_backend_model:
            report["final_verified_backend_model"] = verify_backend_model(
                runtime, token, options.expected_backend_model)
    finally:
        report["finished"] = utc()
        report["all_session_homes_removed"] = (
            report.get("version_home_removed", False)
            and all(case.get("temporary_home_removed", False) for case in report["cases"]))
        try:
            report["global_config_unchanged"] = global_config_snapshot() == snapshot
        finally:
            save_report(root, report)
        print("Local evidence:", root / "report.json")
    if (report["status"] != "observations_collected"
            or not report.get("global_config_unchanged")
            or not report.get("runtime_identity_stable_at_end")
            or not report.get("all_session_homes_removed")):
        return 1
    # Exit zero means collection completed, not that all capabilities passed.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
