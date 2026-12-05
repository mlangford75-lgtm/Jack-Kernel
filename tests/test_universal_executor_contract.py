from __future__ import annotations

import json
from dataclasses import replace

import pytest

import jack_path_policy as path
from jack_executor_contract import (
    ExecutorCapability, ExecutorPolicyBinding, ExecutorQualification,
    FilesystemProtection, STRICT_CAPABILITIES, require_strict_qualification,
)


def policy(mode=None, workspace=r"D:\Projects\Jack"):
    payload = {"version": 1, "workspace_root": workspace,
               "never_paths": [r"D:\Sensitive"]}
    if mode is not None:
        payload.update(version=2, workspace_mode=mode)
    return path.build_runtime_path_policy(
        runtime_id="runtime", lane_id="lane", raw_json=json.dumps(payload),
        host_environment={"SystemRoot": r"C:\Windows", "SystemDrive": "C:"},
    )


def authorize(active, command):
    call = {"function": {"name": "bash", "arguments": {"command": command}}}
    return path.authorize_executor_tool_call(
        active, call, executor_cwd=r"D:\Projects\Jack",
        command_dialect="bash", executor_platform="win32",
    )[0].outcome


@pytest.mark.parametrize("command", [
    "unknown-developer-tool",
    "python -c 'print(42)'",
    "echo ready\nunknown-developer-tool",
    "git clone https://example.invalid/project project",
    "cat clock*.html",
])
def test_ordinary_and_legacy_workspace_do_not_require_parser_completeness(command):
    assert authorize(policy("represented"), command) is path.PathAuthorizationOutcome.ALLOW
    assert authorize(policy(), command) is path.PathAuthorizationOutcome.ALLOW
    assert authorize(policy("bounded"), command) is path.PathAuthorizationOutcome.ALLOW
    assert authorize(policy(workspace=None), command) is path.PathAuthorizationOutcome.ALLOW


