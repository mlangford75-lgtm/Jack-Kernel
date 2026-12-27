"""Jack Context Monitor: independent, backend-neutral context observation.

Only reads Jack's authenticated /jack/runtime/status endpoint. No inference,
token heuristics, model-context changes, or backend-specific logic. The GUI
is a separate process. Request usage and retained active sequence occupancy
are distinct measurements, and unavailable observations remain unavailable.
"""
from __future__ import annotations

import json
import math
import os
import queue
import threading
import time
import urllib.error
import urllib.request
from typing import Any, Dict, Optional, Tuple


POLL_MS = 1500
HTTP_TIMEOUT_SECONDS = 1.1
MAX_STATUS_BYTES = 262144
BACKGROUND = "#101925"
SURFACE = "#1A2838"
TEXT = "#E9F2FA"
MUTED = "#9CB0C2"
ACCENT = "#55C7DC"
GOOD = "#77C4A3"
WARN = "#EAC078"
LOGICAL = "#4C7A96"


def _nonnegative(value: Any) -> Optional[int]:
    """Reject booleans and fabricated string/floating-point token counts."""
    return value if type(value) is int and value >= 0 else None


def _usage_from(entry: Any) -> Optional[Tuple[str, int]]:
    if not isinstance(entry, dict):
        return None
    for key, kind in (
        ("backend_total_tokens", "request total"),
        ("backend_prompt_tokens", "prompt only"),
        ("last_backend_total_tokens", "request total"),
        ("last_backend_prompt_tokens", "prompt only"),
    ):
        n = _nonnegative(entry.get(key))
        if n is not None:
            return kind, n
    return None


def _sample(measurement: Any, key: str) -> Optional[Dict[str, Any]]:
    if not isinstance(measurement, dict):
        return None
    value = measurement.get(key)
    if not isinstance(value, dict) or _nonnegative(value.get("tokens")) is None:
        return None
    source = value.get("source")
    timestamp = value.get("observed_at_unix")
    if not isinstance(source, str) or not source:
        return None
    if type(timestamp) not in (int, float) or not math.isfinite(timestamp) or timestamp < 0:
        return None
    return {"tokens": value["tokens"], "source": source, "observed_at_unix": timestamp}


