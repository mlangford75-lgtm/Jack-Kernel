#!/usr/bin/env python3
"""Step 0 Empirical Performance Qualification & Granular Subsystem Attribution Harness.

Targets experimental commit 7f0016613b8241bcc844629e21198575d389f89e.
Standalone script: makes ZERO modifications to production code and uses isolated
temporary directories so %APPDATA%\\JackKernel and ~/.jack-kernel are untouched.

Measures BOTH:
  Part 1 — Granular in-process per-subsystem computational costs on the exact
           secured runtime composition (microseconds / milliseconds):
    - Phase 9B RuntimeCodeAuthority:
        * total verify_for("model", "authority") and 2x per-chunk cost
        * disk-only (_sources: 14 files, overlap with Phase 8, total bytes)
        * slots-only (98 slots: _resolve + _function_shape)
        * exception-handlers-only (_exception_handler_snapshot)
        * route-table-only (_route_snapshot)
        * modules + holders only
        * observation scope (polled every 1.5s by /jack/runtime/status)
        * executor scope (called on every Pi path-admission)
        * _sealed_code_transcripts count & byte footprint
    - Phase 8 RuntimeSourceAuthority:
        * verify_for_authority_boundary() (disk hash of core files)
        * admit() (in-memory per-chunk check)
    - Phase 10C RuntimePolicyAuthority:
        * Canary verify_for(*all_cells) vs. single-object _digest() at 1/16/64 canaries
        * Credential verify_for(*all_cells) vs. single-object _digest()
        * Path verify_for("path-consumer")
    - Phase 10 Dynamic PendingAuthority:
        * verify() on a 50 KB tool-history checkpoint
    - Phase 4 & 5 Path Policy + Consequence Gate:
        * _phase4_partition_structured_tool_calls() on structured read & bash calls
    - Phase 7 Credential Guard & Phase 11 Diagnostic Privacy:
        * guard_model_payload() on a 64 KB payload
        * PrivacyBoundary.redact() & permits_diagnostic()
    - StreamingIRQ / Evidence Guard:
        * StreamingCanaryDetector.feed_guarded() on 4-char deltas & 25 KB commit (1/16/64 canaries)
        * ReservedEvidenceMarkerFilter.feed() on plain & HTML-containing deltas
        * SSE JSON decode+encode roundtrip (_parse_sse_object + _encode_sse_object)
    - Core Streaming Loop Primitives:
        * Per-chunk asyncio.create_task + asyncio.wait(timeout=3.0) vs. asyncio.Queue.get_nowait()
        * GenerationBudgetMonitor.observe()
    - Loop Detectors (verified 10,000 and 36,000 completed whitespace-delimited words):
        * ReasoningLoopDetector total feed + single _check_suffix() at 36,000 words
        * LongCycleShadowDetector total feed + single _scan() at 36,000 words
    - Cache & Pre-Request Diagnostics:
        * CacheBytePrefixProbe 64 KB first pass, 64 KB reuse pass, 128 KB first pass
        * CacheOrchestrator.plan() on 64 KB messages
        * Stage1CacheStabilizer.apply() on 64 KB messages
    - Agentic Forensic SQLite Journal:
        * Full turn lifecycle (begin -> freeze -> stage2 -> commit) with PRAGMA synchronous=FULL

  Part 2 — End-to-end loopback streaming qualification (Direct Mock Backend vs.
           Secured Jack vs. optional Unsecured Jack) with OS CPU, RSS, and
           Windows ReadOperationCount / ReadTransferCount syscall counters:
    - W1  : 1,000 visible tokens (300 in --quick) at 50/100/200/300/500 tok/s + burst
    - W2a : 10,000 verified completed reasoning words (> 8,196 LongCycleShadow onset)
    - W2b : 36,000 verified completed reasoning words (> 24,576 & 32,768 max horizons)
    - W3  : 3 sequential structured tool-call rounds + 25 KB accumulated tool history
    - W4  : Agentic Balanced 64 KB prefix TTFT & turn time (CacheBytePrefixProbe ON vs OFF)
    - W5  : Multi-canary streaming stress (16 and 64 mixed-length Adaptive Canaries)
    - W6  : /v1/responses reasoning stream amplification
    - W7  : Concurrency (JACK_MAX_CONCURRENT=2) + active 1.5s /jack/runtime/status polling

Usage (from repository root):
    .venv\\Scripts\\python.exe scripts\\qualify_streaming_baseline.py --quick --compare-unsecured
    .venv\\Scripts\\python.exe scripts\\qualify_streaming_baseline.py --compare-unsecured --output bench_results\\step0_baseline.json
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import re
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


TARGET_COMMIT = "7f0016613b8241bcc844629e21198575d389f89e"
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _git_metadata(target_commit: str = TARGET_COMMIT) -> Dict[str, Any]:
    def run_git(*args: str) -> Tuple[int, str]:
        try:
            res = subprocess.run(
                ["git", "-C", str(REPO_ROOT), *args],
                capture_output=True, text=True, check=False,
            )
            return res.returncode, res.stdout.strip()
        except Exception:
            return -1, ""

    rc_head, head = run_git("rev-parse", "HEAD")
    rc_diff, diff_files = run_git("diff", "--name-only")
    rc_cached, cached_files = run_git("diff", "--cached", "--name-only")
    tracked_dirty = sorted({
        line.strip() for line in (diff_files + "\n" + cached_files).splitlines() if line.strip()
    })
    return {
        "target_commit": target_commit,
        "actual_head": head if rc_head == 0 else "UNAVAILABLE",
        "matches_target_commit": (rc_head == 0 and head == target_commit),
        "tracked_modified_files": tracked_dirty,
        "production_tree_clean": (rc_diff == 0 and rc_cached == 0 and not tracked_dirty),
    }


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _percentiles(samples: List[float]) -> Dict[str, float]:
    if not samples:
        return {"count": 0, "mean": 0.0, "p50": 0.0, "p95": 0.0, "p99": 0.0, "max": 0.0}
    ordered = sorted(samples)
    n = len(ordered)

    def pct(p: float) -> float:
        idx = min(n - 1, max(0, int(math.ceil(p * n)) - 1))
        return ordered[idx]

    return {
        "count": n,
        "mean": round(statistics.fmean(ordered), 3),
        "p50": round(pct(0.50), 3),
        "p95": round(pct(0.95), 3),
        "p99": round(pct(0.99), 3),
        "max": round(ordered[-1], 3),
    }


def _build_canary_policy_json(count: int) -> str:
    patterns = []
    for i in range(count):
        length = 24 + ((i * 19) % 240)
        prefix = f"CANARY_TEST_TOKEN_{i:03d}_"
        filler = "".join(chr(65 + ((i * 7 + j) % 26)) for j in range(max(8, length - len(prefix))))
        patterns.append({
            "id": f"bench-canary-{i:03d}",
            "tier": "B",
            "value": (prefix + filler)[:max(24, length)],
        })
    return json.dumps({"version": 1, "patterns": patterns}, separators=(",", ":"))


def _distinct_word_chunks(word_count: int, words_per_chunk: int = 1) -> Tuple[List[str], int]:
    """Generate unique whitespace-delimited words so loop detectors do not trigger."""
    chunks: List[str] = []
    buf: List[str] = []
    for i in range(word_count):
        buf.append(f"w{i:06d} ")
        if len(buf) >= words_per_chunk:
            chunks.append("".join(buf))
            buf.clear()
    if buf:
        chunks.append("".join(buf))
    verified = len(re.findall(r"\S+\s+", "".join(chunks)))
    if verified < word_count:
        raise RuntimeError(f"Word-count invariant failed: {verified} < {word_count}")
    return chunks, verified


# ---------------------------------------------------------------------------
# Worker 1: High-Speed Raw-ASGI Deterministic Mock OpenAI SSE Backend
# ---------------------------------------------------------------------------


def _mock_tool_frontier(req_id: str, tool_rounds: int, messages: List[Dict[str, Any]]) -> int:
    """Resume from the latest authenticated-in-fixture result, not raw history length.

    Jack intentionally retires consumed tool exchanges. The synthetic backend
    must be correct with either full history or just the active frontier.
    These identifiers are mock fixture data, not a source of runtime authority.
    """
    if not tool_rounds:
        return 0
    results = [m for m in messages if isinstance(m, dict) and m.get("role") == "tool"]
    if not results:
        return 0
    prefix = f"bench_call_{req_id}_"
    seen = set()
    previous = -1
    for result in results:
        call_id = result.get("tool_call_id")
        if not isinstance(call_id, str) or not call_id.startswith(prefix):
            raise RuntimeError("W3 mock received an unexpected tool-result identity")
        suffix = call_id[len(prefix):]
        if not suffix.isdecimal():
            raise RuntimeError("W3 mock received a malformed tool-result identity")
        index = int(suffix)
        if call_id != f"{prefix}{index}" or index >= tool_rounds or index in seen or index <= previous:
            raise RuntimeError("W3 mock received an out-of-order or duplicate result")
        if not isinstance(result.get("content"), str) or not result["content"].startswith(f"file_body_{index} "):
            raise RuntimeError("W3 mock result does not match the corresponding fixture")
        seen.add(index)
        previous = index
    return previous + 1


def _check_mock_tool_frontier():
    req_id = "w3_control"
    def result(index):
        return {"role": "tool", "tool_call_id": f"bench_call_{req_id}_{index}", "content": f"file_body_{index} " + "X" * 16}
    for count in (3, 5):
        assert _mock_tool_frontier(req_id, count, []) == 0
        for index in range(count):
            assert _mock_tool_frontier(req_id, count, [result(index)]) == index + 1
            assert _mock_tool_frontier(req_id, count, [result(i) for i in range(index + 1)]) == index + 1
        for invalid in ([result(0), result(0)], [result(1), result(0)], [result(count)], [{**result(0), "content": "wrong result"}]):
            try:
                _mock_tool_frontier(req_id, count, invalid)
            except RuntimeError:
                pass
            else:
                raise AssertionError("W3 frontier control accepted an invalid fixture")
    print("W3 mock frontier controls passed (full and retired history; invalid fixtures rejected)", flush=True)


def _run_mock_backend_worker(port: int) -> int:
    import uvicorn

    stats: Dict[str, Dict[str, Any]] = {}
    request_trace: List[Dict[str, Any]] = []
    spec_re = re.compile(r"BENCH_SPEC=(\{[^\n]+\})")

    def extract_spec(messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        for msg in reversed(messages):
            if not isinstance(msg, dict):
                continue
            content = msg.get("content")
            if isinstance(content, str):
                m = spec_re.search(content)
                if m:
                    return json.loads(m.group(1))
        return {}

    async def read_body(receive) -> bytes:
        parts = []
        while True:
            event = await receive()
            if event.get("type") == "http.request":
                parts.append(event.get("body", b""))
                if not event.get("more_body", False):
                    break
            elif event.get("type") == "http.disconnect":
                break
        return b"".join(parts)

    async def send_json(send, status: int, payload: Dict[str, Any]) -> None:
        raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        await send({
            "type": "http.response.start",
            "status": status,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(raw)).encode("ascii")),
            ],
        })
        await send({"type": "http.response.body", "body": raw, "more_body": False})

    async def app(scope, receive, send):
        if scope["type"] != "http":
            return
        path = scope.get("path", "")
        method = scope.get("method", "GET").upper()

        if method == "GET" and path == "/v1/models":
            await send_json(send, 200, {
                "object": "list",
                "data": [{"id": "mock-qwen", "object": "model", "context_length": 131072}],
            })
            return

        if method == "GET" and path == "/api/v1/models":
            await send_json(send, 200, {
                "models": [{
                    "type": "llm",
                    "key": "mock-qwen",
                    "display_name": "mock-qwen",
                    "max_context_length": 131072,
                    "loaded_instances": [{"id": "mock-qwen", "config": {"context_length": 131072}}],
                }],
            })
            return

        if method == "GET" and path == "/bench/stats":
            await send_json(send, 200, {"requests": stats, "request_trace": request_trace})
            return

        if method == "POST" and path == "/v1/chat/completions":
            body = json.loads((await read_body(receive)).decode("utf-8"))
            messages = body.get("messages") or []
            stream = bool(body.get("stream", False))
            spec = extract_spec(messages)

            last_text = str((messages[-1] or {}).get("content") or "") if messages and isinstance(messages[-1], dict) else ""
            first_text = str((messages[0] or {}).get("content") or "") if messages and isinstance(messages[0], dict) else ""
            is_stage2 = (
                "JACK READ-ONLY WORKING-STATE SOURCE DATA" in last_text
                or "Prime_Directive" in first_text
            )

            req_id = str(spec.get("req_id") or f"req-{len(stats)}")
            if is_stage2:
                req_id = f"stage2-{len(stats)}"
                spec = {
                    "req_id": req_id,
                    "rate_tps": 0,
                    "reasoning_words": 0,
                    "content_tokens": 8,
                    "words_per_chunk": 1,
                }

            tool_rounds = int(spec.get("tool_rounds", 0))
            tool_messages = [m for m in messages if isinstance(m, dict) and m.get("role") == "tool"]
            tool_ids = {m.get("tool_call_id") for m in tool_messages if isinstance(m.get("tool_call_id"), str)}
            completed_tools = _mock_tool_frontier(req_id, tool_rounds, messages)
            request_trace.append({
                "req_id": req_id, "spec_present": bool(spec), "stage2": is_stage2,
                "message_roles": [m.get("role") for m in messages if isinstance(m, dict)],
                "tool_message_count": len(tool_messages), "distinct_tool_ids": sorted(tool_ids),
                "completed_tools": completed_tools, "tool_rounds": tool_rounds,
                "projected_tool_result_bytes": sum(len(str(m.get("content") or "").encode("utf-8")) for m in tool_messages),
                "declared_tool_count": len(body.get("tools") or []),
                "projected_messages_json_bytes": len(json.dumps(messages, ensure_ascii=False, separators=(",", ":")).encode("utf-8")),
                "stream": stream,
            })

            if tool_rounds > 0 and completed_tools < tool_rounds:
                call_id = f"bench_call_{req_id}_{completed_tools}"
                call = {
                    "id": call_id,
                    "type": "function",
                    "function": {
                        "name": "read",
                        "arguments": json.dumps({"path": f"file_{completed_tools}.txt"}),
                    },
                }
                if not stream:
                    await send_json(send, 200, {
                        "id": f"chatcmpl-{call_id}",
                        "object": "chat.completion",
                        "created": int(time.time()),
                        "model": "mock-qwen",
                        "choices": [{"index": 0, "message": {"role": "assistant", "content": "", "tool_calls": [call]}, "finish_reason": "tool_calls"}],
                        "usage": {"prompt_tokens": 128, "completion_tokens": 16, "total_tokens": 144},
                    })
                    return

                await send({
                    "type": "http.response.start",
                    "status": 200,
                    "headers": [(b"content-type", b"text/event-stream"), (b"cache-control", b"no-cache")],
                })
                frames = [
                    {"id": f"chatcmpl-{call_id}", "object": "chat.completion.chunk", "created": 1, "model": "mock-qwen",
                     "choices": [{"index": 0, "delta": {"role": "assistant", "reasoning_content": f"Inspecting file {completed_tools}. "}, "finish_reason": None}]},
                    {"id": f"chatcmpl-{call_id}", "object": "chat.completion.chunk", "created": 1, "model": "mock-qwen",
                     "choices": [{"index": 0, "delta": {"tool_calls": [{"index": 0, "id": call_id, "type": "function", "function": {"name": "read", "arguments": call["function"]["arguments"]}}]}, "finish_reason": None}]},
                    {"id": f"chatcmpl-{call_id}", "object": "chat.completion.chunk", "created": 1, "model": "mock-qwen",
                     "choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls"}],
                     "usage": {"prompt_tokens": 128, "completion_tokens": 16, "total_tokens": 144}},
                ]
                for frame in frames:
                    raw = ("data: " + json.dumps(frame, separators=(",", ":")) + "\n\n").encode("utf-8")
                    await send({"type": "http.response.body", "body": raw, "more_body": True})
                await send({"type": "http.response.body", "body": b"data: [DONE]\n\n", "more_body": False})
                return

            rate_tps = float(spec.get("rate_tps", 0.0))
            reasoning_words = int(spec.get("reasoning_words", 0))
            content_tokens = int(spec.get("content_tokens", 16))
            words_per_chunk = max(1, int(spec.get("words_per_chunk", 1)))

            reasoning_chunks, verified_words = (
                _distinct_word_chunks(reasoning_words, words_per_chunk=words_per_chunk)
                if reasoning_words > 0 else ([], 0)
            )
            content_prefix = f"mem_{req_id}_" if is_stage2 else str(spec.get("content_prefix", "tok"))
            content_chunks = [f"{content_prefix}{i:04d} " for i in range(content_tokens)]

            if not stream:
                await send_json(send, 200, {
                    "id": f"chatcmpl-{req_id}",
                    "object": "chat.completion",
                    "created": int(time.time()),
                    "model": "mock-qwen",
                    "choices": [{
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "reasoning_content": "".join(reasoning_chunks) or None,
                            "content": "".join(content_chunks) or "ok",
                        },
                        "finish_reason": "stop",
                    }],
                    "usage": {
                        "prompt_tokens": 256,
                        "completion_tokens": len(reasoning_chunks) + len(content_chunks),
                        "total_tokens": 256 + len(reasoning_chunks) + len(content_chunks),
                    },
                })
                return

            await send({
                "type": "http.response.start",
                "status": 200,
                "headers": [(b"content-type", b"text/event-stream"), (b"cache-control", b"no-cache")],
            })

            t0 = time.perf_counter()
            first_emit = None
            emitted = 0
            interval = (1.0 / rate_tps) if rate_tps > 0 else 0.0

            async def emit(delta: Dict[str, Any], finish_reason: Optional[str] = None, usage: Optional[Dict[str, int]] = None) -> None:
                nonlocal emitted, first_emit
                if interval > 0 and emitted > 0:
                    target = t0 + emitted * interval
                    delay = target - time.perf_counter()
                    if delay > 0.0005:
                        await asyncio.sleep(delay)
                payload: Dict[str, Any] = {
                    "id": f"chatcmpl-{req_id}",
                    "object": "chat.completion.chunk",
                    "created": 1,
                    "model": "mock-qwen",
                    "choices": [{"index": 0, "delta": delta, "finish_reason": finish_reason}],
                }
                if usage is not None:
                    payload["usage"] = usage
                raw = ("data: " + json.dumps(payload, separators=(",", ":")) + "\n\n").encode("utf-8")
                if first_emit is None:
                    first_emit = time.perf_counter()
                await send({"type": "http.response.body", "body": raw, "more_body": True})
                emitted += 1

            await emit({"role": "assistant"})
            for text in reasoning_chunks:
                await emit({"reasoning_content": text})
            for text in content_chunks:
                await emit({"content": text})
            total_out = len(reasoning_chunks) + len(content_chunks)
            await emit({}, "stop", {"prompt_tokens": 256, "completion_tokens": total_out, "total_tokens": 256 + total_out})
            await send({"type": "http.response.body", "body": b"data: [DONE]\n\n", "more_body": False})
            t_end = time.perf_counter()
            stats[req_id] = {
                "emitted_chunks": emitted,
                "reasoning_chunks": len(reasoning_chunks),
                "verified_reasoning_words": verified_words,
                "content_chunks": len(content_chunks),
                "backend_elapsed_s": round(t_end - (first_emit or t0), 6),
            }
            return

        await send_json(send, 404, {"error": "not found"})

    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error", access_log=False)
    uvicorn.Server(config).run()
    return 0


# ---------------------------------------------------------------------------
# Worker 2: Granular In-Process Subsystem Micro-Profiler
# ---------------------------------------------------------------------------


def _run_microbench_worker(canary_count: int, iterations: int) -> int:
    os.environ["JACK_REASONING_LEVEL"] = "Local Agentic (Preserve Thinking)"
    os.environ["JACK_AGENTIC_PROFILE"] = "balanced"
    os.environ["JACK_BACKEND_PROFILE"] = "custom"
    os.environ["JACK_BACKEND_BASE_URL"] = "http://127.0.0.1:1/v1"
    os.environ["JACK_BACKEND_MODEL"] = "mock-qwen"
    os.environ["JACK_API_KEY"] = "bench-jack-api-key-0123456789abcdef"
    os.environ["JACK_CONTEXT_MONITOR"] = "0"
    os.environ["JACK_FORENSIC_ARCHIVE_MODE"] = "off"
    os.environ["JACK_CANARY_POLICY_JSON"] = _build_canary_policy_json(canary_count)

    with tempfile.TemporaryDirectory(prefix="jack_microbench_") as tmp:
        tmp_path = Path(tmp)
        workspace_dir = tmp_path / "workspace"
        workspace_dir.mkdir(parents=True, exist_ok=True)
        os.environ["JACK_PATH_POLICY_JSON"] = json.dumps({
            "version": 2,
            "workspace_root": str(workspace_dir.resolve()),
            "never_paths": [],
            "workspace_mode": "represented",
        })
        os.environ["JACK_RUNTIME_REGISTRY_DIR"] = str(tmp_path / "runtimes")
        os.environ["JACK_AUTHORITY_LEDGER_DIR"] = str(tmp_path / "ledger")
        os.environ["JACK_AGENTIC_FORENSIC_DB"] = str(tmp_path / "forensic.sqlite3")

        import jack_kernel as jk
        import jack_secure_entrypoint as entry
        import jack_source_drift_guard as p8
        import jack_phase10_path_enforcement as p10_path
        import jack_phase10_canary_enforcement as p10_canary
        import jack_phase10_credential_enforcement as p10_cred
        import jack_phase11_privacy as p11
        import jack_phase9b_enforcement as p9b
        import jack_evidence_guard as ev
        import jack_runtime_code_guard as p9_core
        import jack_policy_integrity as p10_core
        from jack_agentic_forensics import AgenticForensicJournal, sha256 as f_sha256, attempt_id as f_attempt_id
        from jack_cache_orchestrator import CacheOrchestrator
        from jack_cache_prefix_diagnostics import CacheBytePrefixProbe
        from jack_loop_detector import ReasoningLoopDetector
        from jack_loop_shadow import LongCycleShadowDetector
        from jack_phase10_dynamic_authority import PendingAuthority
        from jack_stage1_cache_stability import Stage1CacheStabilizer

        jk._install_bundled_runtime_extensions()
        # Baseline reproductions retain their original composition. Candidate
        # profiling uses the same inventory and loading safeguards as secured
        # startup, without the periodic worker perturbing component timings.
        candidate = os.environ.get("JACK_AUDIT4_CANDIDATE") == "1"
        if candidate:
            inventory = p9b.protected_source_inventory(include_policy=True)
            source_auth = p8.install(jk, launch_entrypoint_path=Path(entry.__file__).resolve(),
                                     extra_components=inventory)
        else:
            source_auth = p8.install(jk, launch_entrypoint_path=Path(entry.__file__).resolve())
        entry._install_phase8_ledger_observer(jk, source_auth)
        if candidate:
            p8.install_protected_source_loading(jk, source_auth)
        p8.activate_runtime_enforcement(jk, source_auth, start_periodic=False)
        path_guard = p10_path.install(jk)
        canary_guard = p10_canary.install(jk)
        cred_guard = p10_cred.install(jk)
        privacy_boundary = p11.install(jk)
        code_guard = (p9b.install(jk, consolidated_source=source_auth)
                      if candidate else p9b.install(jk))
        if candidate and code_guard._sources:
            raise RuntimeError("Candidate microbenchmark did not use consolidated source authority")

        def measure_us(fn, count: int) -> Dict[str, float]:
            for _ in range(3):
                fn()
            samples: List[float] = []
            for _ in range(count):
                t0 = time.perf_counter()
                fn()
                samples.append((time.perf_counter() - t0) * 1_000_000.0)
            return _percentiles(samples)

        # --- Subsystem 1: Phase 9B Runtime Code Integrity (Granular Breakdown) ---
        p9b_total = measure_us(lambda: code_guard.verify_for("model", "authority"), iterations)
        p9b_observation = measure_us(lambda: code_guard.verify_for("observation"), max(20, iterations // 2))
        p9b_executor = measure_us(lambda: code_guard.verify_for("executor", "authority"), max(20, iterations // 2))

        selected_sources = [s for s in code_guard._sources if s.scope in ("shared", "model", "authority")]
        selected_slots = [s for s in code_guard._slots if s.scope in ("shared", "model", "authority")]
        selected_modules = [m for m in code_guard._modules if m.scope in ("shared", "model", "authority")]
        selected_holders = [h for h in code_guard._holders if h.scope in ("shared", "model", "authority")]
        selected_routes = [r for r in code_guard._route_tables if r.scope in ("shared", "model", "authority")]
        selected_handlers = [h for h in code_guard._exception_handlers if h.scope in ("shared", "model", "authority")]

        p8_canonical_paths = {os.path.normcase(c.canonical_path) for c in source_auth.baseline.components}
        p9b_overlap_with_p8 = [
            s.label for s in selected_sources if os.path.normcase(s.canonical_path) in p8_canonical_paths
        ]
        p9b_sources_total_bytes = sum(s.path.stat().st_size for s in selected_sources if s.path.is_file())
        p8_sources_total_bytes = sum(Path(c.canonical_path).stat().st_size for c in source_auth.baseline.components)

        p9b_disk = measure_us(lambda: [p8._measure_regular_file(s.path) for s in selected_sources], iterations)

        def p9b_slots_only():
            memo = dict(code_guard._sealed_code_transcripts)
            for slot in selected_slots:
                if candidate:
                    p9_core._resolve(slot.owner, slot.attribute, memo, code_guard._sealed_shape_plans)
                else:
                    p9_core._resolve(slot.owner, slot.attribute, memo)

        def p9b_handlers_only():
            memo = dict(code_guard._sealed_code_transcripts)
            for hdr in selected_handlers:
                if candidate:
                    p9_core._exception_handler_snapshot(hdr.app, memo, code_guard._sealed_shape_plans)
                else:
                    p9_core._exception_handler_snapshot(hdr.app, memo)

        def p9b_routes_only():
            for tbl in selected_routes:
                p9_core._route_snapshot(tbl.app)

        def p9b_modules_holders_only():
            for mod in selected_modules:
                _ = sys.modules.get(mod.module_name) is mod.original
            for holder in selected_holders:
                _ = getattr(holder.owner, holder.attribute, None) is holder.original

        p9b_slots_us = measure_us(p9b_slots_only, iterations)
        p9b_handlers_us = measure_us(p9b_handlers_only, iterations)
        p9b_routes_us = measure_us(p9b_routes_only, max(100, iterations * 2))
        p9b_mod_hold_us = measure_us(p9b_modules_holders_only, max(100, iterations * 2))

        transcript_bytes = sum(len(v[1]) for v in code_guard._sealed_code_transcripts.values())

        # --- Subsystem 2: Phase 8 Source Drift Protection ---
        p8_boundary = measure_us(source_auth.verify_for_authority_boundary, max(20, iterations // 2))
        def p8_admit():
            admission = (source_auth.admit_scopes("model", "authority")
                         if candidate else source_auth.admit())
            with admission:
                pass
        p8_admit_us = measure_us(p8_admit, max(200, iterations * 4))

        # --- Subsystem 3: Phase 10C Static Policy Integrity ---
        canary_labels = tuple(canary_guard._entries.keys())
        canary_policy = next(iter(canary_guard._entries.values())).policy
        p10_canary_all = measure_us(lambda: canary_guard.verify_for(*canary_labels), iterations)
        p10_canary_single = measure_us(
            lambda: p10_core._digest("canary", canary_policy, canary_guard._key),
            iterations,
        )

        cred_labels = tuple(cred_guard._entries.keys())
        cred_policy = jk._JACK_RUNTIME_CREDENTIAL_POLICY
        p10_cred_all = measure_us(lambda: cred_guard.verify_for(*cred_labels), iterations)
        p10_cred_single = measure_us(
            lambda: p10_core._digest("credential", cred_policy, cred_guard._key),
            iterations,
        )
        p10_path_us = measure_us(lambda: path_guard.verify_for("path-consumer"), iterations)

        # --- Subsystem 4: Phase 10 Dynamic PendingAuthority (50 KB history) ---
        pending_auth = PendingAuthority(jk.Phase4ExecutorRequestContext)
        pending_history = [
            {"role": "user", "content": "Inspect workspace"},
            {"role": "assistant", "content": "", "tool_calls": [
                {"id": "call_dyn_1", "type": "function", "function": {"name": "read", "arguments": '{"path":"a.py"}'}}
            ]},
            {"role": "tool", "tool_call_id": "call_dyn_1", "name": "read", "content": "X" * 51200},
            {"role": "assistant", "content": "", "tool_calls": [
                {"id": "call_dyn_2", "type": "function", "function": {"name": "read", "arguments": '{"path":"b.py"}'}}
            ]},
        ]
        pending_state = jk.PendingToolResume(
            resume_id="jack-resume-bench",
            stage_key="extended_initial",
            history=pending_history,
            secondary_system="system contract",
            usage={"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150},
            tools=[{"type": "function", "function": {"name": "read", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}}}}],
            tool_choice="auto",
            expected_tool_call_ids=("call_dyn_2",),
            created_at=time.time(),
        )
        pending_auth.register(pending_state)
        p10_dynamic_50k_us = measure_us(lambda: pending_auth.verify(pending_state), iterations)

        # --- Subsystem 5: Phase 4 & 5 Path Policy + Consequence Gate ---
        read_call = [{"id": "c1", "type": "function", "function": {"name": "read", "arguments": json.dumps({"path": str(workspace_dir / "demo.py")})}}]
        bash_call = [{"id": "c2", "type": "function", "function": {"name": "bash", "arguments": json.dumps({"command": f"ls {workspace_dir}"})}}]
        # Note: _phase4_partition_structured_tool_calls is wrapped by Phase 8/9B/10; time both wrapped & raw policy
        import jack_path_policy as jpp
        raw_path_policy = jk._runtime_path_policy()
        p4_raw_structured_us = measure_us(
            lambda: jpp.authorize_structured_tool_call(raw_path_policy, read_call[0], executor_cwd=str(workspace_dir)),
            max(100, iterations * 2),
        )
        p4_raw_bash_us = measure_us(
            lambda: jpp.authorize_command_tool_call(raw_path_policy, bash_call[0], executor_cwd=str(workspace_dir), command_dialect="bash", executor_platform=sys.platform),
            max(100, iterations * 2),
        )

        # --- Subsystem 6: Phase 7 Credential Guard & Phase 11 Diagnostic Privacy ---
        payload_64k = {"model": "mock-qwen", "messages": [{"role": "system", "content": "S" * 32768}, {"role": "user", "content": "U" * 32768}]}
        p7_input_64k_us = measure_us(lambda: cred_policy.guard_model_payload(payload_64k), max(40, iterations))
        clean_log = "Agentic transport-prefix diagnostic: stage=Agentic native pass 1 messages=4 matched=3"
        p11_redact_us = measure_us(lambda: privacy_boundary.redact(clean_log), max(100, iterations * 2))
        p11_diag_2k_us = measure_us(lambda: privacy_boundary.permits_diagnostic("D" * 2048), max(100, iterations * 2))

        # --- Subsystem 7: StreamingIRQ / Evidence Guard ---
        det = ev.StreamingCanaryDetector(canary_policy.canaries)
        canary_delta_us = measure_us(lambda: det.feed_guarded("word "), max(200, iterations * 4))
        det.flush()
        big_commit = ("alpha beta gamma delta epsilon zeta " * 700)[:25000]
        canary_25k_us = measure_us(lambda: (det.flush(), det.feed_guarded(big_commit)), max(10, iterations // 5))

        marker_filt = ev.ReservedEvidenceMarkerFilter()
        marker_plain_us = measure_us(lambda: marker_filt.feed("normal token "), max(200, iterations * 4))
        marker_html_us = measure_us(lambda: marker_filt.feed("<div class='x'>val</div> "), max(200, iterations * 4))

        sample_sse = b'data: {"id":"chatcmpl-1","object":"chat.completion.chunk","created":1,"model":"jack-kernel","choices":[{"index":0,"delta":{"reasoning_content":"token "},"finish_reason":null}]}\n\n'
        sse_roundtrip_us = measure_us(lambda: ev._encode_sse_object(ev._parse_sse_object(sample_sse)), max(200, iterations * 4))

        # --- Subsystem 8: Core Streaming Scheduling Primitives ---
        budget_mon = jk.GenerationBudgetMonitor()
        budget_mon.reasoning_limit = 100000
        budget_mon.combined_limit = 200000
        budget_observe_us = measure_us(lambda: budget_mon.observe("reasoning", "token "), max(200, iterations * 4))

        async def measure_scheduling() -> Tuple[float, float]:
            n_items = 500

            async def dummy_gen():
                for i in range(n_items):
                    yield i

            gen = dummy_gen().__aiter__()
            t0 = time.perf_counter()
            while True:
                task = asyncio.create_task(gen.__anext__())
                done, _ = await asyncio.wait({task}, timeout=3.0)
                if done:
                    try:
                        task.result()
                    except StopAsyncIteration:
                        break
            create_task_per_chunk_us = ((time.perf_counter() - t0) * 1_000_000.0) / n_items

            q: asyncio.Queue = asyncio.Queue(maxsize=64)
            async def producer():
                for i in range(n_items):
                    await q.put(i)
                await q.put(None)

            t0 = time.perf_counter()
            prod = asyncio.create_task(producer())
            while True:
                try:
                    item = q.get_nowait()
                except asyncio.QueueEmpty:
                    item = await asyncio.wait_for(q.get(), timeout=3.0)
                if item is None:
                    break
            await prod
            queue_per_chunk_us = ((time.perf_counter() - t0) * 1_000_000.0) / n_items
            return round(create_task_per_chunk_us, 3), round(queue_per_chunk_us, 3)

        sched_task_us, sched_queue_us = asyncio.run(measure_scheduling())

        # --- Subsystem 9: Loop Detectors (10,000 & 36,000 VERIFIED words) ---
        chunks_36k, verified_36k = _distinct_word_chunks(36000, words_per_chunk=1)
        exact_det = ReasoningLoopDetector(repetitions=12)
        t0 = time.perf_counter()
        t_10k = 0.0
        for idx, chunk in enumerate(chunks_36k, 1):
            exact_det.feed(chunk)
            if idx == 10000:
                t_10k = (time.perf_counter() - t0) * 1000.0
        exact_36k_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        exact_10k_ms = round(t_10k, 2)
        exact_scan_36k_us = measure_us(lambda: exact_det._check_suffix(), 40)

        shadow_det = LongCycleShadowDetector(())
        t0 = time.perf_counter()
        st_10k = 0.0
        for idx, chunk in enumerate(chunks_36k, 1):
            shadow_det.feed(chunk)
            if idx == 10000:
                st_10k = (time.perf_counter() - t0) * 1000.0
        shadow_36k_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        shadow_10k_ms = round(st_10k, 2)
        shadow_scan_36k_us = measure_us(lambda: shadow_det._scan(), 10)

        # --- Subsystem 10: Cache & Pre-Request Diagnostics ---
        probe = CacheBytePrefixProbe(enabled=True, byte_cap=131072)
        sys_64k = "S" * 65536
        msg_64k = [{"role": "system", "content": sys_64k}, {"role": "user", "content": "U" * 65536}]
        t0 = time.perf_counter()
        reg = probe.capture_regions(msg_64k, msg_64k[1:], sys_64k)
        probe.observe(msg_64k, "Agentic native pass 1", reg)
        cache_probe_64k_first_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        t0 = time.perf_counter()
        reg_reuse = probe.capture_regions(msg_64k, msg_64k[1:], sys_64k)
        probe.observe(msg_64k, "Agentic native pass 1", reg_reuse)
        cache_probe_64k_reuse_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        msg_128k = [{"role": "system", "content": "A" * 131072}, {"role": "user", "content": "B" * 131072}]
        t0 = time.perf_counter()
        reg2 = probe.capture_regions(msg_128k, msg_128k[1:], "A" * 131072)
        probe.observe(msg_128k, "Agentic native pass 2", reg2)
        cache_probe_128k_first_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        orch = CacheOrchestrator(jk.CFG)
        cache_orch_64k_us = measure_us(lambda: orch.plan("Agentic native pass 1", "mock-qwen", msg_64k), max(40, iterations))
        stab = Stage1CacheStabilizer(enabled=True)
        stab.apply(stage="Agentic native pass 1", turn_id="t1", messages=msg_64k, tool_continuation=False, eligible=True)
        cache_stab_64k_us = measure_us(
            lambda: stab.apply(stage="Agentic native pass 1", turn_id="t1", messages=msg_64k, tool_continuation=True, eligible=True),
            max(100, iterations * 2),
        )

        # --- Subsystem 11: Agentic Forensic SQLite Journal (Full Turn Lifecycle) ---
        journal = AgenticForensicJournal(path=tmp_path / "bench_forensic.sqlite3")
        turn_counter = 0

        def full_forensic_turn():
            nonlocal turn_counter
            turn_counter += 1
            tid = f"jack-turn-{turn_counter:032x}"
            a1 = f_attempt_id()
            a2 = f_attempt_id()
            req_h = f_sha256(f"user-{turn_counter}")
            journal.begin(tid, req_h, a1)
            a1_h = journal.freeze(tid, a1, "Frozen Stage 1 answer.")
            journal.stage2(tid, a1, a2, a1_h)
            journal.commit(tid, a2, "Frozen Stage 1 answer.", "Distilled working state.", "")

        forensic_turn_ms = _percentiles([
            val / 1000.0 for val in (
                lambda: [
                    (lambda t0=time.perf_counter(): (full_forensic_turn(), (time.perf_counter() - t0) * 1_000_000.0)[1])()
                    for _ in range(10)
                ]
            )()
        ])

        report = {
            "canary_count_configured": canary_count,
            "canary_count_effective": canary_policy.canaries.count,
            "canary_required_window": canary_policy.canaries.required_window,
            "phase9b_inventory": {
                "selected_sources": len(selected_sources),
                "selected_sources_bytes": p9b_sources_total_bytes,
                "overlap_with_phase8": p9b_overlap_with_p8,
                "phase8_sources": len(source_auth.baseline.components),
                "phase8_sources_bytes": p8_sources_total_bytes,
                "selected_slots": len(selected_slots),
                "compiled_shape_plan_entries": len(code_guard._sealed_shape_plans) if candidate else None,
                "selected_modules": len(selected_modules),
                "selected_holders": len(selected_holders),
                "selected_routes": len(selected_routes),
                "selected_handlers": len(selected_handlers),
                "sealed_code_transcript_entries": len(code_guard._sealed_code_transcripts),
                "sealed_code_transcript_bytes": transcript_bytes,
                "phase10c_canary_cells": len(canary_labels),
                "phase10c_credential_cells": len(cred_labels),
            },
            "timings_us": {
                "phase9b_verify_model_authority_total": p9b_total,
                "phase9b_sources_disk_only": p9b_disk,
                "phase9b_slots_only": p9b_slots_us,
                "phase9b_exception_handlers_only": p9b_handlers_us,
                "phase9b_route_table_only": p9b_routes_us,
                "phase9b_modules_holders_only": p9b_mod_hold_us,
                "phase9b_verify_observation": p9b_observation,
                "phase9b_verify_executor": p9b_executor,
                "phase8_verify_authority_boundary": p8_boundary,
                "phase8_admit_per_chunk": p8_admit_us,
                "phase10c_canary_all_cells": p10_canary_all,
                "phase10c_canary_single_digest": p10_canary_single,
                "phase10c_credential_all_cells": p10_cred_all,
                "phase10c_credential_single_digest": p10_cred_single,
                "phase10c_path_verify": p10_path_us,
                "phase10_dynamic_pending_50kb": p10_dynamic_50k_us,
                "phase4_5_raw_structured_read": p4_raw_structured_us,
                "phase4_5_raw_bash_ls": p4_raw_bash_us,
                "phase7_guard_model_payload_64kb": p7_input_64k_us,
                "phase11_privacy_redact_clean_log": p11_redact_us,
                "phase11_privacy_permits_2kb": p11_diag_2k_us,
                "canary_detector_4char_delta": canary_delta_us,
                "canary_detector_25kb_commit": canary_25k_us,
                "reserved_marker_filter_plain": marker_plain_us,
                "reserved_marker_filter_html": marker_html_us,
                "evidence_guard_sse_json_roundtrip": sse_roundtrip_us,
                "generation_budget_observe": budget_observe_us,
                "scheduling_create_task_wait_per_chunk_mean_us": sched_task_us,
                "scheduling_queue_get_nowait_per_chunk_mean_us": sched_queue_us,
                "reasoning_loop_single_scan_at_36k_words": exact_scan_36k_us,
                "long_cycle_shadow_single_scan_at_36k_words": shadow_scan_36k_us,
                "cache_orchestrator_plan_64kb": cache_orch_64k_us,
                "stage1_cache_stabilizer_64kb": cache_stab_64k_us,
            },
            "timings_ms": {
                "cache_byte_prefix_probe_64k_first": cache_probe_64k_first_ms,
                "cache_byte_prefix_probe_64k_reuse": cache_probe_64k_reuse_ms,
                "cache_byte_prefix_probe_128k_first": cache_probe_128k_first_ms,
                "reasoning_loop_feed_10k_words": exact_10k_ms,
                "reasoning_loop_feed_36k_words": exact_36k_ms,
                "long_cycle_shadow_feed_10k_words": shadow_10k_ms,
                "long_cycle_shadow_feed_36k_words": shadow_36k_ms,
                "forensic_sqlite_full_turn_lifecycle": forensic_turn_ms,
            },
            "verified_words_exercised": verified_36k,
        }
        print(json.dumps(report))
        return 0


# ---------------------------------------------------------------------------
# OS Process Counters (CPU, RSS, Windows ReadOperationCount / ReadTransferCount)
# ---------------------------------------------------------------------------


def _proc_counters(pid: int) -> Dict[str, Optional[float]]:
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes

            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            PROCESS_VM_READ = 0x0010

            class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
                _fields_ = [
                    ("cb", wintypes.DWORD),
                    ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t),
                ]

            class IO_COUNTERS(ctypes.Structure):
                _fields_ = [
                    ("ReadOperationCount", ctypes.c_uint64),
                    ("WriteOperationCount", ctypes.c_uint64),
                    ("OtherOperationCount", ctypes.c_uint64),
                    ("ReadTransferCount", ctypes.c_uint64),
                    ("WriteTransferCount", ctypes.c_uint64),
                    ("OtherTransferCount", ctypes.c_uint64),
                ]

            k32 = ctypes.WinDLL("kernel32", use_last_error=True)
            psapi = ctypes.WinDLL("psapi", use_last_error=True)
            k32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
            k32.OpenProcess.restype = wintypes.HANDLE
            k32.CloseHandle.argtypes = (wintypes.HANDLE,)
            k32.CloseHandle.restype = wintypes.BOOL
            k32.GetProcessTimes.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.FILETIME), ctypes.POINTER(wintypes.FILETIME), ctypes.POINTER(wintypes.FILETIME), ctypes.POINTER(wintypes.FILETIME))
            k32.GetProcessTimes.restype = wintypes.BOOL
            psapi.GetProcessMemoryInfo.argtypes = (wintypes.HANDLE, ctypes.POINTER(PROCESS_MEMORY_COUNTERS), wintypes.DWORD)
            psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
            k32.GetProcessIoCounters.argtypes = (wintypes.HANDLE, ctypes.POINTER(IO_COUNTERS))
            k32.GetProcessIoCounters.restype = wintypes.BOOL
            handle = k32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_VM_READ, False, pid)
            if not handle:
                return {"cpu_seconds": None, "rss_mb": None, "read_ops": None, "read_bytes": None}
            try:
                creation, exit_t, kernel_t, user_t = (
                    wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
                )
                cpu = None
                if k32.GetProcessTimes(handle, ctypes.byref(creation), ctypes.byref(exit_t),
                                       ctypes.byref(kernel_t), ctypes.byref(user_t)):
                    k = (kernel_t.dwHighDateTime << 32) | kernel_t.dwLowDateTime
                    u = (user_t.dwHighDateTime << 32) | user_t.dwLowDateTime
                    cpu = round((k + u) / 10_000_000.0, 4)
                pmc = PROCESS_MEMORY_COUNTERS()
                pmc.cb = ctypes.sizeof(pmc)
                rss = None
                if psapi.GetProcessMemoryInfo(handle, ctypes.byref(pmc), pmc.cb):
                    rss = round(pmc.WorkingSetSize / (1024 * 1024), 2)
                io = IO_COUNTERS()
                read_ops = read_bytes = None
                if k32.GetProcessIoCounters(handle, ctypes.byref(io)):
                    read_ops = int(io.ReadOperationCount)
                    read_bytes = int(io.ReadTransferCount)
                return {"cpu_seconds": cpu, "rss_mb": rss, "read_ops": read_ops, "read_bytes": read_bytes}
            finally:
                k32.CloseHandle(handle)
        except Exception:
            return {"cpu_seconds": None, "rss_mb": None, "read_ops": None, "read_bytes": None}
    return {"cpu_seconds": None, "rss_mb": None, "read_ops": None, "read_bytes": None}


def _counter_delta(before: Dict[str, Any], after: Dict[str, Any]) -> Dict[str, Any]:
    def diff(key: str, digits: Optional[int] = None):
        a, b = before.get(key), after.get(key)
        if a is None or b is None:
            return None
        val = b - a
        return round(val, digits) if digits is not None else int(val)

    return {
        "cpu_seconds": diff("cpu_seconds", 4),
        "rss_mb": after.get("rss_mb"),
        "read_ops": diff("read_ops"),
        "read_bytes": diff("read_bytes"),
    }


async def _wait_http_ready(url: str, headers: Optional[Dict[str, str]] = None, timeout: float = 25.0) -> None:
    import httpx

    deadline = time.perf_counter() + timeout
    async with httpx.AsyncClient(timeout=2.0) as client:
        while time.perf_counter() < deadline:
            try:
                r = await client.get(url, headers=headers or {})
                if r.status_code == 200:
                    return
            except Exception:
                pass
            await asyncio.sleep(0.1)
    raise RuntimeError(f"Server did not become ready at {url} within {timeout}s")


async def _stream_chat_request(
    base_url: str,
    api_key: Optional[str],
    messages: List[Dict[str, Any]],
    *,
    tools: Optional[List[Dict[str, Any]]] = None,
    endpoint: str = "/v1/chat/completions",
) -> Dict[str, Any]:
    import httpx

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    if endpoint == "/v1/responses":
        body: Dict[str, Any] = {
            "model": "jack-kernel",
            "input": [{"type": "message", "role": m["role"], "content": m["content"]} for m in messages if m["role"] == "user"],
            "stream": True,
        }
    else:
        body = {"model": "jack-kernel", "messages": messages, "stream": True}
        if tools is not None:
            body["tools"] = tools

    t_start = time.perf_counter()
    t_first_token = None
    inter_chunk_ms: List[float] = []
    last_chunk_t = None
    sse_frames = 0
    reasoning_parts: List[str] = []
    content_parts: List[str] = []
    tool_calls_out: Dict[int, Dict[str, Any]] = {}
    terminal_reason = None
    saw_done = False
    responses_completed = False

    async with httpx.AsyncClient(timeout=600.0) as client:
        async with client.stream("POST", f"{base_url}{endpoint}", headers=headers, json=body) as resp:
            if resp.status_code != 200:
                detail = (await resp.aread()).decode("utf-8", "replace")
                raise RuntimeError(f"HTTP {resp.status_code} from {base_url}{endpoint}: {detail[:500]}")
            async for line in resp.aiter_lines():
                if not line or not line.startswith("data:"):
                    continue
                raw = line[5:].strip()
                if raw == "[DONE]":
                    saw_done = True
                    continue
                if not raw:
                    continue
                now = time.perf_counter()
                obj = json.loads(raw)
                sse_frames += 1

                if endpoint == "/v1/responses":
                    ev_type = obj.get("type", "")
                    if ev_type in ("response.failed", "response.incomplete", "error"):
                        raise RuntimeError(f"Responses stream failed: {ev_type}")
                    if ev_type == "response.completed":
                        responses_completed = True
                    if ev_type == "response.reasoning_text.delta":
                        txt = str(obj.get("delta") or "")
                        if txt:
                            if t_first_token is None:
                                t_first_token = now
                            if last_chunk_t is not None:
                                inter_chunk_ms.append((now - last_chunk_t) * 1000.0)
                            last_chunk_t = now
                            reasoning_parts.append(txt)
                    elif ev_type == "response.output_text.delta":
                        txt = str(obj.get("delta") or "")
                        if txt:
                            if t_first_token is None:
                                t_first_token = now
                            if last_chunk_t is not None:
                                inter_chunk_ms.append((now - last_chunk_t) * 1000.0)
                            last_chunk_t = now
                            content_parts.append(txt)
                    continue

                choices = obj.get("choices") or []
                if not choices:
                    continue
                if choices[0].get("finish_reason"):
                    terminal_reason = choices[0]["finish_reason"]
                delta = choices[0].get("delta") or {}
                r_txt = delta.get("reasoning_content") or delta.get("reasoning") or ""
                c_txt = delta.get("content") or ""
                if r_txt or c_txt:
                    if t_first_token is None:
                        t_first_token = now
                    if last_chunk_t is not None:
                        inter_chunk_ms.append((now - last_chunk_t) * 1000.0)
                    last_chunk_t = now
                    if r_txt:
                        reasoning_parts.append(str(r_txt))
                    if c_txt:
                        content_parts.append(str(c_txt))
                for tc in delta.get("tool_calls") or []:
                    idx = int(tc.get("index", 0))
                    acc = tool_calls_out.setdefault(idx, {"id": "", "type": "function", "function": {"name": "", "arguments": ""}})
                    if tc.get("id"):
                        acc["id"] = str(tc["id"])
                    fn = tc.get("function") or {}
                    if fn.get("name"):
                        acc["function"]["name"] += str(fn["name"])
                    if fn.get("arguments"):
                        acc["function"]["arguments"] += str(fn["arguments"])

    if endpoint == "/v1/responses":
        if not responses_completed:
            raise RuntimeError("Incomplete Responses stream: no response.completed")
    elif not saw_done or terminal_reason not in ("stop", "tool_calls"):
        raise RuntimeError(f"Incomplete Chat Completions stream: done={saw_done}, finish={terminal_reason!r}")
    t_end = time.perf_counter()
    reasoning_text = "".join(reasoning_parts)
    content_text = "".join(content_parts)
    total_elapsed = t_end - t_start
    stream_elapsed = (t_end - t_first_token) if t_first_token is not None else total_elapsed
    return {
        "client_start_monotonic": t_start,
        "client_end_monotonic": t_end,
        "ttft_ms": round(((t_first_token or t_end) - t_start) * 1000.0, 2),
        "total_elapsed_s": round(total_elapsed, 4),
        "stream_elapsed_s": round(stream_elapsed, 4),
        "sse_frames": sse_frames,
        "reasoning_words": len(re.findall(r"\S+", reasoning_text)),
        "content_words": len(re.findall(r"\S+", content_text)),
        "reasoning_chars": len(reasoning_text),
        "content_chars": len(content_text),
        "inter_chunk_ms": _percentiles(inter_chunk_ms),
        "tool_calls": [tool_calls_out[i] for i in sorted(tool_calls_out)],
        "received_content": content_text,
        "received_reasoning": reasoning_text,
        "terminal_reason": terminal_reason,
    }


def _require_mock_output(result, *, content_chunks, reasoning_words=0):
    expected_content = "".join(f"tok{i:04d} " for i in range(content_chunks))
    expected_reasoning = "".join(f"w{i:06d} " for i in range(reasoning_words))
    if result["received_content"] != expected_content or result["received_reasoning"] != expected_reasoning:
        raise RuntimeError("Mock stream payload mismatch; throughput must not be reported for incomplete or altered output")
    if result["tool_calls"]:
        raise RuntimeError("Unexpected tool call in mock text workload")


# Test-only observation of the actual Uvicorn event loop. No Jack source,
# registered route, guard, policy, or release boundary is replaced.
_LAG_PERIOD_S = 0.010
_LAG_CAPACITY = 120000


def _run_lag_server(report_path: Path) -> int:
    import mmap
    import runpy
    import struct
    import uvicorn

    original_serve = uvicorn.Server.serve
    with report_path.open("w+b") as backing:
        backing.truncate(8 + 16 * _LAG_CAPACITY)
        with mmap.mmap(backing.fileno(), 0, access=mmap.ACCESS_WRITE) as samples:
            async def measured_serve(server, *args, **kwargs):
                loop = asyncio.get_running_loop()
                count = 0
                handle = None

                def sample(deadline):
                    nonlocal count, handle
                    if count >= _LAG_CAPACITY:
                        return
                    now = loop.time()
                    struct.pack_into("<dd", samples, 8 + 16 * count,
                                     time.perf_counter(), max(0.0, now - deadline) * 1000.0)
                    count += 1
                    struct.pack_into("<Q", samples, 0, count)
                    # No catch-up burst and no synchronous disk writes in the callback.
                    next_deadline = now + _LAG_PERIOD_S
                    handle = loop.call_at(next_deadline, sample, next_deadline)

                deadline = loop.time() + _LAG_PERIOD_S
                handle = loop.call_at(deadline, sample, deadline)
                try:
                    return await original_serve(server, *args, **kwargs)
                finally:
                    if handle is not None:
                        handle.cancel()

            uvicorn.Server.serve = measured_serve
            try:
                entrypoint = REPO_ROOT / "jack_secure_entrypoint.py"
                sys.argv = [str(entrypoint), "--serve"]
                runpy.run_path(str(entrypoint), run_name="__main__")
            finally:
                uvicorn.Server.serve = original_serve
    return 0


def _read_lag_samples(report_path: Path, start: float, end: float) -> Dict[str, Any]:
    import struct

    raw = report_path.read_bytes()
    count, = struct.unpack_from("<Q", raw, 0)
    if not 0 < count < _LAG_CAPACITY or 8 + 16 * count > len(raw):
        raise RuntimeError("Event-loop probe has missing, invalid or saturated samples")
    selected = []
    for index in range(count):
        timestamp, delay = struct.unpack_from("<dd", raw, 8 + 16 * index)
        if start <= timestamp <= end:
            selected.append(delay)
    if not selected:
        raise RuntimeError("No server event-loop timer samples in measured request interval")
    return _percentiles(selected)


def _spawn_jack_server(
    *,
    jack_port: int,
    mock_port: int,
    tmp_dir: Path,
    secured: bool,
    reasoning_level: str = "x-high",
    agentic_profile: str = "balanced",
    canary_count: int = 1,
    cache_byte_diag: Optional[str] = None,
    max_concurrent: int = 1,
    lag_report: Optional[Path] = None,
    forensic_archive_mode: str = "off",
) -> Tuple[subprocess.Popen, str]:
    api_key = "bench-jack-api-key-0123456789abcdef"
    env = os.environ.copy()
    env.update({
        "JACK_HOST": "127.0.0.1",
        "JACK_PORT": str(jack_port),
        "JACK_PORT_FALLBACK": "0",
        "JACK_API_KEY": api_key,
        "JACK_BACKEND_PROFILE": "custom",
        "JACK_BACKEND_BASE_URL": f"http://127.0.0.1:{mock_port}/v1",
        "JACK_BACKEND_MODEL": "mock-qwen",
        "JACK_REASONING_LEVEL": reasoning_level,
        "JACK_AGENTIC_PROFILE": agentic_profile,
        "JACK_CONTEXT_MONITOR": "0",
        "JACK_FORENSIC_ARCHIVE_MODE": forensic_archive_mode,
        "JACK_FORENSIC_ARCHIVE_DIR": str(tmp_dir / f"archive_{jack_port}"),
        "JACK_MAX_CONCURRENT": str(max_concurrent),
        "JACK_LOG_LEVEL": "WARNING",
        "JACK_CACHE_PREFIX_BYTE_DIAGNOSTICS": (cache_byte_diag if cache_byte_diag is not None
                                               else ("0" if os.environ.get("JACK_AUDIT4_CANDIDATE") == "1" else "1")),
        "JACK_CANARY_POLICY_JSON": _build_canary_policy_json(canary_count),
        "JACK_RUNTIME_REGISTRY_DIR": str(tmp_dir / f"runtimes_{jack_port}"),
        "JACK_AUTHORITY_LEDGER_DIR": str(tmp_dir / f"ledger_{jack_port}"),
        "JACK_AGENTIC_FORENSIC_DB": str(tmp_dir / f"forensic_{jack_port}.sqlite3"),
    })
    if lag_report is not None:
        if not secured:
            raise ValueError("Event-loop instrumentation requires secured Jack")
        cmd = [sys.executable, str(Path(__file__).resolve()), "--repo", str(REPO_ROOT), "--worker", "lag-server", "--lag-report", str(lag_report)]
    elif secured:
        cmd = [sys.executable, str(REPO_ROOT / "jack_secure_entrypoint.py"), "--serve"]
    else:
        cmd = [sys.executable, str(REPO_ROOT / "jack_kernel.py"), "--serve", "--unsecured-test-serve"]
    with (tmp_dir / f"jack_{jack_port}.stderr.log").open("wb") as log:
        proc = subprocess.Popen(cmd, env=env, cwd=str(REPO_ROOT), stdout=subprocess.DEVNULL, stderr=log)
    return proc, api_key


async def _fetch_mock_stats(mock_port: int) -> Dict[str, Any]:
    import httpx
    async with httpx.AsyncClient(timeout=5.0) as client:
        r = await client.get(f"http://127.0.0.1:{mock_port}/bench/stats")
        return r.json()


async def _run_suite(args: argparse.Namespace) -> Dict[str, Any]:
    git_info = _git_metadata(args.candidate_commit or TARGET_COMMIT)
    print("=== STEP 0 QUALIFICATION TARGET ===", flush=True)
    print(f"  Target commit : {git_info['target_commit']}", flush=True)
    print(f"  Actual HEAD   : {git_info['actual_head']} (match={git_info['matches_target_commit']})", flush=True)
    print(f"  Tracked clean : {git_info['production_tree_clean']} (modified={git_info['tracked_modified_files']})", flush=True)
    if args.candidate_commit:
        if (git_info["actual_head"] != args.candidate_commit or not git_info["production_tree_clean"]):
            raise RuntimeError("Candidate qualification requires the exact clean requested commit")
        if args.compare_unsecured:
            raise RuntimeError("Candidate qualification uses only secured endpoints")
        os.environ["JACK_AUDIT4_CANDIDATE"] = "1"
    elif not args.allow_other_commit:
        if not git_info["matches_target_commit"]:
            raise RuntimeError(
                f"HEAD ({git_info['actual_head']}) does not match required target commit {TARGET_COMMIT}. "
                "Pass --allow-other-commit only when comparing post-fix commits."
            )
        if not git_info["production_tree_clean"]:
            raise RuntimeError(
                f"Tracked production files are modified: {git_info['tracked_modified_files']}. "
                "Step 0 baseline must run on unmodified production code."
            )

    results: Dict[str, Any] = {
        "schema": ("jack.audit4.candidate_qualification.v1" if args.candidate_commit
                   else "jack.step0.streaming_qualification.v3"),
        "complete": False,
        "workload_errors": {},
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "git": git_info,
        "python_version": sys.version,
        "platform": sys.platform,
        "throughput_units": "Synthetic backend text deltas per second (not tokenizer-measured tokens); W2 uses words/sec",
        "limitations": ["Pi rendering not measured", "Event-loop timer drift uses separate test-only Uvicorn serve instrumentation; compare matched uninstrumented control, not production telemetry", "W4 verifies public memory and A1 plus backend stage sequence; does not independently measure durable journal commit latency", "Windows process read counters include non-disk reads"],
        "quick_mode": bool(args.quick),
        "microbenchmarks": {},
        "end_to_end": {},
    }

    def checkpoint():
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    def record_failure(label, exc):
        results["workload_errors"][label] = f"{type(exc).__name__}: {exc}"
        print(f"  FAILED {label}: {type(exc).__name__}: {exc}", flush=True)
        checkpoint()

    checkpoint()
    _check_mock_tool_frontier()
    # --- PART 1: Granular Per-Subsystem Micro-Benchmarks ---
    canary_levels = [1, 16] if args.quick else [1, 16, 64]
    iters = 30 if args.quick else 80
    print("\n=== PART 1: GRANULAR SUBSYSTEM MICRO-BENCHMARKS (SECURED STACK) ===", flush=True)
    for count in canary_levels:
        proc = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--repo", str(REPO_ROOT), "--worker", "microbench",
             "--canary-count", str(count), "--iterations", str(iters)],
            cwd=str(REPO_ROOT), capture_output=True, text=True, check=True,
        )
        data = json.loads(proc.stdout.strip().splitlines()[-1])
        results["microbenchmarks"][f"canaries_{count}"] = data
        checkpoint()
        t_us = data["timings_us"]
        t_ms = data["timings_ms"]
        inv = data["phase9b_inventory"]
        print(
            f"  [canaries={count:2d} (eff={data['canary_count_effective']:2d}, win={data['canary_required_window']:3d})] "
            f"Phase9B total={t_us['phase9b_verify_model_authority_total']['p50']:8.1f} us "
            f"(disk={t_us['phase9b_sources_disk_only']['p50']:7.1f} us, "
            f"slots={t_us['phase9b_slots_only']['p50']:7.1f} us, "
            f"handlers={t_us['phase9b_exception_handlers_only']['p50']:6.1f} us, "
            f"routes={t_us['phase9b_route_table_only']['p50']:5.1f} us)",
            flush=True,
        )
        print(
            f"                 Phase10C canary(3x)={t_us['phase10c_canary_all_cells']['p50']:7.1f} us "
            f"(1x={t_us['phase10c_canary_single_digest']['p50']:6.1f} us) | "
            f"CanaryDet 4ch={t_us['canary_detector_4char_delta']['p50']:5.1f} us, "
            f"25KB={t_us['canary_detector_25kb_commit']['p50']:7.1f} us",
            flush=True,
        )
        if count == canary_levels[0]:
            print(
                f"                 Inventory: P9B sources={inv['selected_sources']} ({inv['selected_sources_bytes']:,} B, "
                f"overlap_with_P8={len(inv['overlap_with_phase8'])}), P8 sources={inv['phase8_sources']} ({inv['phase8_sources_bytes']:,} B), "
                f"slots={inv['selected_slots']}, transcripts={inv['sealed_code_transcript_entries']} ({inv['sealed_code_transcript_bytes']:,} B)",
                flush=True,
            )
            print(
                f"                 Phase8: boundary={t_us['phase8_verify_authority_boundary']['p50']:.1f} us, "
                f"admit={t_us['phase8_admit_per_chunk']['p50']:.2f} us | "
                f"Phase9B obs={t_us['phase9b_verify_observation']['p50']:.1f} us, "
                f"exec={t_us['phase9b_verify_executor']['p50']:.1f} us",
                flush=True,
            )
            print(
                f"                 Phase10C cred(6x)={t_us['phase10c_credential_all_cells']['p50']:.1f} us "
                f"(1x={t_us['phase10c_credential_single_digest']['p50']:.1f} us) | "
                f"path={t_us['phase10c_path_verify']['p50']:.1f} us | "
                f"DynamicPending(50KB)={t_us['phase10_dynamic_pending_50kb']['p50']:.1f} us",
                flush=True,
            )
            print(
                f"                 Phase7 payload(64KB)={t_us['phase7_guard_model_payload_64kb']['p50']:.1f} us | "
                f"SSE JSON rt={t_us['evidence_guard_sse_json_roundtrip']['p50']:.1f} us | "
                f"Sched task+wait={t_us['scheduling_create_task_wait_per_chunk_mean_us']:.1f} us vs "
                f"queue={t_us['scheduling_queue_get_nowait_per_chunk_mean_us']:.1f} us",
                flush=True,
            )
            print(
                f"                 CacheBytePrefixProbe: 64KB first={t_ms['cache_byte_prefix_probe_64k_first']:.1f} ms, "
                f"reuse={t_ms['cache_byte_prefix_probe_64k_reuse']:.1f} ms, "
                f"128KB first={t_ms['cache_byte_prefix_probe_128k_first']:.1f} ms | "
                f"SQLite forensic turn={t_ms['forensic_sqlite_full_turn_lifecycle']['p50']:.2f} ms",
                flush=True,
            )
            print(
                f"                 LoopDetector (36,000 words): 10k={t_ms['reasoning_loop_feed_10k_words']:.1f} ms, "
                f"36k={t_ms['reasoning_loop_feed_36k_words']:.1f} ms (scan@36k={t_us['reasoning_loop_single_scan_at_36k_words']['p50']:.1f} us)",
                flush=True,
            )
            print(
                f"                 LongCycleShadow (36,000 words): 10k={t_ms['long_cycle_shadow_feed_10k_words']:.1f} ms, "
                f"36k={t_ms['long_cycle_shadow_feed_36k_words']:.1f} ms (scan@36k={t_us['long_cycle_shadow_single_scan_at_36k_words']['p50']:.1f} us)",
                flush=True,
            )

    # --- PART 2: End-to-End Loopback Streaming Qualification ---
    print("\n=== PART 2: END-TO-END STREAMING THROUGHPUT & OS I/O QUALIFICATION ===", flush=True)
    with tempfile.TemporaryDirectory(prefix="jack_e2e_qual_") as tmp_str:
        tmp_dir = Path(tmp_str)
        mock_port = _free_port()
        mock_proc = subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()), "--repo", str(REPO_ROOT), "--worker", "mock-backend", "--port", str(mock_port)],
            cwd=str(REPO_ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        try:
            await _wait_http_ready(f"http://127.0.0.1:{mock_port}/v1/models")
            mock_url = f"http://127.0.0.1:{mock_port}"

            rates = ([100, 300, 0] if args.quick else [50, 100, 200, 300, 500, 0])
            if args.candidate_commit and not args.quick:
                rates.insert(-1, 1000)
            w1_tokens = 300 if args.quick else 1000
            w1_results: Dict[str, Any] = {}
            results["end_to_end"]["W1_throughput"] = w1_results

            async def run_w1_on(label: str, url: str, api_key: Optional[str], pid: Optional[int],
                                *, endpoint: str = "/v1/chat/completions") -> Dict[str, Any]:
                out = {}
                w1_results[label] = out
                schedule = [(rate, 1) for rate in rates]
                if args.candidate_commit and not args.quick:
                    schedule.extend((rate, 2) for rate in (300, 500, 1000))
                for rate, repeat in schedule:
                    req_id = f"w1_{label}_{rate}_{repeat}" if args.candidate_commit else f"w1_{label}_{rate}"
                    spec = {"req_id": req_id, "rate_tps": rate, "reasoning_words": 0, "content_tokens": w1_tokens}
                    before = _proc_counters(pid) if pid else {}
                    res = await _stream_chat_request(
                        url, api_key, [{"role": "user", "content": f"BENCH_SPEC={json.dumps(spec)}"}],
                        endpoint=endpoint,
                    )
                    after = _proc_counters(pid) if pid else {}
                    deltas = _counter_delta(before, after) if pid else {}
                    _require_mock_output(res, content_chunks=w1_tokens)
                    tps = round(w1_tokens / max(1e-6, res["stream_elapsed_s"]), 1)
                    key = "burst" if rate == 0 else f"{rate}_tps"
                    if repeat > 1:
                        key += f"_repeat_{repeat}"
                    out[key] = {
                        "target_tps": rate,
                        "repeat": repeat,
                        "endpoint": endpoint,
                        "achieved_tps": tps,
                        "client_total_elapsed_s": res["total_elapsed_s"],
                        "ttft_ms": res["ttft_ms"],
                        "stream_elapsed_s": res["stream_elapsed_s"],
                        "sse_frames": res["sse_frames"],
                        "inter_chunk_ms": res["inter_chunk_ms"],
                        "server_counters": deltas,
                    }
                    checkpoint()
                    print(
                        f"  W1 [{label:14s}] target={key:7s} -> achieved={tps:7.1f} tok/s | "
                        f"TTFT={res['ttft_ms']:7.1f} ms | p95_chunk={res['inter_chunk_ms']['p95']:6.2f} ms | "
                        f"cpu={deltas.get('cpu_seconds')}s | read_ops={deltas.get('read_ops')}",
                        flush=True,
                    )
                return out

            if not args.candidate_commit:
                w1_results["direct_backend"] = await run_w1_on("direct", mock_url, None, None)

            sec_port = _free_port()
            sec_proc, sec_key = _spawn_jack_server(
                jack_port=sec_port, mock_port=mock_port, tmp_dir=tmp_dir,
                secured=True, reasoning_level="x-high", canary_count=1,
            )
            try:
                await _wait_http_ready(f"http://127.0.0.1:{sec_port}/health", headers={"Authorization": f"Bearer {sec_key}"})
                sec_url = f"http://127.0.0.1:{sec_port}"
                w1_results["secured_jack"] = await run_w1_on("secured_jack", sec_url, sec_key, sec_proc.pid)
                if args.candidate_commit:
                    await run_w1_on("secured_x_high_responses", sec_url, sec_key, sec_proc.pid,
                                    endpoint="/v1/responses")

                # W2a (10,000 verified completed words) and W2b (36,000 verified completed words)
                w2_results = {}
                results["end_to_end"]["W2_long_reasoning_words"] = w2_results
                for tag, word_target in (("W2a_10k_words", 10000), ("W2b_36k_words", 36000)):
                    req_id = f"{tag}_secured"
                    spec = {
                        "req_id": req_id,
                        "rate_tps": 0,
                        "reasoning_words": word_target,
                        "content_tokens": 50,
                        "words_per_chunk": args.w2_words_per_chunk,
                    }
                    before = _proc_counters(sec_proc.pid)
                    res = await _stream_chat_request(
                        sec_url, sec_key, [{"role": "user", "content": f"BENCH_SPEC={json.dumps(spec)}"}]
                    )
                    after = _proc_counters(sec_proc.pid)
                    deltas = _counter_delta(before, after)
                    _require_mock_output(res, content_chunks=50, reasoning_words=word_target)
                    if res["reasoning_words"] < word_target:
                        raise RuntimeError(f"{tag} did not exceed word threshold: {res['reasoning_words']} < {word_target}")
                    w2_results[tag] = {
                        "target_words": word_target,
                        "verified_words_received": res["reasoning_words"],
                        "words_per_chunk": args.w2_words_per_chunk,
                        "ttft_ms": res["ttft_ms"],
                        "stream_elapsed_s": res["stream_elapsed_s"],
                        "words_per_sec": round(res["reasoning_words"] / max(1e-6, res["stream_elapsed_s"]), 1),
                        "inter_chunk_ms": res["inter_chunk_ms"],
                        "server_counters": deltas,
                    }
                    checkpoint()
                    print(
                        f"  {tag:14s} [secured_jack] words={res['reasoning_words']:6d} | "
                        f"elapsed={res['stream_elapsed_s']:6.2f}s | {w2_results[tag]['words_per_sec']:8.1f} words/s | "
                        f"max_chunk={res['inter_chunk_ms']['max']:6.1f} ms | read_ops={deltas.get('read_ops')}",
                        flush=True,
                    )
                results["end_to_end"]["W2_long_reasoning_words"] = w2_results

                try:
                    # W3: 3/5 sequential structured tool rounds; 24/50 KiB submitted results.
                    # Actual model-facing history can be smaller because Jack retires consumed protocol.
                    tools = [{"type": "function", "function": {
                        "name": "read",
                        "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]},
                    }}]
                    w3_count = 3 if args.quick else 5
                    w3_result_size = 8192 if args.quick else 10240
                    w3_spec = {"req_id": "w3_tools", "rate_tps": 0, "tool_rounds": w3_count, "content_tokens": 32}
                    w3_messages: List[Dict[str, Any]] = [{"role": "user", "content": f"BENCH_SPEC={json.dumps(w3_spec)}"}]
                    w3_round_ms: List[float] = []
                    w3_ids = []
                    for round_idx in range(w3_count + 1):
                        t0 = time.perf_counter()
                        res = await _stream_chat_request(sec_url, sec_key, w3_messages, tools=tools)
                        w3_round_ms.append(round((time.perf_counter() - t0) * 1000.0, 2))
                        if round_idx == w3_count:
                            _require_mock_output(res, content_chunks=32)
                            break
                        if len(res["tool_calls"]) != 1 or res["terminal_reason"] != "tool_calls":
                            raise RuntimeError(f"W3 missing authorized tool call in round {round_idx}: terminal={res['terminal_reason']!r}, calls={res['tool_calls']!r}, content={res['received_content'][:240]!r}")
                        call = res["tool_calls"][0]
                        if call["id"] != f"bench_call_w3_tools_{round_idx}" or call["id"] in w3_ids:
                            raise RuntimeError(f"W3 unexpected or reused tool identity: {call['id']!r}")
                        w3_ids.append(call["id"])
                        if call["function"]["name"] != "read" or json.loads(call["function"]["arguments"]) != {"path": f"file_{round_idx}.txt"}:
                            raise RuntimeError(f"W3 unexpected tool call in round {round_idx}")
                        w3_messages.append({"role": "assistant", "content": "", "tool_calls": [call]})
                        w3_messages.append({
                            "role": "tool",
                            "tool_call_id": call["id"],
                            "name": "read",
                            "content": f"file_body_{round_idx} " + ("X" * w3_result_size),
                        })
                    w3_trace = [item for item in (await _fetch_mock_stats(mock_port))["request_trace"] if item["req_id"] == "w3_tools"]
                    if [item["completed_tools"] for item in w3_trace] != list(range(w3_count + 1)):
                        raise RuntimeError(f"W3 backend frontier did not progress exactly once per round: {w3_trace!r}")
                    results["end_to_end"]["W3_tool_rounds"] = {
                        "round_latencies_ms": w3_round_ms,
                        "tool_rounds_completed": len(w3_ids),
                        "tool_call_ids": w3_ids,
                        "submitted_tool_result_bytes": sum(len(m["content"].encode("utf-8")) for m in w3_messages if m["role"] == "tool"),
                        "projected_tool_result_bytes_by_round": [item["projected_tool_result_bytes"] for item in w3_trace],
                        "final_response_verified": True,
                    }
                    print(f"  W3 [secured_jack] tool rounds ms={w3_round_ms}", flush=True)
                except Exception as exc:
                    record_failure("W3_tool_rounds", exc)
                finally:
                    results["mock_backend_stats"] = await _fetch_mock_stats(mock_port)
                    checkpoint()

                try:
                    # W6: /v1/responses reasoning stream amplification
                    w6_chunks = 200 if args.quick else 500
                    w6_spec = {"req_id": "w6_responses", "rate_tps": 0, "reasoning_words": w6_chunks, "content_tokens": 20, "words_per_chunk": 1}
                    before = _proc_counters(sec_proc.pid)
                    w6_res = await _stream_chat_request(
                        sec_url, sec_key,
                        [{"role": "user", "content": f"BENCH_SPEC={json.dumps(w6_spec)}"}],
                        endpoint="/v1/responses",
                    )
                    after = _proc_counters(sec_proc.pid)
                    w6_deltas = _counter_delta(before, after)
                    _require_mock_output(w6_res, content_chunks=20, reasoning_words=w6_chunks)
                    w6_tps = round((w6_chunks + 20) / max(1e-6, w6_res["stream_elapsed_s"]), 1)
                    results["end_to_end"]["W6_responses_endpoint"] = {
                        "achieved_tps": w6_tps,
                        "ttft_ms": w6_res["ttft_ms"],
                        "stream_elapsed_s": w6_res["stream_elapsed_s"],
                        "sse_frames": w6_res["sse_frames"],
                        "inter_chunk_ms": w6_res["inter_chunk_ms"],
                        "server_counters": w6_deltas,
                    }
                    print(
                        f"  W6 [/v1/responses] achieved={w6_tps:7.1f} tok/s | frames={w6_res['sse_frames']} | "
                        f"p95_chunk={w6_res['inter_chunk_ms']['p95']:6.2f} ms | read_ops={w6_deltas.get('read_ops')}",
                        flush=True,
                    )
                except Exception as exc:
                    record_failure("W6_responses_endpoint", exc)
                finally:
                    results["mock_backend_stats"] = await _fetch_mock_stats(mock_port)
                    checkpoint()

            finally:
                sec_proc.terminate()
                sec_proc.wait(timeout=10)

            if args.candidate_commit:
                off_port = _free_port()
                off_proc, off_key = _spawn_jack_server(
                    jack_port=off_port, mock_port=mock_port, tmp_dir=tmp_dir,
                    secured=True, reasoning_level="off", canary_count=1,
                )
                try:
                    off_url = f"http://127.0.0.1:{off_port}"
                    await _wait_http_ready(f"{off_url}/health", headers={"Authorization": f"Bearer {off_key}"})
                    await run_w1_on("secured_off_chat", off_url, off_key, off_proc.pid)
                    await run_w1_on("secured_off_responses", off_url, off_key, off_proc.pid,
                                    endpoint="/v1/responses")
                finally:
                    off_proc.terminate()
                    off_proc.wait(timeout=10)

            if args.compare_unsecured:
                unsec_port = _free_port()
                unsec_proc, unsec_key = _spawn_jack_server(
                    jack_port=unsec_port, mock_port=mock_port, tmp_dir=tmp_dir,
                    secured=False, reasoning_level="x-high",
                )
                try:
                    await _wait_http_ready(f"http://127.0.0.1:{unsec_port}/health", headers={"Authorization": f"Bearer {unsec_key}"})
                    w1_results["unsecured_jack"] = await run_w1_on("unsecured_jack", f"http://127.0.0.1:{unsec_port}", unsec_key, unsec_proc.pid)
                finally:
                    unsec_proc.terminate()
                    unsec_proc.wait(timeout=10)

            results["end_to_end"]["W1_throughput"] = w1_results

            try:
                # W4: matched diagnostics ON/OFF, fresh server per configuration.
                # Size is submitted ASCII system+initial user text, not model token count.
                # Full runs replay three turns, including one genuine read-tool resume.
                w4_results = {}
                results["end_to_end"]["W4_agentic_ttft"] = w4_results
                for prefix_kib in ([64] if args.quick else [64, 128]):
                    for diag_flag in (("1", "0") if prefix_kib == 64 else ("0", "1")):
                        ag_port = _free_port()
                        ag_proc, ag_key = _spawn_jack_server(
                            jack_port=ag_port, mock_port=mock_port, tmp_dir=tmp_dir,
                            secured=True, reasoning_level="Local Agentic (Preserve Thinking)",
                            agentic_profile="balanced", canary_count=1, cache_byte_diag=diag_flag,
                        )
                        try:
                            ag_url = f"http://127.0.0.1:{ag_port}"
                            await _wait_http_ready(f"{ag_url}/health", headers={"Authorization": f"Bearer {ag_key}"})
                            label = f"{prefix_kib}KiB_byte_probe_{'on' if diag_flag == '1' else 'off'}"
                            turns = []
                            w4_results[label] = {"submitted_initial_prefix_bytes": prefix_kib * 1024, "turns": turns}
                            system_text = "S" * 4096
                            history = [{"role": "system", "content": system_text}]
                            for turn_index in range(1 if args.quick else 3):
                                req_id = f"w4_{prefix_kib}_{diag_flag}_{turn_index}"
                                answer_prefix = f"a4_{req_id}_"
                                tool_rounds = int(turn_index == 1)
                                spec = {"req_id": req_id, "rate_tps": 0, "reasoning_words": 20,
                                        "content_tokens": 20, "content_prefix": answer_prefix,
                                        "tool_rounds": tool_rounds}
                                user_text = f"BENCH_SPEC={json.dumps(spec)}\n"
                                if turn_index == 0:
                                    target = prefix_kib * 1024 - len(system_text) - len(user_text)
                                    user_text += ("context-block " * (target // 14 + 1))[:target]
                                    assert len(system_text.encode()) + len(user_text.encode()) == prefix_kib * 1024
                                else:
                                    user_text += "Continue the synthetic benchmark with the retained history."
                                history.append({"role": "user", "content": user_text})
                                tools = [{"type": "function", "function": {
                                    "name": "read",
                                    "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]},
                                }}] if tool_rounds else None
                                trace_start = len((await _fetch_mock_stats(mock_port))["request_trace"])
                                before = time.perf_counter()
                                first = await _stream_chat_request(ag_url, ag_key, history, tools=tools)
                                res = first
                                if tool_rounds:
                                    if first["terminal_reason"] != "tool_calls" or len(first["tool_calls"]) != 1:
                                        raise RuntimeError(f"W4 did not release the required read call: {first['received_content'][:240]!r}")
                                    call = first["tool_calls"][0]
                                    if call["id"] != f"bench_call_{req_id}_0" or call["function"]["name"] != "read" or json.loads(call["function"]["arguments"]) != {"path": "file_0.txt"}:
                                        raise RuntimeError("W4 released an unexpected tool call")
                                    history.append({"role": "assistant", "content": first["received_content"], "tool_calls": [call]})
                                    history.append({"role": "tool", "tool_call_id": call["id"], "name": "read", "content": "file_body_0 " + "X" * 10240})
                                    res = await _stream_chat_request(ag_url, ag_key, history, tools=tools)
                                trace = (await _fetch_mock_stats(mock_port))["request_trace"][trace_start:]
                                stage1 = [item for item in trace if not item["stage2"]]
                                stage2 = [item for item in trace if item["stage2"]]
                                if len(stage1) != tool_rounds + 1 or any(item["req_id"] != req_id for item in stage1) or len(stage2) != 1 or trace[-1] != stage2[0]:
                                    raise RuntimeError(f"W4 unexpected stage sequence: {trace!r}")
                                if [item["completed_tools"] for item in stage1] != list(range(tool_rounds + 1)):
                                    raise RuntimeError("W4 did not progress through the expected read frontier")
                                if stage2[0]["declared_tool_count"]:
                                    raise RuntimeError("W4 memory stage unexpectedly received tools")
                                expected_a1 = "".join(f"{answer_prefix}{i:04d} " for i in range(20)).strip()
                                expected_memory = "".join(f"mem_{stage2[0]['req_id']}_{i:04d} " for i in range(8)).strip()
                                wire = res["received_content"]
                                if res["terminal_reason"] != "stop" or res["tool_calls"] or expected_memory not in wire or expected_a1 not in wire or wire.index(expected_memory) >= wire.index(expected_a1) or "DEGRADED COMMIT" in res["received_reasoning"]:
                                    raise RuntimeError(f"W4 missing verified memory/A1 commit: {wire[:320]!r}")
                                history.append({"role": "assistant", "content": wire})
                                turn = {
                                    "turn": turn_index + 1, "tool_rounds": tool_rounds,
                                    "first_request_ttft_ms": first["ttft_ms"], "final_request_ttft_ms": res["ttft_ms"],
                                    "total_turn_s": round(time.perf_counter() - before, 4),
                                    "model_facing_message_bytes": [item["projected_messages_json_bytes"] for item in trace],
                                    "memory_and_answer_verified": True,
                                }
                                turns.append(turn)
                                checkpoint()
                                print(f"  W4 [{label} turn={turn_index+1} tools={tool_rounds}] TTFT={first['ttft_ms']:.1f} ms | total_turn={turn['total_turn_s']:.3f}s | memory/A1 verified", flush=True)
                        finally:
                            ag_proc.terminate()
                            ag_proc.wait(timeout=10)
            except Exception as exc:
                record_failure("W4_agentic_ttft", exc)
            finally:
                results["mock_backend_stats"] = await _fetch_mock_stats(mock_port)
                checkpoint()

            # W5: Multi-canary stress (16 vs 64 canaries on W1 burst)
            w5_results = {}
            w5_counts = [16] if args.quick else [16, 64]
            w5_tokens = 250 if args.quick else 500
            for c_count in w5_counts:
                c_port = _free_port()
                c_proc, c_key = _spawn_jack_server(
                    jack_port=c_port, mock_port=mock_port, tmp_dir=tmp_dir,
                    secured=True, reasoning_level="x-high", canary_count=c_count,
                )
                try:
                    await _wait_http_ready(f"http://127.0.0.1:{c_port}/health", headers={"Authorization": f"Bearer {c_key}"})
                    spec = {"req_id": f"w5_c{c_count}", "rate_tps": 0, "reasoning_words": 0, "content_tokens": w5_tokens}
                    res = await _stream_chat_request(
                        f"http://127.0.0.1:{c_port}", c_key,
                        [{"role": "user", "content": f"BENCH_SPEC={json.dumps(spec)}"}],
                    )
                    _require_mock_output(res, content_chunks=w5_tokens)
                    tps = round(w5_tokens / max(1e-6, res["stream_elapsed_s"]), 1)
                    w5_results[f"canaries_{c_count}"] = {
                        "achieved_tps": tps,
                        "ttft_ms": res["ttft_ms"],
                        "inter_chunk_ms": res["inter_chunk_ms"],
                    }
                    print(f"  W5 [canaries={c_count:2d}] burst achieved={tps:7.1f} tok/s | p95_chunk={res['inter_chunk_ms']['p95']:6.2f} ms", flush=True)
                finally:
                    c_proc.terminate()
                    c_proc.wait(timeout=10)
            results["end_to_end"]["W5_multi_canary"] = w5_results

            # W7: Concurrency=2 + active 1.5s /jack/runtime/status telemetry polling
            w7_port = _free_port()
            w7_proc, w7_key = _spawn_jack_server(
                jack_port=w7_port, mock_port=mock_port, tmp_dir=tmp_dir,
                secured=True, reasoning_level="x-high", canary_count=1, max_concurrent=2,
            )
            try:
                await _wait_http_ready(f"http://127.0.0.1:{w7_port}/health", headers={"Authorization": f"Bearer {w7_key}"})
                w7_url = f"http://127.0.0.1:{w7_port}"
                stop_poll = asyncio.Event()
                poll_latencies_ms: List[float] = []

                async def poller():
                    import httpx
                    async with httpx.AsyncClient(timeout=5.0) as client:
                        while not stop_poll.is_set():
                            t0 = time.perf_counter()
                            try:
                                r = await client.get(f"{w7_url}/jack/runtime/status", headers={"Authorization": f"Bearer {w7_key}"})
                                if r.status_code == 200:
                                    poll_latencies_ms.append((time.perf_counter() - t0) * 1000.0)
                            except Exception:
                                pass
                            try:
                                await asyncio.wait_for(stop_poll.wait(), timeout=1.5)
                            except asyncio.TimeoutError:
                                pass

                poll_task = asyncio.create_task(poller())
                w7_tokens = 250 if args.quick else 500
                s1 = {"req_id": "w7_a", "rate_tps": 0, "reasoning_words": 0, "content_tokens": w7_tokens}
                s2 = {"req_id": "w7_b", "rate_tps": 0, "reasoning_words": 0, "content_tokens": w7_tokens}
                r1, r2 = await asyncio.gather(
                    _stream_chat_request(w7_url, w7_key, [{"role": "user", "content": f"BENCH_SPEC={json.dumps(s1)}"}]),
                    _stream_chat_request(w7_url, w7_key, [{"role": "user", "content": f"BENCH_SPEC={json.dumps(s2)}"}]),
                )
                stop_poll.set()
                await poll_task
                _require_mock_output(r1, content_chunks=w7_tokens)
                _require_mock_output(r2, content_chunks=w7_tokens)
                if not poll_latencies_ms:
                    raise RuntimeError("W7 did not record a successful status poll")
                results["end_to_end"]["W7_concurrent_with_telemetry"] = {
                    "stream_a_tps": round(w7_tokens / max(1e-6, r1["stream_elapsed_s"]), 1),
                    "stream_b_tps": round(w7_tokens / max(1e-6, r2["stream_elapsed_s"]), 1),
                    "status_poll_ms": _percentiles(poll_latencies_ms),
                }
                print(
                    f"  W7 [concurrent=2 + status poll] streamA={results['end_to_end']['W7_concurrent_with_telemetry']['stream_a_tps']:.1f} tok/s | "
                    f"streamB={results['end_to_end']['W7_concurrent_with_telemetry']['stream_b_tps']:.1f} tok/s | "
                    f"status_p50={results['end_to_end']['W7_concurrent_with_telemetry']['status_poll_ms']['p50']:.1f} ms",
                    flush=True,
                )
            finally:
                w7_proc.terminate()
                w7_proc.wait(timeout=10)

            # Dedicated same-process event-loop probe with matched uninstrumented
            # controls. Leave the normal W1-W7 measurements uninstrumented.
            try:
                lag_results = []
                results["end_to_end"]["W8_event_loop_lag"] = lag_results
                for concurrency in ([1] if args.quick else [1, 2]):
                    for instrumented in ((False, True) if concurrency == 1 else (True, False)):
                        port = _free_port()
                        lag_path = tmp_dir / f"lag_{port}.bin" if instrumented else None
                        proc, key = _spawn_jack_server(
                            jack_port=port, mock_port=mock_port, tmp_dir=tmp_dir,
                            secured=True, max_concurrent=concurrency, lag_report=lag_path,
                        )
                        try:
                            url = f"http://127.0.0.1:{port}"
                            await _wait_http_ready(f"{url}/health", headers={"Authorization": f"Bearer {key}"})
                            idle_start = time.perf_counter()
                            await asyncio.sleep(1.0)
                            idle_end = time.perf_counter()
                            count = 300 if args.quick else 500
                            requests = [
                                _stream_chat_request(url, key, [{"role": "user", "content": "BENCH_SPEC=" + json.dumps({
                                    "req_id": f"w8_{concurrency}_{int(instrumented)}_{index}",
                                    "rate_tps": 0, "reasoning_words": 0, "content_tokens": count,
                                })}])
                                for index in range(concurrency)
                            ]
                            outputs = await asyncio.gather(*requests)
                            for output in outputs:
                                _require_mock_output(output, content_chunks=count)
                            start = min(output["client_start_monotonic"] for output in outputs)
                            end = max(output["client_end_monotonic"] for output in outputs)
                            # Give the server timer one idle interval to settle.
                            await asyncio.sleep(0.1)
                            item = {
                                "concurrency": concurrency, "instrumented": instrumented,
                                "timer_period_ms": _LAG_PERIOD_S * 1000,
                                "aggregate_fragments_per_sec": round(count * concurrency / max(end - start, 1e-6), 2),
                                "client_inter_chunk_ms": [output["inter_chunk_ms"] for output in outputs],
                            }
                            if lag_path is not None:
                                item["idle_timer_drift_ms"] = _read_lag_samples(lag_path, idle_start, idle_end)
                                item["active_timer_drift_ms"] = _read_lag_samples(lag_path, start, end)
                            lag_results.append(item)
                            checkpoint()
                            print(f"  W8 [concurrency={concurrency}, probe={instrumented}] {item}", flush=True)
                        finally:
                            proc.terminate()
                            proc.wait(timeout=10)
            except Exception as exc:
                record_failure("W8_event_loop_lag", exc)


            if args.candidate_commit:
                # W9: only diagnostic polling varies. Use a single warmed
                # secured runtime, fixed mock output and a symmetric schedule.
                # Report failed polls rather than discarding them as noise.
                try:
                    import httpx
                    poll_results = []
                    results["end_to_end"]["W9_matched_diagnostic_polling"] = poll_results
                    concurrency = 2 if args.quick else 6
                    count = 160 if args.quick else 500
                    port = _free_port()
                    proc, key = _spawn_jack_server(
                        jack_port=port, mock_port=mock_port, tmp_dir=tmp_dir,
                        secured=True, max_concurrent=concurrency,
                    )
                    try:
                        url = f"http://127.0.0.1:{port}"
                        headers = {"Authorization": f"Bearer {key}"}
                        await _wait_http_ready(f"{url}/health", headers=headers)
                        for period in (None, 0.15, 1.5, 1.5, 0.15, None):
                            trial = len(poll_results)
                            stop = asyncio.Event()
                            probes = []

                            async def identity_poller():
                                async with httpx.AsyncClient(timeout=10.0) as client:
                                    while not stop.is_set():
                                        started = time.perf_counter()
                                        try:
                                            response = await client.get(
                                                f"{url}/jack/runtime-identity", headers=headers)
                                            status = response.status_code
                                        except Exception as exc:
                                            status = type(exc).__name__
                                        probes.append({
                                            "status": status,
                                            "start": started,
                                            "end": time.perf_counter(),
                                        })
                                        try:
                                            await asyncio.wait_for(stop.wait(), timeout=period)
                                        except asyncio.TimeoutError:
                                            pass

                            # Every trial uses the identical fragment count and
                            # concurrent request fanout. Unique IDs prevent
                            # accidental attribution to an earlier request.
                            before = _proc_counters(proc.pid)
                            tasks = [asyncio.create_task(_stream_chat_request(
                                url, key, [{"role": "user", "content": "BENCH_SPEC=" + json.dumps({
                                    "req_id": f"w9_{trial}_{index}", "rate_tps": 0,
                                    "reasoning_words": 0, "content_tokens": count,
                                })}])) for index in range(concurrency)]
                            poll = asyncio.create_task(identity_poller()) if period is not None else None
                            try:
                                outputs = await asyncio.gather(*tasks)
                            finally:
                                stop.set()
                                for task in tasks:
                                    if not task.done():
                                        task.cancel()
                                await asyncio.gather(*tasks, return_exceptions=True)
                                if poll is not None:
                                    await poll
                            after = _proc_counters(proc.pid)
                            for output in outputs:
                                _require_mock_output(output, content_chunks=count)
                            start = min(o["client_start_monotonic"] for o in outputs)
                            end = max(o["client_end_monotonic"] for o in outputs)
                            overlapping = [p for p in probes if p["start"] < end and p["end"] > start]
                            item = {
                                "trial": trial, "concurrency": concurrency,
                                "poll_interval_s": period,
                                "aggregate_fragments_per_sec": count * concurrency / max(end - start, 1e-6),
                                "batch_wall_s": end - start,
                                "completion_lag_s": end - min(o["client_end_monotonic"] for o in outputs),
                                "ttft_ms": [o["ttft_ms"] for o in outputs],
                                "inter_chunk_ms": [o["inter_chunk_ms"] for o in outputs],
                                "process_counters": _counter_delta(before, after),
                                "polls": probes,
                                "overlapping_poll_count": len(overlapping),
                                "successful_overlapping_poll_ms": _percentiles([
                                    (p["end"] - p["start"]) * 1000
                                    for p in overlapping if p["status"] == 200]),
                                "output_verified": True,
                            }
                            poll_results.append(item)
                            checkpoint()
                            if period is not None and not any(p["status"] == 200 for p in overlapping):
                                raise RuntimeError("W9 polling trial lacked successful overlapping observation")
                            if any(p["status"] != 200 for p in probes):
                                raise RuntimeError("W9 diagnostic probe failed; see recorded statuses")
                            print(f"  W9 [{trial} poll={period}] {item['aggregate_fragments_per_sec']:.1f} fragments/s", flush=True)
                    finally:
                        proc.terminate()
                        proc.wait(timeout=10)
                except Exception as exc:
                    record_failure("W9_matched_diagnostic_polling", exc)

                # W10: isolate optional Stage-1 archival from the mandatory
                # Flash durable journal and source/release checks. The latter
                # remain active in both variants. Fresh runtimes, ABBA order.
                try:
                    import hashlib
                    archive_results = []
                    results["end_to_end"]["W10_matched_flash_archival"] = archive_results
                    for trial, mode in enumerate(("off", "stage", "stage", "off")):
                        port = _free_port()
                        proc, key = _spawn_jack_server(
                            jack_port=port, mock_port=mock_port, tmp_dir=tmp_dir,
                            secured=True, reasoning_level="Local Agentic (Preserve Thinking)",
                            agentic_profile="flash", max_concurrent=1,
                            forensic_archive_mode=mode,
                        )
                        try:
                            url = f"http://127.0.0.1:{port}"
                            await _wait_http_ready(f"{url}/health", headers={"Authorization": f"Bearer {key}"})
                            count = 160 if args.quick else 500
                            expected = "".join(f"tok{i:04d} " for i in range(count))
                            before = _proc_counters(proc.pid)
                            output = await _stream_chat_request(url, key, [
                                {"role": "user", "content": "BENCH_SPEC=" + json.dumps({
                                    "req_id": f"w10_{trial}", "rate_tps": 0,
                                    "reasoning_words": 0, "content_tokens": count,
                                })}])
                            after = _proc_counters(proc.pid)
                            wire = output["received_content"]
                            trailer = re.fullmatch(
                                re.escape(expected) + r"\n\n\[Agentic Turn ID: [A-Za-z0-9_-]{22}\]", wire)
                            if trailer is None or output["terminal_reason"] != "stop" or output["tool_calls"]:
                                raise RuntimeError(f"W10 expected exact frozen A1 and host-owned Flash Work ID; observed length={len(wire)} expected A1 length={len(expected)} suffix={wire[-100:]!r} finish={output['terminal_reason']!r}")
                            archive_root = tmp_dir / f"archive_{port}"
                            archives = sorted(archive_root.rglob("*_stage1.json"))
                            if len(archives) != (1 if mode == "stage" else 0):
                                raise RuntimeError(f"W10 unexpected archive count for {mode}")
                            sizes = []
                            for archive in archives:
                                record = json.loads(archive.read_text(encoding="utf-8"))
                                digest = record.pop("record_sha256")
                                canonical = json.dumps(record, ensure_ascii=False, sort_keys=True,
                                                       separators=(",", ":"), default=str)
                                if hashlib.sha256(canonical.encode("utf-8")).hexdigest() != digest:
                                    raise RuntimeError("W10 archive record digest mismatch")
                                if record["frozen_stage1_answer_sha256"] != hashlib.sha256(expected.encode("utf-8")).hexdigest():
                                    raise RuntimeError("W10 archive frozen answer digest mismatch")
                                sizes.append(archive.stat().st_size)
                            item = {
                                "trial": trial, "archive_mode": mode,
                                "batch_wall_s": output["total_elapsed_s"],
                                "first_delta_ms": output["ttft_ms"],
                                "process_counters": _counter_delta(before, after),
                                "archive_bytes": sizes, "output_verified": True,
                            }
                            archive_results.append(item)
                            checkpoint()
                            print(f"  W10 [{trial} archive={mode}] {item['batch_wall_s']:.3f}s", flush=True)
                        finally:
                            proc.terminate()
                            proc.wait(timeout=10)
                except Exception as exc:
                    record_failure("W10_matched_flash_archival", exc)

            results["mock_backend_stats"] = await _fetch_mock_stats(mock_port)
            checkpoint()
        finally:
            mock_proc.terminate()
            mock_proc.wait(timeout=10)

    results["complete"] = not results["workload_errors"]
    checkpoint()
    return results


def main() -> int:
    global REPO_ROOT
    parser = argparse.ArgumentParser(description="Jack Kernel Step 0 Streaming Performance Qualification")
    parser.add_argument("--repo", type=Path, default=None,
                        help="Repository to measure with this identical harness, including workers")
    parser.add_argument("--worker", choices=("mock-backend", "microbench", "lag-server"), default=None)
    parser.add_argument("--lag-report", type=Path, default=None)
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--canary-count", type=int, default=1)
    parser.add_argument("--iterations", type=int, default=60)
    parser.add_argument("--w2-words-per-chunk", type=int, default=10,
                        help="Words packed per SSE chunk in W2a/W2b (detectors still parse every individual word)")
    parser.add_argument("--quick", action="store_true", help="Run a shorter qualification pass")
    parser.add_argument("--compare-unsecured", action="store_true", help="Also benchmark --unsecured-test-serve")
    parser.add_argument("--allow-other-commit", action="store_true", help="Allow running on commits other than Step 0 baseline")
    parser.add_argument("--candidate-commit", help="Qualify an exact clean secured candidate; no historical comparisons")
    parser.add_argument("--output", type=Path, default=None, help="Path to write JSON report")
    args = parser.parse_args()
    if args.repo is not None:
        original_root = REPO_ROOT
        REPO_ROOT = args.repo.resolve(strict=True)
        if not (REPO_ROOT / "jack_secure_entrypoint.py").is_file():
            parser.error("--repo must identify a Jack source checkout")
        # This harness can run from the candidate checkout while measuring the
        # pinned parent. Remove the harness checkout from the import search
        # path rather than allowing accidental fallback to candidate modules.
        sys.path[:] = [entry for entry in sys.path
                       if Path(entry or os.curdir).resolve() != original_root
                       and Path(entry or os.curdir).resolve() != REPO_ROOT]
        sys.path.insert(0, str(REPO_ROOT))

    if args.worker == "lag-server":
        if args.lag_report is None:
            parser.error("--worker lag-server requires --lag-report")
        return _run_lag_server(args.lag_report)
    if args.worker == "mock-backend":
        return _run_mock_backend_worker(args.port)
    if args.worker == "microbench":
        return _run_microbench_worker(args.canary_count, args.iterations)

    out_path = args.output
    if out_path is None:
        out_dir = REPO_ROOT / "bench_results"
        out_dir.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S", time.localtime())
        out_path = out_dir / f"step0_baseline_{stamp}.json"
    else:
        out_path.parent.mkdir(parents=True, exist_ok=True)
    args.output = out_path
    report = asyncio.run(_run_suite(args))
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"\nSaved Step 0 qualification report to: {out_path}", flush=True)
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