@pytest.mark.parametrize("command, expected", [
    ("unknown-developer-tool D:/Other/file.txt", path.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    ("unknown-developer-tool D:/Sensitive/file.txt", path.PathAuthorizationOutcome.HARD_INTERRUPT),
    ("cat ../Other/file.txt", path.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    ("rm C:/Boot/BCD", path.PathAuthorizationOutcome.HARD_INTERRUPT),
])
def test_represented_mode_keeps_positive_path_authority(command, expected):
    for active in (policy(), policy("bounded"), policy("represented")):
        assert authorize(active, command) is expected


def test_modes_are_explicit_and_strict_is_not_emulated():
    assert policy(workspace=None).filesystem_protection is FilesystemProtection.STANDARD
    assert policy().filesystem_protection is FilesystemProtection.REPRESENTED
    assert policy("bounded").filesystem_protection is FilesystemProtection.REPRESENTED
    assert policy("represented").filesystem_protection is FilesystemProtection.REPRESENTED
    with pytest.raises(RuntimeError, match="no qualified adapter"):
        policy("strict")
    with pytest.raises(RuntimeError, match="requires a workspace"):
        policy("represented", workspace=None)
    with pytest.raises(RuntimeError, match="unsupported workspace"):
        policy("invented")


def test_strict_negotiation_is_exact_and_platform_independent():
    binding = ExecutorPolicyBinding("rt", "lane", "policy-identity", FilesystemProtection.STRICT)
    record = ExecutorQualification("trusted-adapter", binding, STRICT_CAPABILITIES)
    require_strict_qualification(binding, record)
    for bad in (
        None, replace(record, binding=replace(binding, lane_id="other")),
        replace(record, binding=replace(binding, policy_identity="stale")),
        replace(record, capabilities=STRICT_CAPABILITIES - {ExecutorCapability.CHILD_PROCESS_CONTAINMENT}),
        replace(record, executor_id=""),
    ):
        with pytest.raises(RuntimeError):
            require_strict_qualification(binding, bad)


def test_policy_integrity_material_distinguishes_modes():
    from jack_policy_integrity import _canonical_material
    assert _canonical_material("path", policy(), b"x" * 32) != _canonical_material(
        "path", policy("represented"), b"x" * 32,
    )


def custom_policy(entries):
    return path.build_runtime_path_policy(
        runtime_id="runtime", lane_id="lane", raw_json=json.dumps({
            "version": 2, "workspace_mode": "represented",
            "workspace_root": "/work", "never_paths": ["/work/Private"],
        }), path_style="posix", host_environment={},
        tool_contracts_json=json.dumps({"version": 1, "tools": entries}),
    )


def custom_contract(name="inspect_format", operation="inspect"):
    return {"name": name, "operation": operation,
            "path_fields": ["filename"], "argument_types": {"filename": "string", "limit": "integer"},
            "required_fields": ["filename"]}


def test_custom_host_contract_applies_to_rewrite_and_admission():
    active = custom_policy([custom_contract()])
    for value, expected in (
        ("clock.html", path.PathAuthorizationOutcome.ALLOW),
        ("../other", path.PathAuthorizationOutcome.DENY_AND_CONTINUE),
        ("Private/file", path.PathAuthorizationOutcome.HARD_INTERRUPT),
    ):
        call = {"function": {"name": "inspect_format", "arguments": {"filename": value, "limit": 5}}}
        rewritten = path.rewrite_structured_tool_call_for_workspace_release(active, call)
        assert json.loads(rewritten["function"]["arguments"])["filename"].startswith("/")
        for candidate in (call, rewritten):
            decision, applied = path.authorize_executor_tool_call(active, candidate, executor_cwd="/work")
            assert applied and decision.outcome is expected


@pytest.mark.parametrize("arguments", [{}, {"filename": 4}, {"filename": "ok", "limit": True},
                                       {"filename": "ok", "alternate": "/work/Private"}])
def test_custom_contract_rejects_malformed_or_unknown_argument_fields(arguments):
    active = custom_policy([custom_contract()])
    decision, applied = path.authorize_executor_tool_call(active,
        {"function": {"name": "inspect_format", "arguments": arguments}}, executor_cwd="/work")
    assert applied and decision.outcome is path.PathAuthorizationOutcome.DENY_AND_CONTINUE


def test_unregistered_tool_does_not_claim_path_coverage():
    active = custom_policy([])
    decision, applied = path.authorize_executor_tool_call(active,
        {"function": {"name": "inspect_format", "arguments": {"filename": "/work/Private"}}})
    assert not applied


@pytest.mark.parametrize("entries", [
    [custom_contract("read")], [custom_contract("bash")],
    [custom_contract(), custom_contract("INSPECT_FORMAT")],
    [dict(custom_contract(), operation="self_declared")],
    [dict(custom_contract(), required_fields=[])],
    [dict(custom_contract(), argument_types={"filename": "object"})],
])
def test_custom_contract_registry_rejects_ambiguous_or_unsupported_schema(entries):
    with pytest.raises(RuntimeError, match="Invalid host-owned structured tool contract registry"):
        custom_policy(entries)


def test_custom_contract_is_sealed_and_drives_debugging_classification(monkeypatch):
    import jack_kernel as kernel
    from jack_policy_integrity import _canonical_material
    active = custom_policy([custom_contract(), custom_contract("perform_operation", "mutate")])
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", active)
    assert _canonical_material("path", active, b"x" * 32) != _canonical_material("path", custom_policy([]), b"x" * 32)
    assert kernel._debugging_tool_is_direct_mutator({"function": {"name": "inspect_format"}})
    declaration = {"function": {"name": "inspect_format", "parameters": {
        "type": "object", "properties": {"filename": {"type": "string"}, "limit": {"type": "integer"}},
        "required": ["filename"],
    }}}
    assert not kernel._debugging_tool_is_direct_mutator(declaration)
    declaration["function"]["parameters"]["properties"]["limit"]["type"] = "string"
    assert kernel._debugging_tool_is_direct_mutator(declaration)
    assert kernel._debugging_tool_is_direct_mutator({"function": {"name": "perform_operation"}})
    assert kernel._debugging_tool_is_direct_mutator({"function": {"name": "unregistered_format"}})


def test_independent_http_executor_client_uses_kernel_owned_admission(monkeypatch):
    """Exercise the actual admission route without Pi or a model backend.

    Synthetic pending calls isolate protocol qualification from model behavior;
    this does not attest a remote machine or claim physical containment.
    """
    import asyncio
    import httpx
    import jack_kernel as kernel

    active = replace(custom_policy([custom_contract()]),
                     runtime_id=kernel.RUNTIME_ID, lane_id=kernel.LANE_ID)
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", active)
    monkeypatch.setattr(kernel, "CFG", replace(kernel.CFG, api_key="synthetic-independent-client-key"))
    pending = {}
    for ident, filename in (("allowed", "clock.html"), ("outside", "../other"),
                            ("restricted", "Private/file")):
        pending[ident] = {"id": ident, "type": "function", "function": {
            "name": "inspect_format", "arguments": json.dumps({"filename": filename, "limit": 5}),
        }}

    # Exercise real admission ownership and atomic terminal settlement rather
    # than substituting a snapshot function that bypasses the pending seal.
    import time
    monkeypatch.setattr(kernel.KERNEL, "_pending_authority", kernel.PendingAuthority(
        context_type=kernel.Phase4ExecutorRequestContext))
    monkeypatch.setattr(kernel.KERNEL, "_pending_tool_resumes", {})
    monkeypatch.setattr(kernel.KERNEL, "_pending_tool_resume_lock", asyncio.Lock())
    for ident, call in pending.items():
        state = kernel.PendingToolResume(
            resume_id="independent-" + ident, stage_key="thesis",
            history=[{"role": "user", "content": "Inspect a file"},
                     {"role": "assistant", "tool_calls": [call]}],
            secondary_system="", usage={}, tools=None, tool_choice="auto",
            expected_tool_call_ids=(ident,), created_at=time.time(),
        )
        kernel.KERNEL._pending_authority.register(state)
        kernel.KERNEL._pending_tool_resumes[ident] = state

    def body(ident):
        return {
            "protocol_version": 1, "runtime_id": kernel.RUNTIME_ID,
            "lane_id": kernel.LANE_ID, "tool_call_id": ident,
            "tool_name": "inspect_format",
            "arguments": json.loads(pending[ident]["function"]["arguments"]),
            "executor_cwd": "/work", "executor_platform": "linux",
        }

    async def check():
        headers = {"Authorization": "Bearer synthetic-independent-client-key"}
        route = "/jack/security/path-admission"
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=kernel.APP),
                                     base_url="http://test.invalid") as client:
            assert (await client.post(route, json=body("allowed"))).status_code == 401
            for ident, expected in (("allowed", "ALLOW"), ("outside", "DENY_AND_CONTINUE"),
                                    ("restricted", "HARD_INTERRUPT")):
                response = await client.post(route, json=body(ident), headers=headers)
                assert response.status_code == 200, response.text
                result = response.json()
                assert result["contract_applied"] is True
                assert result["outcome"] == expected
                assert result["tool_call_id"] == ident
            # The restricted transaction cannot be admitted again or resumed.
            assert (await client.post(route, json=body("restricted"), headers=headers)).status_code == 409
            changed = body("allowed")
            changed["arguments"]["filename"] = "Private/file"
            assert (await client.post(route, json=changed, headers=headers)).status_code == 409
            changed = body("allowed")
            changed["lane_id"] = "unowned-lane"
            assert (await client.post(route, json=changed, headers=headers)).status_code == 409
            changed = body("allowed")
            changed["workspace_root"] = "/"
            assert (await client.post(route, json=changed, headers=headers)).status_code == 400

    asyncio.run(check())


