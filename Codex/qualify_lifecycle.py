"""Opt-in stock Codex app-server lifecycle evidence; never an executor gate.

Uses the same isolated custom provider as the CLI connector. A successful
interrupt acknowledgement is not settlement. No approval is ever granted
by this probe, and native process cancellation requires separate evidence.
"""
from __future__ import annotations

import argparse
import asyncio
from collections import deque
import json
import os
from pathlib import Path
import subprocess
import uuid

import jack_agent_connections as connections
from Codex.qualify_cli import (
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


async def collect(command, runtime, token, root, timeout, report):
    workspace = root / "workspace"
    workspace.mkdir()
    provider = "jack_local_" + uuid.uuid4().hex
    with connections._codex_session_home("jack-codex-lifecycle-") as home:
        (home / "config.toml").write_text(
            '[shell_environment_policy]\nexclude = ["JACK_CODEX_API_TOKEN"]\n',
            encoding="utf-8")
        overrides = connections._codex_session_overrides(
            command, runtime, provider, token, home)
        process = await asyncio.create_subprocess_exec(
            *command, *overrides, "app-server", cwd=workspace,
            env=connections._codex_environment(token, home),
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL, limit=2 * 1024 * 1024)
        try:
            await run_probe(Rpc(process, timeout), runtime, provider, workspace, report)
        finally:
            await settle_owned_process(process, report)
    report["temporary_home_removed"] = not home.exists() and not home.is_symlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True, type=int)
    parser.add_argument("--expected-backend-model", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--timeout", type=int, default=180)
    auth = parser.add_mutually_exclusive_group()
    auth.add_argument("--authenticated", action="store_true")
    auth.add_argument("--token-from-env", action="store_true")
    options = parser.parse_args()
    if not 1 <= options.port <= 65535 or not 1 <= options.timeout <= 3600:
        parser.error("invalid port or timeout")
    repo = Path(__file__).resolve().parents[1]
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
              "native_process_settlement": "not qualified",
              "kernel_cancellation": "requires correlated Jack-side evidence"}
    save_report(root, report)
    try:
        asyncio.run(collect(command, runtime, token, root, options.timeout, report))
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
    return int(not (
        report["status"] == "observations_collected"
        and report.get("runtime_identity_stable_at_end")
        and report.get("temporary_home_removed")
        and report.get("global_config_unchanged")
        and report.get("forced_app_server_stop") is False
        and report.get("app_server_returncode") == 0))


if __name__ == "__main__":
    raise SystemExit(main())
