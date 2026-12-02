#!/usr/bin/env python3
"""Measure actual sealed executable-plan coverage and sweep CPU cost.

Standalone synthetic qualification only; no changes to production checkers,
check cadence, installed agents, or persistent user configuration. Run each
checkout in a fresh process using the same script and Python environment.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time
import types
from pathlib import Path


def git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], text=True
    ).strip()


def samples(fn, count):
    for _ in range(30):
        fn()
    # Measure CPU over blocks to avoid quantization of individual Windows
    # thread CPU readings. Wall time remains measured for every sweep.
    block_size = 100
    blocks = []
    wall = []
    for offset in range(0, count, block_size):
        size = min(block_size, count - offset)
        start_cpu = time.thread_time_ns()
        for _ in range(size):
            start_wall = time.perf_counter_ns()
            fn()
            wall.append(time.perf_counter_ns() - start_wall)
        blocks.append({"sweeps": size,
                       "thread_cpu_ns": time.thread_time_ns() - start_cpu})
    cpu_per_sweep = sum(b["thread_cpu_ns"] for b in blocks) / count
    return {"cpu_blocks": blocks, "wall_ns": wall,
            "mean_thread_cpu_us": cpu_per_sweep / 1000,
            "median_wall_us": statistics.median(wall) / 1000,
            "p95_wall_us": sorted(wall)[(95 * count + 99) // 100 - 1] / 1000}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sweeps", type=int, default=1000)
    args = parser.parse_args()
    if not 100 <= args.sweeps <= 10000:
        parser.error("sweeps must be between 100 and 10000")
    repo = args.repo.resolve()
    output = args.output.resolve()
    head = git(repo, "rev-parse", "HEAD")
    if head != args.commit or git(repo, "diff", "--name-only", "HEAD", "--"):
        raise RuntimeError("Expected exact clean tracked checkout")
    sys.path.insert(0, str(repo))
    with tempfile.TemporaryDirectory(prefix="jack_integrity_probe_") as tmp:
        root = Path(tmp)
        workspace = root / "workspace"
        workspace.mkdir()
        # Match the secured synthetic performance harness, not a user's live
        # configuration. Do not connect to any real model or agent.
        os.environ.update({
            "JACK_REASONING_LEVEL": "Local Agentic (Preserve Thinking)",
            "JACK_AGENTIC_PROFILE": "balanced",
            "JACK_BACKEND_PROFILE": "custom",
            "JACK_BACKEND_BASE_URL": "http://127.0.0.1:1/v1",
            "JACK_BACKEND_MODEL": "mock-qwen",
            "JACK_API_KEY": "bench-jack-api-key-0123456789abcdef",
            "JACK_CONTEXT_MONITOR": "0",
            "JACK_FORENSIC_ARCHIVE_MODE": "off",
            "JACK_CANARY_POLICY_JSON": json.dumps({"version": 1, "patterns": [
                {"id": "bench-canary-000", "tier": "B",
                 "value": "CANARY_TEST_TOKEN_000_ABC"}
            ]}),
            "JACK_PATH_POLICY_JSON": json.dumps({
                "version": 2, "workspace_root": str(workspace.resolve()),
                "never_paths": [], "workspace_mode": "represented",
            }),
            "JACK_RUNTIME_REGISTRY_DIR": str(root / "runtimes"),
            "JACK_AUTHORITY_LEDGER_DIR": str(root / "ledger"),
            "JACK_AGENTIC_FORENSIC_DB": str(root / "forensic.sqlite3"),
        })
        # Restrict this diagnostic to the same standalone startup composition
        # used by the existing qualification harness (no periodic background
        # source worker; source admission and all executable checks retained).
        import jack_kernel as jk
        import jack_secure_entrypoint as entry
        import jack_source_drift_guard as p8
        import jack_phase9b_enforcement as p9
        import jack_runtime_code_guard as code
        import jack_phase10_path_enforcement as path
        import jack_phase10_canary_enforcement as canary
        import jack_phase10_credential_enforcement as credential
        import jack_phase11_privacy as privacy

        for module in (jk, entry, p8, p9, code, path, canary, credential, privacy):
            if not Path(module.__file__).resolve().is_relative_to(repo):
                raise RuntimeError("Runtime imported outside requested checkout")

        jk._install_bundled_runtime_extensions()
        source = p8.install(jk, launch_entrypoint_path=Path(entry.__file__).resolve(),
                            extra_components=p9.protected_source_inventory(include_policy=True))
        entry._install_phase8_ledger_observer(jk, source)
        p8.install_protected_source_loading(jk, source)
        p8.activate_runtime_enforcement(jk, source, start_periodic=False)
        path.install(jk)
        canary.install(jk)
        credential.install(jk)
        privacy.install(jk)
        guard = p9.install(jk, consolidated_source=source)
        if guard._sources:
            raise RuntimeError("Consolidated source authority is required")
        plans = guard._sealed_shape_plans
        guard.verify_for("model", "authority")
        measurements = {}
        for name, scopes in (
            ("model_authority", ("model", "authority")),
            ("executor_authority", ("executor", "authority")),
            ("observation", ("observation",)),
        ):
            # Untimed coverage pass. Observe effective live functions and
            # measure whether their already sealed structural plans match.
            # No mutation, learning of plans, or reuse of earlier verdicts.
            selected = {"shared", *scopes}
            counts = collections.Counter()
            tags = collections.Counter()
            fallbacks = []
            for slot in guard._slots:
                if slot.scope not in selected:
                    continue
                value = getattr(slot.owner, slot.attribute)
                fn = value.__func__ if isinstance(value, types.MethodType) else value
                plan = plans.get(id(fn))
                counts["selected_slots"] += 1
                if plan is None or plan[0] is not fn:
                    counts["no_plan"] += 1
                    fallbacks.append({"label": slot.name, "reason": "no_plan"})
                    continue
                tags[str(plan[2][0])] += 1
                try:
                    matched = code._matches_shape_plan(fn, plan[2])
                except Exception:
                    matched = False
                if matched:
                    counts["matched_plan"] += 1
                else:
                    counts["plan_fallback"] += 1
                    fallbacks.append({"label": slot.name, "reason": "plan_fallback"})
            measurements[name] = {
                "coverage": dict(counts), "root_plan_tags": dict(tags),
                "fallback_slots": fallbacks,
                "sweep": samples(lambda: guard.verify_for(*scopes), args.sweeps),
            }
        result = {
            "schema": "jack.runtime-integrity-profile.v1",
            "commit": head, "python": sys.version,
            "platform": platform.platform(),
            "process_id": os.getpid(), "sweeps_per_scope": args.sweeps,
            "sealed_plans": len(plans),
            "sealed_code_transcripts": len(guard._sealed_code_transcripts),
            "measurements": measurements,
        }
    if git(repo, "diff", "--name-only", "HEAD", "--"):
        raise RuntimeError("Tracked checkout changed during qualification")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({name: {"coverage": data["coverage"],
                            "mean_thread_cpu_us": data["sweep"]["mean_thread_cpu_us"]}
                      for name, data in measurements.items()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