@pytest.mark.parametrize("mode", [None, "bounded", "represented"])
def test_live_workspace_listing_with_unclassified_shell_syntax_does_not_block(mode):
    active = policy(mode)
    for command in ('ls -a "$(pwd)"', "ls -a | wc -l", "ls -a --color=never", 'ls -a "D:/Projects/Jack"'):
        assert authorize(active, command) is path.PathAuthorizationOutcome.ALLOW
    assert authorize(active, 'ls -a "D:/Other"') is path.PathAuthorizationOutcome.DENY_AND_CONTINUE
    assert authorize(active, 'ls -a "D:/Sensitive"') is path.PathAuthorizationOutcome.HARD_INTERRUPT


def test_unclassified_generic_executor_dialect_does_not_block_release(monkeypatch):
    import jack_kernel as kernel
    active = replace(policy(), runtime_id=kernel.RUNTIME_ID, lane_id=kernel.LANE_ID)
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", active)
    token = kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.set(None)
    try:
        call = {"id": "ordinary-shell", "type": "function", "function": {
            "name": "shell", "arguments": json.dumps({"command": "git status"}),
        }}
        allowed, errors = kernel._phase4_partition_structured_tool_calls([call])
        assert allowed == [call] and not errors
        decision, applied = path.authorize_executor_tool_call(active, call)
        assert not applied and decision.outcome is path.PathAuthorizationOutcome.ALLOW
    finally:
        kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.reset(token)