def interpret_status(
    payload: Dict[str, Any], previous: Optional[Dict[str, Any]] = None,
    *, observed_at: Optional[float] = None, request_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Pure presentation; historical counters never become occupied context."""
    if not isinstance(payload, dict):
        raise ValueError("Jack status must be an object")
    now = time.time() if observed_at is None else float(observed_at)
    capacity = _nonnegative(payload.get("context_length"))
    if capacity == 0:
        capacity = None
    requests = payload.get("requests")
    if not isinstance(requests, list):
        requests = []
    requests = [x for x in requests if isinstance(x, dict)]
    active = next((x for x in requests if request_id and x.get("request_id") == request_id), None)
    if active is None:
        active = next((x for x in requests if x.get("backend_request_active") is True), None)
    if active is None:
        active = next((x for x in requests if isinstance(x, dict)), None)
    last_request = payload.get("last_request")
    if not isinstance(last_request, dict):
        last_request = None

    current = _usage_from(active)
    last = _usage_from(last_request)
    kind = None
    tokens = None
    measured_at = None
    origin = "unknown"
    if current is not None:
        kind, tokens = current
        if isinstance(active, dict) and (
            _nonnegative(active.get("backend_total_tokens")) is not None
            or _nonnegative(active.get("backend_prompt_tokens")) is not None
        ):
            measured_at = now
            origin = "this request"
        else:
            # A resumed backend call may retain the prior generation's final
            # usage inside last_backend_*. That is historical, not live.
            measured_at = previous.get("measured_at") if isinstance(previous, dict) else None
            origin = "previous backend request"
    elif last is not None:
        kind, tokens = last
        measured_at = last_request.get("ended_at_unix")
        if not isinstance(measured_at, (int, float)) or not math.isfinite(measured_at):
            measured_at = now
        origin = "last completed request"
    elif isinstance(previous, dict) and _nonnegative(previous.get("tokens")) is not None:
        kind = previous.get("kind")
        tokens = previous["tokens"]
        measured_at = previous.get("measured_at")
        origin = "last confirmed reading"

    status = "active" if active is not None else "idle"
    phase = str((active or {}).get("backend_stream_phase") or "idle")
    stage = str((active or {}).get("stage") or "—")
    if status == "active" and phase == "waiting_backend":
        phase = "waiting on model"
    reason = str(payload.get("telemetry_status") or "unknown")
    # New status contract: bind model/capacity and every measurement to the
    # selected request's actual receiving dispatch, never a sibling or stage.
    active_backend = isinstance(active, dict) and active.get("backend_request_active") is True
    measurement = (active or {}).get("context_measurement") if active_backend else None
    if not isinstance(measurement, dict):
        measurement = {}
    history_owner = active if active is not None else last_request
    historical = (history_owner or {}).get("last_context_measurement")
    if not isinstance(historical, dict) and not active_backend:
        historical = (history_owner or {}).get("context_measurement")
    historical_scope = "request" if active is not None else "runtime"
    if not isinstance(historical, dict) or not any(
        _sample(historical, key) is not None for key in ("input", "generated", "total")
    ):
        # The last completed runtime request may be a concurrent sibling.
        # Present it separately, with its own capacity and model, never as
        # current usage or as history of the selected task.
        prior_measurement = (last_request or {}).get("last_context_measurement")
        if not isinstance(prior_measurement, dict):
            prior_measurement = (last_request or {}).get("context_measurement")
        historical = prior_measurement if isinstance(prior_measurement, dict) else {}
        historical_scope = "runtime"
    retirement_owner = (active or last_request or {}).get("context_measurement")
    retirement = (retirement_owner or {}).get("retirement") if isinstance(retirement_owner, dict) else None
    if not isinstance(retirement, dict) or any(
        _nonnegative(retirement.get(key)) is None for key in ("reasoning_chars", "tool_messages")
    ):
        retirement = None
    stream = (active or {}).get("backend_stream_bytes")
    stream_bytes = ({key: _nonnegative(stream.get(key)) for key in ("reasoning", "content", "tool_arguments")}
                    if active_backend and (active or {}).get("transport") == "stream" and isinstance(stream, dict) else {})
    if measurement.get("route_bound") is True:
        actual_capacity = _nonnegative(measurement.get("capacity")) or None
        actual_source = str(measurement.get("capacity_source") or "unknown")
        capacity_verified = measurement.get("capacity_verified") is True
    else:
        actual_capacity = (_nonnegative(payload.get("working_context_length")) or None
                           if "working_context_length" in payload else capacity)
        actual_source = str(payload.get("working_context_source") or payload.get("context_length_source") or "unknown")
        capacity_verified = payload.get("working_context_verified") is True
    occupied = _sample(measurement, "occupied")
    if occupied and (occupied["source"] not in ("native_active_sequence", "verified_no_eviction")
                     or (capacity_verified and actual_capacity is not None
                         and occupied["tokens"] > actual_capacity)):
        occupied = None
    # Do not fabricate current counts from a stale completed request, even
    # when the backend provides nothing until EOS.
    current_input = _sample(measurement, "input")
    prefill_processed = _sample(measurement, "prefill_processed")
    cached_input = _sample(measurement, "cached_input")
    generated = _sample(measurement, "generated")
    request_total = _sample(measurement, "total")
    if reason == "degraded":
        occupied = current_input = generated = request_total = None
        prefill_processed = cached_input = None
        retirement = None
        stream_bytes = {}
    available = (actual_capacity - occupied["tokens"]
                 if occupied is not None and capacity_verified and actual_capacity is not None else None)
    return {
        "runtime_id": str(payload.get("runtime_id") or ""),
        "model": str(payload.get("backend_model") or "Not yet resolved"),
        "profile": str(payload.get("reasoning_level") or "—"),
        "capacity": capacity,
        "capacity_source": str(payload.get("context_length_source") or "unknown"),
        "source": str(payload.get("context_usage_source") or "unknown"),
        "status": status,
        "phase": phase,
        "stage": stage,
        "telemetry": reason,
        "kind": kind,
        "tokens": tokens,
        "origin": origin,
        "measured_at": measured_at,
        "request_id": (active or {}).get("request_id"),
        "request_count": len(requests),
        "attempt": measurement.get("attempt"),
        "route_bound": measurement.get("route_bound") is True,
        "active_backend": active_backend,
        "receiving_model": str(measurement.get("model") or payload.get("backend_model") or "Not yet resolved"),
        "working_capacity": actual_capacity,
        "working_capacity_source": actual_source,
        "capacity_verified": capacity_verified,
        "occupied": occupied,
        "input": current_input,
        "prefill_processed": prefill_processed,
        "cached_input": cached_input,
        "generated": generated,
        "request_total": request_total,
        "available": available,
        "retirement": retirement,
        "stream_bytes": stream_bytes,
        "historical_scope": historical_scope,
        "historical_input": _sample(historical, "input"),
        "historical_generated": _sample(historical, "generated"),
        "historical_total": _sample(historical, "total"),
        "historical_stage": historical.get("stage"),
        "historical_attempt": historical.get("attempt"),
        "historical_model": historical.get("model"),
        "historical_capacity": _nonnegative(historical.get("capacity")) or None,
        "historical_capacity_verified": historical.get("capacity_verified") is True,
        "historical_route_bound": historical.get("route_bound") is True,
        "historical_capacity_source": historical.get("capacity_source"),
        "historical_legacy": last if active is None and not historical else None,
    }


def primary_reading(reading: Dict[str, Any]) -> Dict[str, Any]:
    """Select a useful observed count without relabeling usage as occupancy.

    Historical measurements carry their own receiving capacity, never the
    capacity of a newly dispatched or unrelated model. Ratios of cumulative
    usage to capacity are not retained-context utilization or free space.
    """
    if reading["telemetry"] == "degraded":
        return {"label": "Context measurement unavailable", "tokens": None,
                "capacity": None, "fraction": None, "bar_basis": None, "bar_fraction": None,
                "detail": "Telemetry degraded"}
    occupied = reading["occupied"]
    capacity = reading["working_capacity"]
    if occupied is not None:
        fraction = (occupied["tokens"] / capacity
                    if capacity and reading["capacity_verified"] else None)
        return {"label": "Retained active context · tokens", "tokens": occupied["tokens"],
                "capacity": capacity, "fraction": fraction,
                "bar_basis": "physical_occupied" if fraction is not None else None,
                "bar_fraction": fraction, "detail": "Last observed physical occupancy"}
    for key, label in (("request_total", "Current inference · request total"),
                       ("input", "Current inference · input"),
                       ("generated", "Current inference · generated")):
        sample = reading[key]
        if sample is not None:
            ratio = (sample["tokens"] / capacity if key != "generated" and capacity
                     and reading["capacity_verified"] and reading.get("route_bound") else None)
            return {"label": label, "tokens": sample["tokens"], "capacity": capacity,
                    "fraction": None, "bar_basis": "logical_observed" if ratio is not None else None,
                    "bar_fraction": min(1.0, ratio) if ratio is not None else None,
                    "detail": ("Observed tokens exceed loaded window; occupancy unverified"
                               if ratio is not None and ratio > 1 else
                               "Observed logical tokens; physical occupancy unverified")}
    for key, label in (("historical_total", "Previous inference · request total"),
                       ("historical_input", "Previous inference · input"),
                       ("historical_generated", "Previous inference · generated")):
        sample = reading[key]
        if sample is not None:
            prior_capacity = reading["historical_capacity"]
            ratio = (sample["tokens"] / prior_capacity if key != "historical_generated"
                     and prior_capacity and reading["historical_capacity_verified"]
                     and reading.get("historical_route_bound") else None)
            if reading["status"] == "active" and reading.get("historical_scope") == "runtime":
                label = label.replace("Previous inference", "Last completed runtime inference")
            return {"label": label, "tokens": sample["tokens"],
                    "capacity": prior_capacity, "fraction": None,
                    "bar_basis": "logical_observed" if ratio is not None else None,
                    "bar_fraction": min(1.0, ratio) if ratio is not None else None,
                    "detail": "Historical logical tokens; physical occupancy unverified"}
    if reading["historical_legacy"]:
        kind, value = reading["historical_legacy"]
        return {"label": "Previous inference · " + kind, "tokens": value,
                "capacity": None, "fraction": None, "bar_basis": None, "bar_fraction": None,
                "detail": "Historical usage; receiving capacity not recorded"}
    return {"label": "Retained active context · tokens", "tokens": None,
            "capacity": capacity, "fraction": None, "bar_basis": None, "bar_fraction": None,
            "detail": ("Awaiting backend token counts" if reading["active_backend"]
                       else "No active inference or previous measurement")}


def _status_url_and_token(environ: Dict[str, str]) -> Tuple[str, str, str]:
    """Fixed loopback URL; no user-controlled remote telemetry destinations."""
    raw_port = str(environ.get("JACK_CONTEXT_MONITOR_PORT", ""))
    if not raw_port.isascii() or not raw_port.isdecimal():
        raise ValueError("Monitor port must be numeric")
    port = int(raw_port)
    if not (1 <= port <= 65535):
        raise ValueError("Monitor port is outside the TCP range")
    runtime_id = str(environ.get("JACK_CONTEXT_MONITOR_RUNTIME_ID") or "").strip()
    if not runtime_id:
        raise ValueError("Monitor runtime identity is required")
    host = environ.get("JACK_CONTEXT_MONITOR_HOST", "127.0.0.1")
    if host not in ("127.0.0.1", "::1"):
        raise ValueError("Monitor host must be loopback")
    authority = "[::1]" if host == "::1" else host
    return f"http://{authority}:{port}/jack/runtime/status", (
        str(environ.get("JACK_CONTEXT_MONITOR_TOKEN") or "")
    ), runtime_id


def read_status(url: str, token: str, expected_runtime_id: str) -> Dict[str, Any]:
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(url, headers=headers, method="GET")
    # Never forward the local Jack credential through a configured proxy.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request, timeout=HTTP_TIMEOUT_SECONDS) as response:
        raw = response.read(MAX_STATUS_BYTES + 1)
    if len(raw) > MAX_STATUS_BYTES:
        raise ValueError("Jack status response exceeded monitor telemetry limit")
    payload = json.loads(raw)
    if not isinstance(payload, dict):
        raise ValueError("Jack status did not contain an object")
    if payload.get("runtime_id") != expected_runtime_id:
        raise ValueError("Jack runtime identity mismatch; refusing telemetry")
    return payload


def format_number(value: Optional[int]) -> str:
    return f"{value:,}" if value is not None else "—"


def create_window(*, url: str, token: str, runtime_id: str) -> None:
    # Import GUI dependencies only in the child monitor process. Kernel and
    # headless test runners never import tkinter.
    import tkinter as tk
    from tkinter import ttk

    root = tk.Tk()
    root.title("Jack — LLM Context Monitor")
    root.geometry("700x620")
    root.minsize(650, 600)
    root.configure(bg=BACKGROUND)
    root.attributes("-topmost", False)

    def label(parent, text, size=11, fg=TEXT, weight="normal"):
        return tk.Label(parent, text=text, bg=BACKGROUND, fg=fg,
                        font=("Segoe UI", size, weight), anchor="w")

    pad = tk.Frame(root, bg=BACKGROUND, padx=24, pady=18)
    pad.pack(fill="both", expand=True)
    label(pad, "JACK  /  LLM CONTEXT MONITOR", 13, ACCENT, "bold").pack(anchor="w")
    model = label(pad, "Waiting for Jack...", 11, MUTED)
    model.pack(anchor="w", pady=(8, 8))
    request_choice = tk.StringVar(value="Auto — active request")
    request_selector = ttk.Combobox(pad, textvariable=request_choice, state="readonly",
                                    values=("Auto — active request",))
    request_selector.pack(fill="x", pady=(0, 10))
    primary_label = label(pad, "Retained active context · tokens", 10, MUTED)
    primary_label.pack(anchor="w")
    usage_text = label(pad, "— / —", 25, TEXT, "bold")
    usage_text.pack(anchor="w")
    status_text = label(pad, "Awaiting server telemetry", 10, MUTED)
    status_text.pack(anchor="w", pady=(0, 8))
    bar = tk.Canvas(pad, height=15, bg=SURFACE, highlightthickness=0, bd=0)
    bar.pack(fill="x")
    detail = label(pad, "Available context: —", 10, MUTED)
    detail.pack(anchor="w", pady=(7, 8))
    input_label = label(pad, "Current input: —", 11)
    input_label.configure(wraplength=600, justify="left")
    input_label.pack(anchor="w", pady=3)
    generated_label = label(pad, "Generated: —  ·  Request total: —", 11)
    generated_label.pack(anchor="w", pady=3)
    history_label = label(pad, "Previous inference: —", 10, MUTED)
    history_label.configure(wraplength=600, justify="left")
    history_label.pack(anchor="w", pady=3)
    retirement_label = label(pad, "Retirement: —", 10, MUTED)
    retirement_label.pack(anchor="w", pady=3)
    stage_label = label(pad, "Stage: —", 10)
    stage_label.configure(wraplength=600, justify="left")
    stage_label.pack(anchor="w", pady=3)
    source_label = label(pad, "Capacity source: unknown", 10, MUTED)
    source_label.pack(anchor="w", pady=3)
    fresh_label = label(pad, "Occupancy observation: —", 10, MUTED)
    fresh_label.pack(anchor="w", pady=3)
    connectivity = label(pad, "Connecting...", 10, WARN)
    connectivity.pack(anchor="w", pady=(9, 0))
    label(pad, "Read-only · Close this window without affecting Jack",
          9, MUTED).pack(anchor="w", pady=(9, 0))

    updates: queue.SimpleQueue = queue.SimpleQueue()
    stop = threading.Event()
    busy = False
    last_confirmed: Optional[Dict[str, Any]] = None
    last_payload: Optional[Dict[str, Any]] = None
    request_labels: Dict[str, str] = {}
    width = 480
    latest_fraction = 0.0
    bar_color = ACCENT

    def paint(event=None):
        nonlocal width
        if event is not None:
            width = max(1, int(event.width))
        bar.delete("all")
        bar.create_rectangle(0, 0, width, 15, fill=SURFACE, outline=SURFACE)
        if latest_fraction > 0:
            bar.create_rectangle(0, 0, int(width * latest_fraction), 15,
                                 fill=bar_color, outline=bar_color)
    bar.bind("<Configure>", paint)

    source_names = {
        "backend_usage": "backend usage",
        "backend_prompt_progress": "backend prompt progress",
        "backend_timings": "backend timings",
        "qualified_rendered_input": "qualified rendered input",
        "native_active_sequence": "native active sequence",
        "verified_no_eviction": "verified no-eviction accounting",
    }

    def count(sample):
        return format_number(sample.get("tokens") if isinstance(sample, dict) else None)

    def provenance(sample):
        return source_names.get(sample.get("source"), "backend observation") if sample else "not reported"

    def age(sample):
        if not sample:
            return "unavailable"
        return f"{max(0, int(time.time() - sample['observed_at_unix']))}s ago"

    def render(reading: Dict[str, Any]) -> None:
        nonlocal latest_fraction, bar_color
        occupied = reading["occupied"]
        current_input = reading["input"]
        generated = reading["generated"]
        total = reading["request_total"]
        capacity = reading["working_capacity"]
        verified = reading["capacity_verified"]
        model.configure(text=reading["receiving_model"][:80] + "  ·  " + reading["profile"][:40])
        primary = primary_reading(reading)
        primary_label.configure(text=primary["label"])
        usage_text.configure(text=f"{format_number(primary['tokens'])} / {format_number(primary['capacity'])}")
        status_text.configure(text=primary["detail"])
        latest_fraction = primary["bar_fraction"] or 0.0
        bar_color = ACCENT if primary["bar_basis"] == "physical_occupied" else LOGICAL
        paint()
        detail.configure(text=f"Loaded capacity: {format_number(capacity)}  ·  Physical free: {format_number(reading['available'])}")
        input_text = f"Current input: {count(current_input)}  ·  {provenance(current_input)}"
        prefill = reading["prefill_processed"]
        cached = reading["cached_input"]
        if (prefill and current_input and current_input["source"] == "backend_prompt_progress"
                and prefill["observed_at_unix"] == current_input["observed_at_unix"]):
            input_text += f"  ·  Prefill: {count(prefill)}/{count(current_input)}"
        if cached:
            input_text += f"  ·  Reported cached input: {count(cached)}"
        input_label.configure(text=input_text)
        generated_label.configure(text=f"Generated: {count(generated)}  ·  Request total: {count(total)}")
        prior = reading["historical_total"]
        prior_input = reading["historical_input"]
        prior_generated = reading["historical_generated"]
        if prior or prior_input or prior_generated:
            history = f"Previous inference: input {count(prior_input)}  ·  generated {count(prior_generated)}"
            if prior:
                history += f"  ·  total {count(prior)}"
        elif reading["historical_legacy"]:
            kind, value = reading["historical_legacy"]
            history = f"Previous inference: {kind} {format_number(value)}"
        else:
            history = "Previous inference: —"
        if reading["status"] == "active" and reading["historical_scope"] == "runtime":
            history = history.replace("Previous inference", "Last completed runtime inference")
        if reading["historical_model"] and (prior or prior_input or prior_generated):
            history += f" · {str(reading['historical_model'])[:48]}"
        history_label.configure(text=history)
        retired = reading["retirement"]
        retirement_label.configure(text=(f"Request retirement: {retired['reasoning_chars']:,} reasoning chars · "
                                         f"{retired['tool_messages']:,} tool exchange messages"
                                         if retired is not None else "Retirement: —"))
        stream = reading["stream_bytes"]
        stream_suffix = (" · " + format_number(sum(stream.values())) + " bytes streamed"
                         if stream and all(v is not None for v in stream.values()) else "")
        attempt = reading["attempt"]
        stage_label.configure(text=f"Activity: {reading['status']} · {reading['stage']} · {reading['phase']}"
                                   + (f" · call {attempt}" if attempt is not None else "") + stream_suffix)
        source_label.configure(text=f"Capacity: {reading['working_capacity_source']} "
                                    + ("(observed loaded capacity)" if verified else "(not verified physical capacity)"))
        fresh_label.configure(text=f"Occupancy observation: {age(occupied)}  |  Input: {age(current_input)}")
        connectivity.configure(
            text="Connected · no estimates or cross-request aggregation",
            fg=GOOD if reading["telemetry"] == "ok" else WARN,
        )

    def render_selected():
        nonlocal last_confirmed
        if last_payload is None:
            return
        reading = interpret_status(last_payload, last_confirmed,
                                   request_id=request_labels.get(request_choice.get()))
        last_confirmed = reading if reading.get("tokens") is not None else last_confirmed
        render(reading)

    def select_request(_event=None):
        render_selected()

    request_selector.bind("<<ComboboxSelected>>", select_request)

    def update_requests(payload):
        selected = request_labels.get(request_choice.get())
        request_labels.clear()
        auto = "Auto — active request"
        entries = payload.get("requests")
        for entry in entries if isinstance(entries, list) else ():
            if isinstance(entry, dict) and isinstance(entry.get("request_id"), str):
                ident = entry["request_id"]
                # Full IDs remain the selection identity, even when stages change.
                request_labels[f"{ident} · {entry.get('stage') or 'queued'}"] = ident
        request_selector.configure(values=(auto, *request_labels))
        request_choice.set(next((label for label, ident in request_labels.items() if ident == selected), auto))

    def fetch_once():
        try:
            updates.put(("ok", read_status(url, token, runtime_id)))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            updates.put(("error", type(exc).__name__))
        except Exception:
            updates.put(("error", "Telemetry unavailable"))

    def tick():
        nonlocal busy, last_payload, latest_fraction
        if stop.is_set():
            return
        try:
            while True:
                kind, payload = updates.get_nowait()
                busy = False
                if kind == "ok":
                    last_payload = payload
                    update_requests(payload)
                    render_selected()
                else:
                    # A disconnected window cannot represent a current model state.
                    last_payload = None
                    latest_fraction = 0.0
                    paint()
                    primary_label.configure(text="Context measurement unavailable")
                    usage_text.configure(text="— / —")
                    status_text.configure(text="Current occupancy unavailable (telemetry offline)")
                    input_label.configure(text="Current input: —")
                    generated_label.configure(text="Generated: —  ·  Request total: —")
                    retirement_label.configure(text="Retirement: —")
                    stage_label.configure(text="Activity: offline")
                    history_label.configure(text="Previous inference: —")
                    detail.configure(text="Loaded capacity: —  ·  Physical free: —")
                    fresh_label.configure(text="Occupancy observation: unavailable")
                    connectivity.configure(text=f"Telemetry offline ({payload}) · Jack unaffected", fg=WARN)
        except queue.Empty:
            pass
        if not busy:
            busy = True
            threading.Thread(target=fetch_once, daemon=True, name="JackContextMonitorPoll").start()
        root.after(POLL_MS, tick)

    def close():
        stop.set()
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", close)
    root.after(100, tick)
    root.mainloop()


def main() -> int:
    url, token, runtime_id = _status_url_and_token(dict(os.environ))
    create_window(url=url, token=token, runtime_id=runtime_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
