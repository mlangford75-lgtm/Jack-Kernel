# Jack Kernel Architectural Navigation Map

Use this map for progressive discovery: jump directly to the relevant engineering concern below to locate authoritative source files, key symbols, shared dependencies, governing contracts, and primary tests.

All paths are relative to the repository root. Symbols are verified against the live source (no fragile line numbers). Implementation status here does **not** imply completed qualification; see [Release Status](Documentation/RELEASE_STATUS.md) and the [Omni R13 Register](Documentation/Governing-Build-Documents/Omni_R13_Failure_Path_Register.md) for qualification dispositions. Update affected navigation entries when an engineering change invalidates a referenced path, symbol, dependency, or lifecycle designation.

---

## Future architecture and research navigation

For long-term research rather than current implementation, start with the [Future Architecture and Research Whitepapers index](Documentation/Proposals/README.md). All entries below are proposed future upgrades; source and test navigation elsewhere in this map describes current or experimental implementation separately.

- **Distributed intelligence and multi-model coordination:** [Jack Orchestration](Documentation/Proposals/Jack_Orchestration_Whitepaper_v1.1.md) — external coordination of independently governed runtimes and adaptive cognitive effort.
- **Persistent AI memory and long-running context:** [Endless Context](Documentation/Proposals/Jack_Endless_Context_Whitepaper_v2.0.md) and [Endless Context Backup (EC-0)](Documentation/Proposals/Jack_Endless_Context_Backup_Whitepaper_v1.1.md) — selective historical retrieval and governed fallback compaction.
- **Offline search and verified reusable knowledge:** [The Disposable Library — Jack Library](Documentation/Proposals/Jack_Library_Whitepaper_v1.0.md) — model-independent search and fetch, scoped verified procedures, offline reference snapshots and disposable lookup context.
- **Governed AI self-improvement:** [Jack Evolution](Documentation/Proposals/Jack_Evolution_Whitepaper_v1.0.md) — frontier-assisted local-model experiments, independent evaluation and owner-governed improvement.
- **Universal capability integration:** [Jack Native Tools](Documentation/Proposals/Jack_Native_Tools_Whitepaper_v1.0.md) — qualified deterministic computational and media resources.
- **Specialized cognitive resources:** [Jack Vision](Documentation/Proposals/Jack_Vision_Whitepaper_v1.0.md), [Jack Verify](Documentation/Proposals/Jack_Verify_Whitepaper_v1.md), [Jack Research](Documentation/Proposals/Jack_Research_Whitepaper_v1.md), [Jack Experiment](Documentation/Proposals/Jack_Experiment_Whitepaper_v1.md) — visual interpretation, independent verification, investigation and empirical work.
- **Deterministic computational resources:** [Jack Data](Documentation/Proposals/Jack_Data_Whitepaper_v1.md) and [Jack Optimize](Documentation/Proposals/Jack_Optimize_Whitepaper_v1.md) — data analysis and constraint solving.
- **Operational resilience:** [Jack Recycle Bin](Documentation/Proposals/Jack_Recycle_Bin_Whitepaper_v1.3.md) — transparent, recoverable file operations at supported boundaries.

Related deferred designs: [Organizer](Documentation/Jack_Kernel_Organizer_Whitepaper_v1.0.md) and [Environmental Cognitive Engineering v1.1](Documentation/Governing-Build-Documents/Jack_Kernel_Environmental_Cognitive_Engineering_Whitepaper_v1.1.md). The current [Orchestration Gateway v2](Documentation/Orchestration/ORCHESTRATION_GATEWAY_V2_TECHNICAL_SPEC.md) is a separate existing control-plane contract, not the proposed distributed architecture.

## Shared native tools (experimental)

- [Local executor map](Native_Tools/AGENTS.md) and [provider contract](Native_Tools/README.md): exact rational arithmetic, optional browser capture, PNG metadata, Temp and byte-preserving recovery records shared with Jill. This branch implements an independent CLI; no automatic Jack tool exposure or transparent shell recovery is claimed.

## Agentic Memory