def test_planner_custom_inspection_authority_requires_host_registry_and_matching_schema(monkeypatch):
    import copy
    import jack_kernel as kernel
    active = custom_policy([custom_contract(), custom_contract("change_file", "mutate")])
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", active)
    def declaration(name):
        return {"type": "function", "function": {"name": name, "description": "read-only",
            "parameters": {"type": "object", "properties": {
                "filename": {"type": "string"}, "limit": {"type": "integer"}},
                "required": ["filename"]}}}
    offered = declaration("inspect_format")
    native = declaration("read")
    mismatched = copy.deepcopy(offered)
    mismatched["function"]["parameters"]["properties"]["limit"]["type"] = "string"
    assert kernel._coder_planner_tools([native, offered, declaration("change_file"),
        declaration("unregistered"), declaration("INSPECT_FORMAT")]) == [native, offered]
    assert kernel._coder_planner_tools([mismatched]) == []
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", custom_policy([]))
    assert kernel._coder_planner_tools([offered]) == []


@pytest.mark.parametrize("name,arguments,allowed", [
    ("inspect_format", {"filename": "clock.html", "limit": 2}, True),
    ("inspect_format", {"filename": "clock.html"}, True),
    ("inspect_format", {"filename": 5}, False),
    ("inspect_format", {"filename": "clock.html", "limit": True}, False),
    ("inspect_format", {"filename": "clock.html", "extra": "x"}, False),
    ("inspect_format", {}, False),
    ("change_file", {"filename": "clock.html"}, False),
    ("INSPECT_FORMAT", {"filename": "clock.html"}, False),
    ("unregistered", {"filename": "clock.html"}, False),
])
def test_planner_custom_inspection_proposal_contract(monkeypatch, name, arguments, allowed):
    import jack_kernel as kernel
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY",
                        custom_policy([custom_contract(), custom_contract("change_file", "mutate")]))
    call = {"id": "synthetic", "type": "function", "function": {
        "name": name, "arguments": json.dumps(arguments)}}
    assert (not kernel._coder_planner_tool_errors([call])) is allowed


def test_planner_custom_inspection_preserves_normal_path_gates(monkeypatch):
    import jack_kernel as kernel
    active = replace(custom_policy([custom_contract()]),
                     runtime_id=kernel.RUNTIME_ID, lane_id=kernel.LANE_ID)
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", active)
    def call(filename):
        return {"id": "synthetic", "type": "function", "function": {
            "name": "inspect_format", "arguments": json.dumps({"filename": filename})}}
    for target, expected in (("clock.html", path.PathAuthorizationOutcome.ALLOW),
                             ("../other", path.PathAuthorizationOutcome.DENY_AND_CONTINUE),
                             ("Private/file", path.PathAuthorizationOutcome.HARD_INTERRUPT)):
        candidate = call(target)
        assert not kernel._coder_planner_tool_errors([candidate])
        decision, applied = path.authorize_executor_tool_call(active, candidate, executor_cwd="/work")
        assert applied and decision.outcome is expected


