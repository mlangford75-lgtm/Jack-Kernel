# Repository Contributor Instructions

Start here before changing Jack Kernel. Keep context focused: read only the governing documents and source areas relevant to your assigned task.

## Governing Entry Points

- **Permanent philosophy (always binding):** [Jack Building Philosophy](JACK_BUILDING_PHILOSOPHY.md) — never delete or silently weaken it.
- **Active build program:** [Omni v1.7 — Focused Completion and UATE](Documentation/Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md) (index: [Governing Build Documents](Documentation/Governing-Build-Documents/README.md)).
- **Version 1.0 finish line:** [Roadmap to Open Source Version 1.0](Documentation/Governing-Build-Documents/Roadmap_To_Open_Source_Version_1.0.md).
- **Failure-path dispositions:** [Omni R13 Failure Path Register](Documentation/Governing-Build-Documents/Omni_R13_Failure_Path_Register.md).
- **Current status & security:** [Release Status](Documentation/RELEASE_STATUS.md) and [Current Security Status](CURRENT_SECURITY_STATUS.md).
- **Architectural navigation:** [MAP.md](MAP.md) — use when locating unfamiliar subsystems, symbols, shared dependencies, or tests.

Historical documents under [Documentation/Historical-Build-Record/](Documentation/Historical-Build-Record/) are not active build instructions. Superseded whitepapers are not independently governing, except where their requirements are explicitly retained or incorporated by the active governing documents.

## Architecture review and repository freshness

For an external research review of Jack's long-term direction, start with the [Future Architecture and Research Whitepapers](Documentation/Proposals/README.md), the related deferred design links in that index, and [Building Philosophy §6.2](JACK_BUILDING_PHILOSOPHY.md#62-kernel-responsibility-principle). Read the individual relevant papers, not only their titles or historical Omni revisions. For current implementation and qualification, use [FACTS.md](FACTS.md), [QUALIFICATION.md](QUALIFICATION.md) and the governing entry points above. These are separate questions; proposals do not authorize implementation or release changes.

For ICM/environmental design, read [Environmental Cognitive Engineering](Documentation/Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md) (§§3, 12, 19.1). Use the Aku-demonstrated Sequence/Shelf/Catalog, deterministic tools, selected role contracts and durable artifact patterns, while retaining Jack's existing kernel authority, protected stages, active build program and qualified projections.

When reviewing the current project, verify the current origin/main revision (for a clone, fetch and read origin/main without overwriting local changes), record its exact commit, and disclose if a cached snapshot or incomplete review is all that is available. Do not treat a missing file in an old checkout as proof of absence from the current repository.

## Permanent Engineering Rules

- **Preserve working behavior:** Do not rewrite implemented behavior merely because qualification is open. Repair evidenced material defects or missing approved behavior, reuse existing infrastructure, and stop when the requirement has a defensible disposition.
- **Universal compatibility:** Remain universal across agents, models, harnesses, and operating systems. Do not modify upstream harnesses, invent constraints, or change approved cognitive contracts without authorization.
- **Proportional security:** Enforce real security boundaries without weakening them to make tests pass.
- **Honest evidence:** Distinguish implementation from qualification, deterministic tests from live qualification, wire-simulated runs from stock harness runs, and reported tool outcomes from independently verified physical effects.
- **No scope creep:** No speculative scope expansion, no revival of retired modes, and no arbitrary test-count or document-length targets.

## Branch, Qualification, and Publication Authority

- **Owner-controlled release authority:** Work only on the currently authorized development branch. Do not touch `main`, force-push, or merge/promote a release without explicit owner approval and required CI/qualification gates.
- **Pre-push hygiene:** Run `git diff --check` before publishing; CI enforces whitespace cleanliness on pull-request diffs (see [.github/workflows/ci.yml](.github/workflows/ci.yml)).
- **Keep temporary artifacts out of tracked changes:** Store ad-hoc test outputs, forensic databases, and audit logs outside the repository or in gitignored scratch locations, and never commit or log API keys or tokens.

## Environment-Specific Procedures (Windows / Local Verification)

- **Python test suite:** Prefer [run-tests.bat](run-tests.bat) (isolated repo environment) or `python -m pytest -q` with `PYTHONUSERBASE` preserved when running against the host Python installation.
- **Secured entrypoint:** Prefer `jack_secure_entrypoint.py --serve` for live runtime runs; if an isolated test uses `--unsecured-test-serve`, record that explicitly and do not claim secured-entrypoint qualification.
- **Stock harness launchers (see [MAP.md](MAP.md#harnesses) for interactive vs. qualification paths):**
  - **Pi:** See [Pi/README.md](Pi/README.md). For non-interactive Windows subprocess runs of `pi.cmd`, closing stdin (e.g., `stdin=DEVNULL`) avoids TTY hangs observed in local qualification.
  - **Codex CLI:** See [Codex/README.md](Codex/README.md) and [Codex/qualify_cli.py](Codex/qualify_cli.py) (qualification runner requires `JACK_API_KEY` on Jack).
  - **AnythingLLM:** Connects via OpenAI-compatible `/v1/chat/completions` against Jack's bound port (`JACK_PORT_FALLBACK=0` prevents silent port fallback).
- **Forensic DB inspection:** Jack's forensic SQLite journal (`jack_agentic_forensics.py`) intentionally stores SHA-256 hashes only, not plaintext memory `M`. When inspecting plaintext `M` during authorized testing, read it from authenticated HTTP responses or streams in accordance with existing privacy and diagnostic rules.