- **Primary implementation:**
  - [jack_kernel.py](jack_kernel.py): `_AGENTIC_STAGE2_THOROUGH_EXHAUSTIVE_DIRECTIVE`, `_AGENTIC_SOURCE_ONLY_WORKING_STATE_TRIGGER`, `_agentic_memory_is_instruction_echo`, `_agentic_stage2_chronological_source`, `_agentic_degraded_result`, `_prepare_commit`, `AgenticMemoryArtifact`, `AgenticTurnLifecycle`
  - [jack_agentic_forensics.py](jack_agentic_forensics.py): `AgenticForensicJournal`, `ForensicConflict`
- **Shared dependencies:** [jack_tool_history_retirement.py](jack_tool_history_retirement.py), [jack_evidence_guard.py](jack_evidence_guard.py)
- **Governing contracts:** [COGNITION_AND_CONTEXT.md](Documentation/COGNITION_AND_CONTEXT.md), [Omni v1.7](Documentation/Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md)
- **Primary tests:** [test_agentic_file_mutation_readback.py](tests/test_agentic_file_mutation_readback.py), [test_agentic_empty_stream_recovery.py](tests/test_agentic_empty_stream_recovery.py), [test_agentic_coder_planner_executor.py](tests/test_agentic_coder_planner_executor.py)

## Context Management

- **Primary implementation:**
  - [jack_tool_history_retirement.py](jack_tool_history_retirement.py): `establish`, `project`, `recovery_frontier`, `verified_recovery`, `archived_result`
  - [jack_cache_orchestrator.py](jack_cache_orchestrator.py): `CacheOrchestrator`, `CacheDecision`
  - [jack_stage1_cache_stability.py](jack_stage1_cache_stability.py): `Stage1CacheStabilizer`
  - [jack_dynamic_reasoning.py](jack_dynamic_reasoning.py): `receiving_capacity`, `independent_stage_budget`, `protected_adaptive_reasoning`
  - [jack_context_monitor.py](jack_context_monitor.py): `interpret_status`, `primary_reading`, `read_status`
- **Shared dependencies:** [jack_cache_prefix_diagnostics.py](jack_cache_prefix_diagnostics.py), [jack_tas_context_accounting.py](jack_tas_context_accounting.py), [jack_agentic_forensics.py](jack_agentic_forensics.py)
- **Governing contracts:** [EVIDENCE_RETIREMENT.md](Documentation/EVIDENCE_RETIREMENT.md), [DYNAMIC_REASONING.md](Documentation/DYNAMIC_REASONING.md)
- **Primary tests:** [test_tool_history_retirement.py](tests/test_tool_history_retirement.py), [test_pi_compaction_agentic_boundary.py](tests/test_pi_compaction_agentic_boundary.py), [benchmark_audit2_cache_regions.py](tests/benchmark_audit2_cache_regions.py)

## Security

- **Primary implementation:**
  - [jack_secure_entrypoint.py](jack_secure_entrypoint.py): `main`, `_install_phase8_ledger_observer`
  - [jack_path_policy.py](jack_path_policy.py): `PathAuthorizationDecision`, `StructuredToolPathContract`
  - [jack_credential_guard.py](jack_credential_guard.py): `RuntimeCredentialPolicy`, `ProtectedCredentialInterrupt`
  - [jack_consequence_gate.py](jack_consequence_gate.py): `ConsequenceBoundary`, `StageToolAuthorityFact`
  - [jack_authority_ledger.py](jack_authority_ledger.py): `LedgerEventType`, `AuthorityRecord`
  - [jack_evidence_guard.py](jack_evidence_guard.py): `StreamingIRQTextQuarantine`, `StreamingIRQHardInterrupt`
  - [jack_executor_contract.py](jack_executor_contract.py): `QualifiedExecutor`, `require_strict_qualification`
  - [jack_runtime_code_guard.py](jack_runtime_code_guard.py), [jack_source_drift_guard.py](jack_source_drift_guard.py), [jack_policy_integrity.py](jack_policy_integrity.py), [jack_phase11_privacy.py](jack_phase11_privacy.py)
