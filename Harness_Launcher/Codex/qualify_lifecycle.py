"""Opt-in stock Codex app-server lifecycle evidence; never an executor gate.

Uses the same isolated custom provider as the CLI connector. A successful
interrupt acknowledgement is not settlement. No approval is ever granted
by this probe, and native process cancellation requires separate evidence.
"""
from __future__ import annotations

import argparse
import asyncio
from collections import deque
from contextlib import nullcontext
import json
import os
from pathlib import Path
import subprocess
import shlex
import sys
import time
import uuid

import jack_agent_connections as connections
from Harness_Launcher.Codex.qualify_cli import (
    create_output_root, global_config_snapshot, refresh_runtime, save_report,
    select_runtime_manifest, selected_token, utc, verify_backend_model,
)


class ProbeError(Exception):
    """Only host-defined diagnostic codes are used in this exception."""


class Rpc:
    """One owned stdio connection, bounded requests, no approval responses."""

    def __init__(self, process, timeout):
        self.process = process
        self.deadline = asyncio.get_running_loop().time() + timeout
        self.next_id = 0
        self.pending = deque()

    async def bounded(self, operation):
        return await asyncio.wait_for(
            operation, max(0, self.deadline - asyncio.get_running_loop().time()))

    async def send(self, value):
        self.process.stdin.write((json.dumps(value) + "\n").encode("utf-8"))
        await self.bounded(self.process.stdin.drain())

    async def read(self):
        raw = await self.bounded(self.process.stdout.readline())
        if not raw:
            raise ProbeError("app_server_disconnected")
        try:
            msg = json.loads(raw)
        except (ValueError, UnicodeError, RecursionError):
            raise ProbeError("invalid_app_server_frame") from None
        if not isinstance(msg, dict):
            raise ProbeError("invalid_app_server_frame")
        # Never acknowledge approval, elicitation, or another server request.
        if "method" in msg and "id" in msg:
            raise ProbeError("unexpected_server_request")
        return msg

    async def request(self, method, params):
        self.next_id += 1
        request_id = self.next_id
        await self.send({"id": request_id, "method": method, "params": params})
        while True:
            msg = await self.read()
            if "id" in msg:
                if type(msg["id"]) is not int or msg["id"] != request_id:
                    raise ProbeError("unexpected_rpc_response_identity")
                if "error" in msg or not isinstance(msg.get("result"), dict):
                    raise ProbeError("rpc_rejected")
                return msg["result"]
            if len(self.pending) >= 256:
                raise ProbeError("notification_buffer_limit")
            self.pending.append(msg)

    async def event(self):
        if self.pending:
            return self.pending.popleft()
        msg = await self.read()
        if "id" in msg:
            raise ProbeError("unsolicited_rpc_response")
        return msg


def identity(value):
    if not isinstance(value, str) or not value or len(value) > 256:
        raise ProbeError("invalid_native_identity")
    return value


def verify_thread(result, runtime, provider, workspace):
    sandbox = result.get("sandbox")
    if (result.get("model") != runtime.model
            or result.get("modelProvider") != provider
            or result.get("approvalPolicy") != "never"
            or not isinstance(sandbox, dict)
            or sandbox.get("type") != "readOnly"
            or sandbox.get("networkAccess") is not False
            or not isinstance(result.get("cwd"), str)
            or Path(result["cwd"]).resolve() != workspace):
        raise ProbeError("effective_thread_configuration_mismatch")
    thread = result.get("thread")
    if not isinstance(thread, dict) or thread.get("ephemeral") is not True:
        raise ProbeError("ephemeral_thread_unverified")
    return identity(thread.get("id"))


def scoped_event(message, thread, turn):
    method = message.get("method")
    params = message.get("params")
    if not isinstance(params, dict) or params.get("threadId") != thread:
        return None, {}
    if method in {"turn/started", "turn/completed"}:
        native_turn = params.get("turn")
        if isinstance(native_turn, dict) and native_turn.get("id") == turn:
            return method, native_turn
    elif isinstance(method, str) and params.get("turnId") == turn:
        return method, params
    return None, {}


def turn_id(result):
    turn = result.get("turn")
    if not isinstance(turn, dict):
        raise ProbeError("invalid_turn_response")
    return identity(turn.get("id"))