def test_registered_mutation_capability_is_recognized_by_replay_guard(monkeypatch):
    import jack_kernel as kernel
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", custom_policy([
        custom_contract("perform_operation", "mutate"),
        custom_contract("inspect_format"),
    ]))
    args = json.dumps({"filename": "clock.html", "limit": 2})
    assert kernel._tool_call_artifact_effect("perform_operation", args) == ("MUTATION", "clock.html")
    assert kernel._tool_call_artifact_effect("inspect_format", args) == ("NONE", "clock.html")
    call = {"id": "old", "type": "function", "function": {
        "name": "perform_operation", "arguments": args}}
    signature = kernel._agentic_tool_action_signature(call)
    assert signature[2] is True
    for outcome in (kernel.TOOL_SUCCESS, kernel.TOOL_UNKNOWN, kernel.TOOL_FAILED):
        history = [{"role": "user", "content": "Perform the operation"},
                   {"role": "assistant", "tool_calls": [call], "_jack_internal_tool_exchange": True},
                   {"role": "tool", "tool_call_id": "old", "content": "receipt",
                    "_jack_internal_tool_exchange": True, "_jack_tool_outcome": outcome}]
        fresh = dict(call, id="new")
        assert kernel._recovery_repeats_completed_mutation(history, [fresh]) is (outcome != kernel.TOOL_FAILED)


def test_replay_guard_uses_explicit_failure_in_legacy_receipts_and_live_exchanges(monkeypatch):
    import jack_kernel as kernel
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", custom_policy([]))
    call = {"id": "old", "type": "function", "function": {
        "name": "write", "arguments": json.dumps({"path": "clock.html", "content": "body"})}}
    signature = kernel._agentic_tool_action_signature(call)
    user = {"role": "user", "content": "Write file"}
    assistant = {"role": "assistant", "tool_calls": [call], "_jack_internal_tool_exchange": True}
    fresh = dict(call, id="new")
    for state, expected in (("FAILED", False), ("SUCCESS", True), ("RETURNED", True)):
        receipt = {"role": "assistant", "_jack_tool_evidence_receipt": True,
                   "_jack_tool_action_signature": signature, "_jack_tool_status": state}
        assert kernel._recovery_repeats_completed_mutation([user, receipt], [fresh]) is expected
    result = {"role": "tool", "tool_call_id": "old", "content": "tool returned",
              "_jack_internal_tool_exchange": True, "_jack_internal_tool_failed": True}
    assert not kernel._recovery_repeats_completed_mutation([user, assistant, result], [fresh])


@pytest.mark.parametrize("older_outcome,latest_outcome,latest_name,valid_owner,expected", [
    ("SUCCESS", "SUCCESS", "write", True, False),
    ("UNKNOWN", "SUCCESS", "write", True, True),
    ("FAILED", "SUCCESS", "write", True, False),
    ("SUCCESS", "UNKNOWN", "write", True, True),
    ("SUCCESS", "SUCCESS", "read", True, True),
    ("SUCCESS", "SUCCESS", "write", False, True),
])
@pytest.mark.parametrize("compact", [False, True])
def test_recovery_frontier_requires_authenticated_successful_mutation(
        monkeypatch, older_outcome, latest_outcome, latest_name, valid_owner, expected, compact):
    import copy
    from types import SimpleNamespace
    import jack_kernel as kernel
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", custom_policy([]))
    stage = "extended_initial"
    def exchange(ident, name, filename, outcome):
        call = {"id": ident, "type": "function", "function": {"name": name,
            "arguments": json.dumps({"path": filename, **({"content": "body"} if name == "write" else {})})}}
        proposal = {"role": "assistant", "tool_calls": [call],
            "_jack_internal_tool_exchange": True, "_jack_stage_key": stage}
        result = {"role": "tool", "tool_call_id": ident, "content": "receipt-" + ident,
            "_jack_internal_tool_exchange": True, "_jack_tool_outcome": outcome}
        return call, proposal, result
    old, proposal, result = exchange("old", "write", "old.txt", older_outcome)
    latest, checkpoint, accepted = exchange("latest", latest_name, "new.txt", latest_outcome)
    earlier = (kernel._tool_evidence_receipts_from_group([proposal, result])
               if compact else [proposal, result])
    prior = [{"role": "user", "content": "Work on files"}, *earlier, checkpoint]
    state = SimpleNamespace(in_flight=valid_owner, stage_key=stage,
        expected_tool_call_ids=("latest",), accepted_tool_results=(copy.deepcopy(accepted),),
        history=copy.deepcopy(prior))
    token = kernel._TOOL_RECOVERY_PENDING.set(state)
    try:
        history = [*prior, accepted]
        assert kernel._recovery_repeats_completed_mutation(
            history, [dict(old, id="fresh-old")], stage_key=stage) is expected
        if latest_name == "write":
            assert kernel._recovery_repeats_completed_mutation(
                history, [dict(latest, id="fresh-latest")], stage_key=stage)
    finally:
        kernel._TOOL_RECOVERY_PENDING.reset(token)