- **Shared dependencies:** [jack_phase7_ledger.py](jack_phase7_ledger.py), [jack_phase9b_enforcement.py](jack_phase9b_enforcement.py), `jack_phase10_*_enforcement.py`, [jack_credential_resource_guard.py](jack_credential_resource_guard.py), [jack_posix_paths.py](jack_posix_paths.py)
- **Governing contracts:** [SECURITY.md](SECURITY.md), [CURRENT_SECURITY_STATUS.md](CURRENT_SECURITY_STATUS.md), [Documentation/Security/](Documentation/Security/)
- **Primary tests:** [test_inspector_authority.py](tests/test_inspector_authority.py), [test_coder_architect_authority.py](tests/test_coder_architect_authority.py), [test_phase7_ledger_resources.py](tests/test_phase7_ledger_resources.py), [test_phase9_source_closure.py](tests/test_phase9_source_closure.py)

## Cognitive Architecture

- **Primary implementation:**
  - [jack_kernel.py](jack_kernel.py): `JackQwenKernel`, `StageProfile`, `_coder_project_executor_request`, `_coder_omit_planner_history`, `_coder_planner_has_simulated_tool_markup`, `_run_stage`, `_run_stage_streamed`, `DebuggingRunState`, `CompletedDebuggingRun`
  - [jack_loop_detector.py](jack_loop_detector.py): `ReasoningLoopDetector`, `RepeatedLoopInterrupt`
  - [Agents/](Agents/): profile prompt/reference directories (`Agentic/`, `Coder/`, `Debugger/`, `Inspector/`, `Off/`, etc.)
  - [Debugging/](Debugging/): active Debugger instructions and reporting artifacts (`Instructions.md`, `User_Instructions.md`, `Debugging_Report.md`)
- **Shared dependencies:** [jack_loop_shadow.py](jack_loop_shadow.py), [jack_dynamic_reasoning.py](jack_dynamic_reasoning.py)
- **Governing contracts:** [INSPECTOR.md](Documentation/INSPECTOR.md), [LOOP_DETECTOR.md](Documentation/LOOP_DETECTOR.md), [COGNITION_AND_CONTEXT.md](Documentation/COGNITION_AND_CONTEXT.md)
- **Primary tests:** [test_agentic_coder_planner_executor.py](tests/test_agentic_coder_planner_executor.py), [test_coder_architect_authority.py](tests/test_coder_architect_authority.py), [test_model_native_reasoning_controls.py](tests/test_model_native_reasoning_controls.py)

## Tool Management

- **Primary implementation:**
  - [jack_tool_outcomes.py](jack_tool_outcomes.py): `reported_tool_outcome`, `reported_completed_command_outcome`, `command_observation_content`
  - [jack_tool_recovery.py](jack_tool_recovery.py): `core_tool_candidates`, `structured_recovery_advice`, `ProjectedToolInventory`, `ToolRecoveryState`
  - [jack_tool_lifecycle.py](jack_tool_lifecycle.py): `ToolLifecycleObserver`
  - [jack_responses_compat.py](jack_responses_compat.py): `bind_tool_catalog`, `backend_tool_catalog`, `restore_tool_catalog`, `resumed_tool_catalog`, `register`
- **Shared dependencies:** [Pi/core_tools.json](Pi/core_tools.json), [Codex/core_tools.json](Codex/core_tools.json), [jack_kernel.py](jack_kernel.py) (`_phase4_executor_context_from_request`)
- **Governing contracts:** [ADAPTIVE_CORRECTIVE_GUIDANCE.md](Documentation/ADAPTIVE_CORRECTIVE_GUIDANCE.md), [Omni v1.7 §19 (UATE)](Documentation/Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md)
- **Primary tests:** [test_universal_tool_outcomes.py](tests/test_universal_tool_outcomes.py), [test_universal_tool_recovery.py](tests/test_universal_tool_recovery.py), [test_responses_compat.py](tests/test_responses_compat.py)

## Recovery

- **Primary implementation:**
  - [jack_kernel.py](jack_kernel.py): `PendingToolResume`, `TaskContinuationUnavailable`, `DurableContinuationFenceUnavailable`, `_resume_tool_stage_nonstream`, `jack_interrupted_task_evidence` (`POST /jack/recovery/evidence`), `jack_tool_evidence` (`GET /jack/tool-evidence/{tool_call_id}`)
  - [jack_agentic_forensics.py](jack_agentic_forensics.py): `AgenticForensicJournal`