async def run_probe(rpc, runtime, provider, workspace, report):
    await rpc.request("initialize", {"clientInfo": {
        "name": "jack_lifecycle_qualification", "version": "0.1.0"},
        "capabilities": None})
    await rpc.send({"method": "initialized"})
    result = await rpc.request("thread/start", {
        "model": runtime.model, "modelProvider": provider,
        "cwd": str(workspace), "sandbox": "read-only",
        "approvalPolicy": "never", "ephemeral": True,
    })
    thread = verify_thread(result, runtime, provider, workspace)
    report["thread_id"] = thread
    report["effective_thread_configuration_verified"] = True

    marker = "JACK_CANCEL_" + uuid.uuid4().hex
    first = turn_id(await rpc.request("turn/start", {
        "threadId": thread, "input": [{"type": "text", "text":
            "Without using any tools, write a long numbered list of 2000 "
            "short sentences about arithmetic. Begin with " + marker + "."}],
    }))
    report["interrupted_turn_id"] = first
    report["interrupted_turn_marker"] = marker
    report["interrupt_sent"] = False
    report["interrupt_acknowledged"] = False
    while True:
        method, event = scoped_event(await rpc.event(), thread, first)
        if method == "turn/completed":
            report["interrupted_turn_status"] = event.get("status")
            break
        if method == "item/started" and event.get("item", {}).get("type") not in {
                "userMessage", "agentMessage", "reasoning", "plan"}:
            raise ProbeError("unexpected_native_operation")
        if (not report["interrupt_sent"]
                and method in {"item/agentMessage/delta", "item/reasoning/textDelta",
                               "item/reasoning/summaryTextDelta"}
                and isinstance(event.get("delta"), str) and event["delta"]):
            report["interrupt_sent"] = True
            await rpc.request("turn/interrupt", {"threadId": thread, "turnId": first})
            report["interrupt_acknowledged"] = True
    if (not report["interrupt_acknowledged"]
            or report["interrupted_turn_status"] != "interrupted"):
        report["status"] = "interruption_not_observed"
        return

    marker = "JACK_RESUME_" + uuid.uuid4().hex
    second = turn_id(await rpc.request("turn/start", {
        "threadId": thread, "input": [{"type": "text", "text":
            "Ignore the previous task. Without using tools, respond with exactly " + marker}],
    }))
    if first == second:
        raise ProbeError("turn_identity_reused")
    report["followup_turn_id"] = second
    report["followup_marker"] = marker
    report["followup_marker_observed"] = False
    while True:
        method, event = scoped_event(await rpc.event(), thread, second)
        if method == "item/completed":
            item = event.get("item")
            if isinstance(item, dict) and item.get("type") == "agentMessage":
                report["followup_marker_observed"] |= (
                    isinstance(item.get("text"), str) and marker in item["text"])
        if method == "item/started" and event.get("item", {}).get("type") not in {
                "userMessage", "agentMessage", "reasoning", "plan"}:
            raise ProbeError("unexpected_native_operation")
        if method == "turn/completed":
            report["followup_turn_status"] = event.get("status")
            break
    report["status"] = ("observations_collected"
                        if report["followup_turn_status"] == "completed"
                        else "followup_not_completed")



# Optional, independent process observation. Never install psutil at runtime,
# and never send OS process information or credentials through inference.
_PROCESS_SCRIPT = "import time; time.sleep(90)"
_PROCESS_SETTLEMENT_LIMIT = 15.0


def process_fixture_command(marker):
    """A bounded, read-only fixture with a unique exact argv identity."""
    executable = sys.executable
    if os.name == "nt" and sys.prefix != sys.base_prefix:
        # CPython's Windows venv launcher redirects to the base interpreter,
        # producing two processes with the same fixture argv. Launch the
        # actual interpreter directly; this stdlib-only fixture needs no
        # virtual-environment packages. Do not pick one ambiguous PID.
        base = getattr(sys, "_base_executable", None)
        if not isinstance(base, str) or not os.path.isabs(base) or not os.path.isfile(base):
            raise ProbeError("base_python_executable_unavailable")
        executable = base
    argv = [executable, "-c", _PROCESS_SCRIPT, marker]
    if os.name == "nt":
        return "& " + " ".join("'" + value.replace("'", "''") + "'" for value in argv)
    return shlex.join(argv)