def codex_command(cmd, **kwargs):
    return {"id": "codex-synthetic", "type": "function", "function": {
        "name": "exec_command", "arguments": json.dumps({"cmd": cmd, **kwargs}),
    }}


@pytest.mark.parametrize("cmd, kwargs, dialect, expected, applied", [
    ("Write-Output ready", {"workdir": r"D:\Projects\Jack"}, None, "ALLOW", True),
    ("Write-Output ready", {"workdir": r"D:\Other"}, None, "DENY_AND_CONTINUE", True),
    ("Write-Output ready", {"workdir": r"D:\Sensitive"}, None, "HARD_INTERRUPT", True),
    ('Get-Content "D:/Other/file.txt"', {}, "powershell", "DENY_AND_CONTINUE", True),
    ('Get-Content "D:/Sensitive/file.txt"', {}, "powershell", "HARD_INTERRUPT", True),
    ('cat ../file.txt', {"workdir": r"D:\Projects\Jack", "shell": "bash"}, None, "DENY_AND_CONTINUE", True),
    ('Get-Content "D:/Sensitive/file.txt"', {"workdir": r"D:\Other"}, "powershell", "HARD_INTERRUPT", True),
    ('Get-Content "D:/Other/file.txt"', {"shell": "pwsh.exe"}, None, "DENY_AND_CONTINUE", True),
    ('cat "D:/Other/file.txt"', {"shell": "bash"}, "powershell", "DENY_AND_CONTINUE", True),
    ("unknown-developer-tool", {}, "powershell", "ALLOW", True),
    ("unknown-developer-tool", {}, None, "ALLOW", False),
    ("unknown-developer-tool", {"shell": "unrecognized"}, "powershell", "ALLOW", False),
])
def test_codex_native_command_represented_release(cmd, kwargs, dialect, expected, applied):
    active = policy("represented")
    call = codex_command(cmd, **kwargs)
    before = json.dumps(call)
    decision, contract = path.authorize_executor_tool_call(active, call, command_dialect=dialect)
    assert (decision.outcome.value, contract) == (expected, applied)
    assert json.dumps(call) == before


def test_codex_admission_uses_actual_effective_cwd_and_dialect():
    active = policy("represented")
    call = codex_command("Write-Output ready", workdir="sub", shell="bash")
    for actual, expected in ((r"D:\Projects\Jack\sub", "ALLOW"),
                             (r"D:\Other", "DENY_AND_CONTINUE"),
                             (r"D:\Sensitive", "HARD_INTERRUPT")):
        decision, applied = path.authorize_executor_tool_call(
            active, call, executor_cwd=actual, command_dialect="powershell",
            executor_platform="win32", at_executor_admission=True,
        )
        assert applied and decision.outcome.value == expected