- **Shared dependencies:** [jack_tool_history_retirement.py](jack_tool_history_retirement.py), [jack_evidence_guard.py](jack_evidence_guard.py)
- **Governing contracts:** [Omni R13 Register](Documentation/Governing-Build-Documents/Omni_R13_Failure_Path_Register.md), [Omni v1.7 (R06/R07)](Documentation/Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md)
- **Primary tests:** [test_agentic_interrupted_tool_recovery.py](tests/test_agentic_interrupted_tool_recovery.py), [test_agentic_empty_stream_recovery.py](tests/test_agentic_empty_stream_recovery.py)

## Inference

- **Primary implementation:**
  - [jack_kernel.py](jack_kernel.py): `OpenAICompatibleBackend`, `KernelConfig`, `KernelResult`, `GenerationBudgetMonitor`, `RuntimeActivityTracker`, `_stream_impl`, `chat_completions` (`POST /v1/chat/completions`), `authenticated_runtime_identity` (`GET /jack/runtime-identity`), `runtime_activity_status` (`GET /jack/runtime/status`)
  - [jack_responses_compat.py](jack_responses_compat.py): `register` (`POST /v1/responses`)
- **Shared dependencies:** [jack_dynamic_reasoning.py](jack_dynamic_reasoning.py), [jack_evidence_guard.py](jack_evidence_guard.py), [jack_tas_context_accounting.py](jack_tas_context_accounting.py)
- **Governing contracts:** [CURRENT_RUNTIME_ARCHITECTURE.md](Documentation/CURRENT_RUNTIME_ARCHITECTURE.md), [DYNAMIC_REASONING_BACKENDS.md](Documentation/DYNAMIC_REASONING_BACKENDS.md)
- **Primary tests:** [test_responses_compat.py](tests/test_responses_compat.py), [test_native_configuration_ownership.py](tests/test_native_configuration_ownership.py)

## Harnesses

- **Interactive launcher & connection configuration:**
  - [jack_agent_connections.py](jack_agent_connections.py): `discover_agents`, `discover_live_runtimes`, `verify_runtime`, `launch_pi`, `launch_codex`, `_codex_session_overrides`
  - [Pi/start-pi-interactive.ps1](Pi/start-pi-interactive.ps1), [Codex/prepare_desktop.py](Codex/prepare_desktop.py), [Harness_Launcher/README.md](Harness_Launcher/README.md)
- **Runtime harness adapters & tool catalogs:**
  - [Pi/jack-kernel.ts](Pi/jack-kernel.ts), [Pi/pi-control-bridge.ts](Pi/pi-control-bridge.ts), [Pi/core_tools.json](Pi/core_tools.json)
  - [Codex/hook_contract.py](Codex/hook_contract.py), [Codex/core_tools.json](Codex/core_tools.json)
- **Isolated qualification runners (distinct from interactive launchers):**
  - [Pi/start-pi-portable.ps1](Pi/start-pi-portable.ps1)
  - [Codex/qualify_cli.py](Codex/qualify_cli.py), [Codex/qualify_inspector_sandbox.py](Codex/qualify_inspector_sandbox.py), [Codex/qualify_lifecycle.py](Codex/qualify_lifecycle.py)