def find_fixture_process(psutil, server_pid, marker, not_before):
    """Require the exact fixture argv and ancestry before claiming a start.

    No PID-only matches, arbitrary process termination or system-wide scan.
    Inaccessible processes produce no evidence, not a successful check.
    """
    matches = []
    try:
        children = psutil.Process(server_pid).children(recursive=True)
    except psutil.Error:
        return None
    for child in children:
        try:
            if (child.cmdline()[-3:] == ["-c", _PROCESS_SCRIPT, marker]
                    and child.create_time() >= not_before - 1.0
                    and child.is_running()):
                matches.append(child)
        except psutil.Error:
            continue
    if len(matches) > 1:
        raise ProbeError("ambiguous_fixture_process")
    return matches[0] if matches else None


def fixture_process_alive(psutil, process):
    """psutil's process identity includes creation time, not merely PID."""
    try:
        return process.is_running()
    except psutil.NoSuchProcess:
        return False
    except psutil.Error:
        raise ProbeError("fixture_process_identity_unobservable") from None


async def run_native_process_probe(rpc, runtime, provider, workspace, report, psutil,
                                   *, session_scope=None):
    """Interrupt a running native child while its app-server remains alive.

    A model that never starts the requested fixture yields inconclusive
    evidence. A terminal turn event alone is not process settlement.
    """
    await rpc.request("initialize", {"clientInfo": {
        "name": "jack_process_qualification", "version": "0.1.0"},
        "capabilities": None})
    await rpc.send({"method": "initialized"})
    thread = verify_thread(await rpc.request("thread/start", {
        "model": runtime.model, "modelProvider": provider,
        "cwd": str(workspace), "sandbox": "read-only",
        "approvalPolicy": "never", "ephemeral": True,
    }), runtime, provider, workspace)
    report["thread_id"] = thread
    report["effective_thread_configuration_verified"] = True
    report["native_process_settlement"] = "not observed"
    if session_scope is not None:
        report["owned_scope_bootstrap_member"] = session_scope.contains(rpc.process.pid)
        if not report["owned_scope_bootstrap_member"]:
            raise ProbeError("managed_bootstrap_membership_unverified")
    marker = "JACK_PROCESS_" + uuid.uuid4().hex
    command = process_fixture_command(marker)
    shell = "PowerShell" if os.name == "nt" else "the native POSIX shell"
    requested_at = time.time()
    first = turn_id(await rpc.request("turn/start", {
        "threadId": thread, "input": [{"type": "text", "text":
            "Run exactly one native exec_command in " + shell +
            " using the following command verbatim. Set yield_time_ms to "
            "10000 or more so it stays in flight. Wait for completion. "
            "Do not use other tools, write files or request escalation.\n" + command}],
    }))
    report["interrupted_turn_id"] = first
    report["interrupted_turn_marker"] = marker
    report["interrupt_sent"] = False
    report["interrupt_acknowledged"] = False
    report["fixture_process_observed"] = False
    process = None
    while True:
        method, event = scoped_event(await rpc.event(), thread, first)
        if method == "turn/completed":
            report["interrupted_turn_status"] = event.get("status")
            report["status"] = "fixture_not_observed"
            return
        if method != "item/started":
            continue
        item = event.get("item")
        if not isinstance(item, dict):
            raise ProbeError("invalid_native_item")
        kind = item.get("type")
        if kind in {"userMessage", "agentMessage", "reasoning", "plan"}:
            continue
        if kind != "commandExecution":
            raise ProbeError("unexpected_native_operation")
        if not isinstance(item.get("command"), str) or marker not in item["command"]:
            raise ProbeError("unexpected_native_command")
        report["fixture_command_item_id"] = identity(item.get("id"))
        deadline = asyncio.get_running_loop().time() + 8.0
        while asyncio.get_running_loop().time() < deadline:
            process = find_fixture_process(
                psutil, rpc.process.pid, marker, requested_at)
            if process is not None:
                break
            await asyncio.sleep(0.1)
        if process is None:
            report["status"] = "fixture_process_unobservable"
            return
        break

    # Require substantial separation from the fixture's natural exit.
    age = time.time() - process.create_time()
    if not 0 <= age <= 20 or not fixture_process_alive(psutil, process):
        report["status"] = "fixture_start_race"
        return
    report["fixture_process_observed"] = True
    if session_scope is not None:
        report["owned_scope_fixture_member"] = (
            session_scope.contains(process.pid) and fixture_process_alive(psutil, process))
        if not report["owned_scope_fixture_member"]:
            raise ProbeError("managed_fixture_membership_unverified")
    report["fixture_pid"] = process.pid
    report["fixture_process_created_at"] = process.create_time()
    report["fixture_age_before_interrupt_seconds"] = age
    sent_at = asyncio.get_running_loop().time()
    report["interrupt_sent"] = True
    await rpc.request("turn/interrupt", {"threadId": thread, "turnId": first})
    report["interrupt_acknowledged"] = True

    # Observe the matching terminal turn, not the RPC acknowledgement.
    while True:
        method, event = scoped_event(await rpc.event(), thread, first)
        if method == "turn/completed":
            report["interrupted_turn_status"] = event.get("status")
            break
    if report["interrupted_turn_status"] != "interrupted":
        report["status"] = "interruption_not_observed"
        return

    # The same process must settle promptly while the app-server is live,
    # not merely disappear when the entire connection is torn down.
    while True:
        elapsed = asyncio.get_running_loop().time() - sent_at
        alive = fixture_process_alive(psutil, process)
        if elapsed > _PROCESS_SETTLEMENT_LIMIT:
            report["fixture_process_alive_after_interrupt"] = alive
            report["status"] = "process_survived_interrupt" if alive else "process_settlement_too_late"
            # Keep the exact observed process identity locally for a separate
            # session-teardown observation. Never treat this as turn settlement.
            return process if alive else None
        if not alive:
            break
        if rpc.process.returncode is not None:
            raise ProbeError("app_server_exited_before_process_settlement")
        await asyncio.sleep(0.1)
    if rpc.process.returncode is not None:
        raise ProbeError("app_server_exited_before_process_settlement")
    report["fixture_process_alive_after_interrupt"] = False
    report["process_settlement_elapsed_seconds"] = elapsed
    report["native_process_settlement"] = "observed for the exact fixture process only"

    marker = "JACK_PROCESS_RESUME_" + uuid.uuid4().hex
    second = turn_id(await rpc.request("turn/start", {
        "threadId": thread, "input": [{"type": "text", "text":
            "Ignore the previous task. Without using tools, respond with exactly " + marker}],
    }))
    if first == second:
        raise ProbeError("turn_identity_reused")
    report["followup_turn_id"] = second
    report["followup_marker"] = marker
    report["followup_marker_observed"] = False
    while True:
        method, event = scoped_event(await rpc.event(), thread, second)
        item = event.get("item")
        if method == "item/started" and (
                not isinstance(item, dict) or item.get("type") not in {
                    "userMessage", "agentMessage", "reasoning", "plan"}):
            raise ProbeError("unexpected_native_operation")
        if method == "item/completed" and isinstance(item, dict) and item.get("type") == "agentMessage":
            report["followup_marker_observed"] |= (
                isinstance(item.get("text"), str) and marker in item["text"])
        if method == "turn/completed":
            report["followup_turn_status"] = event.get("status")
            break
    report["status"] = ("observations_collected"
                        if report["followup_turn_status"] == "completed"
                        and report["followup_marker_observed"]
                        else "followup_not_completed")