def test_codex_release_contract_uses_transport_dialect_and_preserves_unknown_tools(monkeypatch):
    import jack_kernel as kernel
    active = replace(policy("represented"), runtime_id=kernel.RUNTIME_ID, lane_id=kernel.LANE_ID)
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", active)
    context = kernel.Phase4ExecutorRequestContext(
        protocol_version=1, runtime_id=kernel.RUNTIME_ID, lane_id=kernel.LANE_ID,
        cwd=r"D:\Projects\Jack", platform="win32", adapter="codex",
        command_dialect="powershell",
    )
    token = kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.set(context)
    try:
        allowed_call = codex_command("Write-Output ready", workdir=r"D:\Projects\Jack")
        denied = codex_command('Get-Content "D:/Other/file.txt"')
        denied["id"] = "outside"
        unknown = {"id": "other", "type": "function", "function": {
            "name": "unrelated_tool", "arguments": '{"cmd":"Get-Content D:/Sensitive/file.txt"}',
        }}
        released, errors = kernel._phase4_partition_structured_tool_calls([denied, allowed_call, unknown])
        assert released == [allowed_call, unknown]
        assert len(errors) == 1 and "OUTSIDE_WORKSPACE" in errors[0]
        with pytest.raises(kernel.Phase4RestrictedPathInterrupt):
            kernel._phase4_partition_structured_tool_calls([
                allowed_call, codex_command('Get-Content "D:/Sensitive/file.txt"')])
    finally:
        kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.reset(token)


def test_codex_workdir_relative_uses_release_base_without_double_resolution():
    active = policy("represented")
    call = codex_command("Write-Output ready", workdir="..")
    release, applied = path.authorize_executor_tool_call(
        active, call, executor_cwd=r"D:\Projects\Jack\sub", command_dialect="powershell",
    )
    assert applied and release.outcome is path.PathAuthorizationOutcome.ALLOW
    admitted, applied = path.authorize_executor_tool_call(
        active, call, executor_cwd=r"D:\Projects\Jack", command_dialect="powershell",
        at_executor_admission=True,
    )
    assert applied and admitted.outcome is path.PathAuthorizationOutcome.ALLOW


@pytest.mark.parametrize("command", [
    r'Get-Content -LiteralPath "D:\Sensitive\fixture.txt"',
    r'Set-Content -LiteralPath "D:\Sensitive\fixture.txt" -Value "fixture"',
    r'cmd /c type "D:\Sensitive\fixture.txt"',
])
def test_codex_recognized_filesystem_missing_shell_recovery_then_never(monkeypatch, command):
    """Synthetic release cases based on the reported operation classes.

    These do not substitute for replaying the actual live event arguments.
    Missing metadata is recoverable; a positive NEVER target interrupts
    the whole batch even when an independent authorized sibling exists.
    """
    import jack_kernel as kernel
    active = replace(policy("represented"), runtime_id=kernel.RUNTIME_ID,
                     lane_id=kernel.LANE_ID)
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", active)
    token = kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.set(None)
    try:
        sibling = codex_command("Write-Output ready", workdir=r"D:\Projects\Jack")
        sibling["id"] = "allowed"
        unknown_shell = codex_command(command, workdir=r"D:\Projects\Jack")
        released, errors = kernel._phase4_partition_structured_tool_calls(
            [sibling, unknown_shell])
        assert released == [sibling]
        assert len(errors) == 1
        assert "COMMAND_SHELL_DEFAULT_MISSING" in errors[0]
        assert "no forbidden target was established" in errors[0]
        assert r"D:\Sensitive" not in errors[0]
        known_shell = codex_command(command, workdir=r"D:\Projects\Jack",
                                    shell="powershell")
        with pytest.raises(kernel.Phase4RestrictedPathInterrupt):
            kernel._phase4_partition_structured_tool_calls([sibling, known_shell])
    finally:
        kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.reset(token)


def test_codex_recoverable_shell_selection_preserves_authorized_operation(monkeypatch):
    import jack_kernel as kernel
    active = replace(policy("represented"), runtime_id=kernel.RUNTIME_ID,
                     lane_id=kernel.LANE_ID)
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", active)
    token = kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.set(None)
    try:
        command = 'Get-Content -LiteralPath "allowed.txt"'
        pending = codex_command(command, workdir=r"D:\Projects\Jack")
        released, errors = kernel._phase4_partition_structured_tool_calls([pending])
        assert not released and len(errors) == 1
        corrected = codex_command(command, workdir=r"D:\Projects\Jack",
                                  shell="powershell")
        released, errors = kernel._phase4_partition_structured_tool_calls([corrected])
        assert released == [corrected] and not errors
    finally:
        kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.reset(token)