- **Governing contracts:** [Omni v1.7 §22 (Version 1 launcher scope — five dedicated launcher integrations, distinct from six-family compatibility qualification)](Documentation/Governing-Build-Documents/Jack_Kernel_Omni_Whitepaper_v1.7.md#22-owner-approved-version-1-harness-launcher-scope--december-25-2026), [COMPATIBILITY.md](Documentation/COMPATIBILITY.md), [Pi/README.md](Pi/README.md), [Codex/README.md](Codex/README.md)
- **Primary tests:** [test_agent_connections.py](tests/test_agent_connections.py), and the explicit Node.js Pi bridge harnesses listed in [.github/workflows/ci.yml](.github/workflows/ci.yml)

## Qualification and CI

- **Authoritative CI & test entry points:** [.github/workflows/ci.yml](.github/workflows/ci.yml), [.github/workflows/](.github/workflows/), [run-tests.bat](run-tests.bat), [setup.bat](setup.bat), [pytest.ini](pytest.ini)
- **Dependencies:** [requirements-test.txt](requirements-test.txt), [requirements-durable.txt](requirements-durable.txt)
- **Governing contracts:** [RELEASE_STATUS.md](Documentation/RELEASE_STATUS.md), [TEST_SUITE_RATIONALIZATION.md](Documentation/TEST_SUITE_RATIONALIZATION.md)

---

## Component Status

Implementation status is distinct from qualification status. Do not assume a retired user-facing mode means its Python module is unused; verify imports before removing or modifying any module.

- **Active implementation:** `jack_kernel.py`, `jack_secure_entrypoint.py`, `jack_agentic_forensics.py`, `jack_tool_history_retirement.py`, `jack_responses_compat.py`, `jack_tool_outcomes.py`, `jack_tool_recovery.py`, `jack_tool_lifecycle.py`, `jack_dynamic_reasoning.py`, `jack_cache_orchestrator.py`, `jack_stage1_cache_stability.py`, `jack_context_monitor.py`, `jack_agent_connections.py`, `jack_loop_detector.py`, `jack_loop_shadow.py`, the security/authority modules (`jack_path_policy.py`, `jack_credential_guard.py`, `jack_evidence_guard.py`, `jack_consequence_gate.py`, `jack_authority_ledger.py`, `jack_executor_contract.py`, `jack_policy_integrity.py`, `jack_runtime_code_guard.py`, `jack_source_drift_guard.py`, `jack_phase7_ledger.py`, `jack_phase9b_enforcement.py`, `jack_phase10_*.py`, `jack_phase11_privacy.py`), and active Debugger artifacts under [Debugging/](Debugging/) and [Agents/Debugger/](Agents/Debugger/).
- **Retired user-facing modes with live shared dependencies (do not revive the modes; do not delete without dependency-proven retirement):**
  - `jack_deep_reasoning_kernel.py`, `jack_deep_reasoning_orchestrator.py`, `jack_tas_context_accounting.py`, `jack_tas_r3_owner.py` — still imported by `jack_kernel.py`, `jack_phase9b_enforcement.py`, or `jack_responses_compat.py`.
  - `deep_reasoning_pi_stream.py`, `jack_deep_reasoning_bridge.py`, `jack_deep_reasoning_context.py`, `jack_deep_reasoning_usage.py`, `tas_v6_prompts.json` — retained pending dependency-proven retirement.
- **Experimental / exploratory (not active Version 1.0 release gates):**
  - [Documentation/Proposals/](Documentation/Proposals/) and [experiments/](experiments/).
- **Historical / superseded:**
  - [Documentation/Historical-Build-Record/](Documentation/Historical-Build-Record/) and legacy notes under [docs/](docs/) are historical records, not active build instructions.
  - Superseded Omni versions (`v1.1`–`v1.6`) under [Documentation/Governing-Build-Documents/](Documentation/Governing-Build-Documents/) are not independently governing, except where their requirements are explicitly retained or incorporated by the active governing documents.

---

## Reuse Existing Mechanisms

- **Tool failure recovery & ACG:** Reuse [jack_tool_recovery.py](jack_tool_recovery.py) (`structured_recovery_advice`, `ToolRecoveryState`) and [jack_tool_outcomes.py](jack_tool_outcomes.py) (`reported_tool_outcome`) instead of adding ad-hoc retry prompts.
- **Stage-2 memory validation:** Reuse `_agentic_memory_is_instruction_echo` and `_agentic_degraded_result` in [jack_kernel.py](jack_kernel.py) rather than adding parallel validators or skipping Stage 2.
- **K8 tool-history retirement:** Reuse [jack_tool_history_retirement.py](jack_tool_history_retirement.py) (`establish`, `project`) and follow the authoritative authenticated retirement eligibility policy in [EVIDENCE_RETIREMENT.md](Documentation/EVIDENCE_RETIREMENT.md) without bypassing `AgenticForensicJournal` verification.
- **Responses API tool catalogs:** Reuse [jack_responses_compat.py](jack_responses_compat.py) (`bind_tool_catalog`, `backend_tool_catalog`, `restore_tool_catalog`) and per-harness `core_tools.json` mappings.
- **Harness launching vs. qualification:** Reuse [jack_agent_connections.py](jack_agent_connections.py) and interactive launchers for normal harness startup, and use isolated qualification runners (`Pi/start-pi-portable.ps1`, `Codex/qualify_cli.py`) only for qualification workflows.