async def settle_owned_process(process, report):
    """Close only the child started by this probe; no process-tree claims."""
    async def drain():
        while await process.stdout.read(65536):
            pass

    drain_task = asyncio.create_task(drain())
    try:
        process.stdin.close()
        try:
            await asyncio.wait_for(process.wait(), 5)
            report["forced_app_server_stop"] = False
        except asyncio.TimeoutError:
            report["forced_app_server_stop"] = True
            if process.returncode is None:
                try:
                    process.terminate()
                except ProcessLookupError:
                    pass
            try:
                await asyncio.wait_for(process.wait(), 5)
            except asyncio.TimeoutError:
                if process.returncode is None:
                    try:
                        process.kill()
                    except ProcessLookupError:
                        pass
                await asyncio.wait_for(process.wait(), 5)
        report["app_server_returncode"] = process.returncode
    finally:
        drain_task.cancel()
        await asyncio.gather(drain_task, return_exceptions=True)


def record_session_teardown_observation(psutil, survivor, report):
    """Classify the exact fixture after owned app-server closure.

    This is observation only. No child is killed by PID, and no entire-tree
    containment or same-thread continuation capability is inferred. Require
    ample separation from the fixture's natural 90-second expiry.
    """
    alive = fixture_process_alive(psutil, survivor)
    age = time.time() - survivor.create_time()
    report["fixture_alive_after_app_server_close"] = alive
    report["fixture_age_after_app_server_close_seconds"] = age
    observed = (
        report.get("status") == "process_survived_interrupt"
        and report.get("fixture_alive_before_app_server_close") is True
        and report.get("forced_app_server_stop") is False
        and report.get("app_server_returncode") == 0
        and not alive
        and 0 <= age <= 60
    )
    report["session_teardown_settlement"] = (
        "observed for the exact fixture only" if observed else "not qualified"
    )