@pytest.mark.parametrize("registered", [False, True])
def test_synthetic_read_file_contract_requires_explicit_host_registration(registered):
    # This fixture deliberately models only an exact one-path read schema.
    # No inference from a custom tool name or model-supplied description.
    contract = {"name": "read_file", "operation": "inspect",
                "path_fields": ["path"], "argument_types": {"path": "string"},
                "required_fields": ["path"]}
    active = custom_policy([contract] if registered else [])
    for target, expected in (
        ("/work/allowed.txt", path.PathAuthorizationOutcome.ALLOW),
        ("/work/Private/fixture.txt", path.PathAuthorizationOutcome.HARD_INTERRUPT),
        ("/outside/fixture.txt", path.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    ):
        call = {"function": {"name": "read_file", "arguments": {"path": target}}}
        decision, covered = path.authorize_executor_tool_call(
            active, call, executor_cwd="/work", at_executor_admission=True)
        assert covered is registered
        assert decision.outcome is (expected if registered else path.PathAuthorizationOutcome.ALLOW)


def test_codex_missing_and_unsupported_shell_have_distinct_recovery_notices(monkeypatch):
    import jack_kernel as kernel
    active = replace(policy("represented"), runtime_id=kernel.RUNTIME_ID,
                     lane_id=kernel.LANE_ID)
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", active)
    token = kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.set(None)
    try:
        for shell, code in [(None, "COMMAND_SHELL_DEFAULT_MISSING"),
                            ("unsupported-shell", "COMMAND_CONTRACT_AMBIGUOUS")]:
            call = codex_command("Get-Content allowed.txt", workdir=r"D:\Projects\Jack", shell=shell)
            released, errors = kernel._phase4_partition_structured_tool_calls([call])
            assert not released and len(errors) == 1
            assert code in errors[0]
            assert "no forbidden target was established" in errors[0]
            assert not kernel._immutable_path_denial(errors)
    finally:
        kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.reset(token)



@pytest.mark.parametrize("tool_name,arguments", [
    ("exec_command", {"cmd": "Get-Content allowed.txt"}),
    ("apply_patch", {"input": "*** Begin Patch\n*** Add File: allowed.txt\n+fixture\n*** End Patch"}),
])
def test_repeated_native_authority_recovery_advises_without_exhaustion(monkeypatch, tool_name, arguments):
    import jack_kernel as kernel
    active = replace(policy("represented"), runtime_id=kernel.RUNTIME_ID,
                     lane_id=kernel.LANE_ID)
    monkeypatch.setattr(kernel, "_RUNTIME_PATH_POLICY", active)
    ctx = kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.set(None)
    state = kernel.ToolRecoveryState()
    tracker = kernel._TOOL_RECOVERY_STATE.set(state)
    try:
        history = [{"role": "user", "content": "complete the fixture"},
                   {"role": "assistant", "content": "completed work retained"}]
        for i in range(2):
            call = {"id": f"withheld-{i}", "type": "function",
                    "function": {"name": tool_name, "arguments": json.dumps(arguments)}}
            released, errors = kernel._phase4_partition_structured_tool_calls([call])
            assert not released and len(errors) == 1
            assert "could not establish path authority" in errors[0]
            message = {"content": "useful draft", "tool_calls": [call]}
            history = kernel._tool_recovery_check(
                history, message, errors, "extended_initial", "", {}, path_denial=True)
            assert ("JACK NATIVE TOOL RECOVERY GUIDANCE" in history[-1]["content"]) is (i == 1)
            assert not state.exhausted and not state.last_policy_denial
        assert history[1]["content"] == "completed work retained"
        assert state.consecutive_failures == 2
        if tool_name == "apply_patch":
            assert "Move to" in history[-1]["content"]
            assert "context lines" in history[-1]["content"]
    finally:
        kernel._TOOL_RECOVERY_STATE.reset(tracker)
        kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.reset(ctx)