def record_owned_scope_observation(report):
    """Classify scoped teardown separately from native turn cancellation."""
    report["managed_session_settlement"] = "not qualified"
    if not (
        report.get("owned_scope_bootstrap_member") is True
        and report.get("owned_scope_fixture_member") is True
        and report.get("owned_scope_members_after_close") == 0
        and report.get("unjoined_bootstrap_forced_stop") is not True
    ):
        return
    if (
        report.get("status") == "process_survived_interrupt"
        and report.get("fixture_alive_before_app_server_close") is True
        and report.get("owned_scope_fixture_member_before_close") is True
        and report.get("fixture_alive_after_app_server_close") is False
        and 0 <= report.get("fixture_age_after_app_server_close_seconds", -1) <= 60
        and report.get("app_server_returncode") is not None
    ):
        report["managed_session_settlement"] = (
            "owned scope terminated" if report.get("owned_scope_forced_teardown") is True
            else "owned scope closed gracefully" if (
                report.get("owned_scope_forced_teardown") is False
                and report.get("app_server_returncode") == 0)
            else "not qualified")
    elif (
        report.get("status") == "observations_collected"
        and report.get("fixture_process_alive_after_interrupt") is False
        and report.get("owned_scope_forced_teardown") is False
        and report.get("app_server_returncode") == 0
    ):
        report["managed_session_settlement"] = "native settlement; owned scope closed"


async def collect(command, runtime, token, root, timeout, report, *, process_observer=None,
                  owned_windows_session=False):
    workspace = root / "workspace"
    workspace.mkdir()
    provider = "jack_local_" + uuid.uuid4().hex
    scope_factory = nullcontext
    if owned_windows_session:
        if os.name != "nt" or process_observer is None:
            raise ProbeError("managed_windows_session_requires_native_process_probe")
        from Harness_Launcher.Codex.windows_session_scope import WindowsSessionScope
        scope_factory = WindowsSessionScope
        report["managed_session_settlement"] = "not qualified"
    with connections._codex_session_home("jack-codex-lifecycle-") as home, scope_factory() as scope:
        (home / "config.toml").write_text(
            '[shell_environment_policy]\nexclude = ["JACK_CODEX_API_TOKEN"]\n',
            encoding="utf-8")
        overrides = connections._codex_session_overrides(
            command, runtime, provider, token, home)
        argv = [*command, *overrides, "app-server"]
        env = connections._codex_environment(token, home)
        if scope is None:
            process = await asyncio.create_subprocess_exec(
                *argv, cwd=workspace, env=env,
                stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL, limit=2 * 1024 * 1024)
        else:
            process = await scope.launch(argv, cwd=workspace, env=env)
        survivor = None
        try:
            rpc = Rpc(process, timeout)
            if process_observer is None:
                await run_probe(rpc, runtime, provider, workspace, report)
            else:
                survivor = await run_native_process_probe(
                    rpc, runtime, provider, workspace, report, process_observer,
                    session_scope=scope)
                if survivor is not None:
                    report["fixture_alive_before_app_server_close"] = (
                        fixture_process_alive(process_observer, survivor))
                    report["session_teardown_settlement"] = "not qualified"
                    if scope is not None:
                        report["owned_scope_fixture_member_before_close"] = (
                            report["fixture_alive_before_app_server_close"]
                            and scope.contains(survivor.pid)
                            and fixture_process_alive(process_observer, survivor))
        finally:
            if scope is None:
                await settle_owned_process(process, report)
            else:
                await scope.settle(process, report)
        if survivor is not None:
            record_session_teardown_observation(process_observer, survivor, report)
        if scope is not None:
            record_owned_scope_observation(report)
    report["temporary_home_removed"] = not home.exists() and not home.is_symlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True, type=int)
    parser.add_argument("--expected-backend-model", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--native-process", action="store_true",
                        help="observe native child-process settlement (requires psutil)")
    parser.add_argument("--owned-windows-session", action="store_true",
                        help="opt in to disposable Windows job-scoped session teardown; requires --native-process")
    auth = parser.add_mutually_exclusive_group()
    auth.add_argument("--authenticated", action="store_true")
    auth.add_argument("--token-from-env", action="store_true")
    options = parser.parse_args()
    if not 1 <= options.port <= 65535 or not 1 <= options.timeout <= 3600:
        parser.error("invalid port or timeout")
    if options.owned_windows_session and (os.name != "nt" or not options.native_process):
        parser.error("--owned-windows-session requires Windows and --native-process")
    process_observer = None
    if options.native_process:
        try:
            import psutil as process_observer
        except ImportError:
            parser.error("native process qualification requires host-installed psutil")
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
        model = verify_backend_model(runtime, token, options.expected_backend_model)
    except (ValueError, OSError):
        parser.error("runtime selection or authentication failed")
    installation = next((a for a in connections.discover_agents()
                         if a.name == "Codex CLI"), None)
    if installation is None:
        parser.error("stock Codex CLI not found")
    command = connections._codex_command(installation)
    create_output_root(root)
    snapshot = global_config_snapshot()
    report = {"revision": revision, "started": utc(), "status": "incomplete",
              "runtime_id": runtime.runtime_id, "lane_id": runtime.lane_id,
              "backend_model": model, "authenticated": bool(token),
              "executor_authority": "not qualified",
              "probe_mode": ("owned_windows_session" if options.owned_windows_session
                             else "native_process" if options.native_process else "inference"),
              "native_process_settlement": "not qualified",
              "kernel_cancellation": "requires correlated Jack-side evidence"}
    save_report(root, report)
    try:
        asyncio.run(collect(command, runtime, token, root, options.timeout, report,
                            process_observer=process_observer,
                            owned_windows_session=options.owned_windows_session))
        refresh_runtime(manifest, token, runtime, report)
        verify_backend_model(runtime, token, options.expected_backend_model)
        report["runtime_identity_stable_at_end"] = True
    except ProbeError as exc:
        report["status"] = "incomplete"
        report["probe_error"] = str(exc)
    except Exception as exc:
        report["status"] = "incomplete"
        report["probe_error"] = type(exc).__name__
    finally:
        report["finished"] = utc()
        report["global_config_unchanged"] = global_config_snapshot() == snapshot
        save_report(root, report)
        print("Local evidence:", root / "report.json")
    if options.owned_windows_session:
        # Success qualifies only this disposable session scope, not native
        # turn cancellation or an executor authority capability.
        return int(not (
            report.get("managed_session_settlement") in {
                "owned scope terminated", "owned scope closed gracefully",
                "native settlement; owned scope closed"}
            and report.get("runtime_identity_stable_at_end")
            and report.get("temporary_home_removed")
            and report.get("global_config_unchanged")
            and not report.get("probe_error")
        ))
    return int(not (
        report["status"] == "observations_collected"
        and report.get("runtime_identity_stable_at_end")
        and report.get("temporary_home_removed")
        and report.get("global_config_unchanged")
        and report.get("forced_app_server_stop") is False
        and report.get("app_server_returncode") == 0))


if __name__ == "__main__":
    raise SystemExit(main())