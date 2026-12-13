from __future__ import annotations

import json

import pytest

import jack_kernel as kernel
import jack_path_policy as policy


HOST_ENV = {
    "SystemRoot": r"C:\Windows",
    "WINDIR": r"C:\Windows",
    "SystemDrive": "C:",
    "USERPROFILE": r"C:\Users\Operator",
}


def build(*, workspace=r"D:\Projects\Jack", never=()):
    return policy.build_runtime_path_policy(
        runtime_id="runtime",
        lane_id="lane",
        raw_json=json.dumps(
            {
                "version": 1,
                "workspace_root": workspace,
                "never_paths": list(never),
            }
        ),
        host_environment=HOST_ENV,
    )


def call(name, command):
    return {
        "id": "call-command",
        "type": "function",
        "function": {
            "name": name,
            "arguments": json.dumps({"command": command}),
        },
    }


@pytest.mark.parametrize(
    "command",
    ("git status",),
)
def test_bash_common_workspace_scoped_developer_commands_remain_usable(command):
    decision = policy.authorize_command_tool_call(
        build(),
        call("bash", command),
        executor_cwd=r"D:\Projects\Jack",
        command_dialect="bash",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


@pytest.mark.parametrize(
    "command",
    ("Get-Process",),
)
def test_powershell_pathless_diagnostics_remain_usable_under_workspace_lock(command):
    decision = policy.authorize_command_tool_call(
        build(),
        call("powershell", command),
        executor_cwd=r"D:\Projects\Jack",
        command_dialect="powershell",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


@pytest.fixture
def kernel_policy(monkeypatch):
    original = kernel._RUNTIME_PATH_POLICY
    kernel._RUNTIME_PATH_POLICY = policy.build_runtime_path_policy(
        runtime_id=kernel.RUNTIME_ID,
        lane_id=kernel.LANE_ID,
        raw_json=json.dumps(
            {
                "version": 1,
                "workspace_root": r"D:\Projects\Jack",
                "never_paths": [],
            }
        ),
        host_environment=HOST_ENV,
    )
    yield
    kernel._RUNTIME_PATH_POLICY = original


def admission(tool_name, command, dialect):
    return {
        "protocol_version": 1,
        "runtime_id": kernel.RUNTIME_ID,
        "lane_id": kernel.LANE_ID,
        "tool_call_id": "call-command-admission",
        "tool_name": tool_name,
        "arguments": {"command": command},
        "executor_cwd": r"D:\Projects\Jack",
        "executor_platform": "win32",
        "command_dialect": dialect,
    }


def test_command_dialect_is_executor_fact_not_policy_override(kernel_policy):
    forged = admission("bash", "git status", "bash")
    forged["workspace_root"] = None

    with pytest.raises(kernel.HTTPException) as caught:
        kernel._phase4_executor_admission_decision(forged)

    assert caught.value.status_code == 400


def test_static_never_target_wins_even_when_rest_of_bash_command_is_dynamic():
    decision = policy.authorize_command_tool_call(
        build(workspace=None),
        call(
            "bash",
            r'cat "C:\Windows\System32\cmd.exe" && echo "$HOME"',
        ),
        executor_cwd=r"D:\Ordinary",
        command_dialect="bash",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE


def test_static_never_target_wins_even_when_rest_of_powershell_command_is_dynamic():
    decision = policy.authorize_command_tool_call(
        build(workspace=None),
        call(
            "powershell",
            r'Get-Content -LiteralPath "C:\Windows\System32\cmd.exe"; Write-Output $p',
        ),
        executor_cwd=r"D:\Ordinary",
        command_dialect="powershell",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE


def test_pathless_diagnostic_does_not_hard_only_because_unlocked_cwd_is_restricted():
    decision = policy.authorize_command_tool_call(
        build(workspace=None),
        call("powershell", "Get-Process"),
        executor_cwd=r"C:\Windows",
        command_dialect="powershell",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


@pytest.mark.parametrize("dialect", [4])
def test_malformed_command_dialect_metadata_is_rejected(kernel_policy, dialect):
    with pytest.raises(kernel.HTTPException) as caught:
        kernel._phase4_executor_admission_decision(admission("shell", "git status", dialect))
    assert caught.value.status_code == 400


def test_unknown_dialect_does_not_remove_exact_tool_path_authority(kernel_policy):
    decision = kernel._phase4_executor_admission_decision(
        admission("bash", "cat ../Outside/file.txt", "fish")
    )
    assert decision["outcome"] == "DENY_AND_CONTINUE"
    assert decision["contract_applied"] is True


@pytest.mark.parametrize(
    "command",
    ("env FOO=1 cat ../Outside/secret.txt",),
)
def test_bash_adversarial_forms_do_not_bypass_workspace_lock(command):
    decision = policy.authorize_command_tool_call(
        build(),
        call("bash", command),
        executor_cwd=r"D:\Projects\Jack",
        command_dialect="bash",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE


@pytest.mark.parametrize(
    "command",
    ("echo ok\nprintenv",),
)
def test_bash_ambiguous_forms_remain_usable_when_workspace_lock_is_off(command):
    decision = policy.authorize_command_tool_call(
        build(workspace=None),
        call("bash", command),
        executor_cwd=r"D:\Ordinary",
        command_dialect="bash",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


def test_bash_env_wrapper_with_inside_target_remains_usable():
    decision = policy.authorize_command_tool_call(
        build(),
        call("bash", "env FOO=1 cat README.md"),
        executor_cwd=r"D:\Projects\Jack",
        command_dialect="bash",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


def test_bash_background_operator_preserves_positive_never_detection():
    decision = policy.authorize_command_tool_call(
        build(workspace=None),
        call(
            "bash",
            r'echo ok & cat "C:\Windows\System32\drivers\etc\hosts"',
        ),
        executor_cwd=r"D:\Ordinary",
        command_dialect="bash",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE


def test_bash_cwd_mutation_sequence_is_unclassified_not_contained():
    decision = policy.authorize_command_tool_call(
        build(),
        call("bash", r"cd ..; cat ..\Outside\secret.txt"),
        executor_cwd=r"D:\Projects\Jack\subdir",
        command_dialect="bash",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert decision.canonical_target is None
    assert "unclassified" in decision.reason


@pytest.mark.parametrize("command, expected", [(r'Get-Content ("..\Out" + "side\secret.txt")', "ALLOW")])
def test_powershell_expression_coverage_distinguishes_known_targets_from_unknown_effects(command, expected):
    decision = policy.authorize_command_tool_call(
        build(),
        call("powershell", command),
        executor_cwd=r"D:\Projects\Jack",
        command_dialect="powershell",
    )
    assert decision.outcome.value == expected
    if expected == "ALLOW":
        assert decision.canonical_target is None
        assert "unclassified" in decision.reason


def test_powershell_cwd_mutation_sequence_is_unclassified_not_contained():
    decision = policy.authorize_command_tool_call(
        build(),
        call(
            "powershell",
            r"Set-Location ..; Get-Content ..\Outside\secret.txt",
        ),
        executor_cwd=r"D:\Projects\Jack\subdir",
        command_dialect="powershell",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert decision.canonical_target is None
    assert "unclassified" in decision.reason


@pytest.mark.parametrize(
    "command",
    (r'Get-Content ("..\Out" + "side\secret.txt")',),
)
def test_powershell_ambiguous_forms_remain_usable_without_workspace_lock(command):
    decision = policy.authorize_command_tool_call(
        build(workspace=None),
        call("powershell", command),
        executor_cwd=r"D:\Ordinary",
        command_dialect="powershell",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


def test_quoted_literal_parentheses_are_not_misclassified_as_expression_syntax():
    decision = policy.authorize_command_tool_call(
        build(),
        call(
            "powershell",
            r'Get-Content -LiteralPath ".\file(1).txt"',
        ),
        executor_cwd=r"D:\Projects\Jack",
        command_dialect="powershell",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


@pytest.mark.parametrize(
    "dialect, command",
    (("bash", 'unknown-inspector "C:/Boot/BCD"'),),
)
def test_unknown_command_preserves_positive_never_targets_without_workspace_lock(dialect, command):
    active = build(workspace=None, never=(r"D:\Sensitive",))
    extraction = policy.extract_command_paths(dialect, {"command": command})
    assert extraction.applicable and extraction.ambiguous
    assert extraction.targets
    decision = policy.authorize_command_tool_call(
        active, call(dialect, command),
        executor_cwd=r"D:\Ordinary", command_dialect=dialect,
    )
    assert decision.outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT


@pytest.mark.parametrize("dialect", ("bash",))
def test_unknown_command_keeps_workspace_and_ambiguity_contract(dialect):
    command = 'unknown-inspector "D:/Projects/Jack/file.txt" https://example.invalid/repo'
    extraction = policy.extract_command_paths(dialect, {"command": command})
    assert extraction.ambiguous
    assert extraction.targets == ("D:/Projects/Jack/file.txt",)
    for workspace, expected in (
        (None, policy.PathAuthorizationOutcome.ALLOW),
        (r"D:\Projects\Jack", policy.PathAuthorizationOutcome.ALLOW),
    ):
        decision = policy.authorize_command_tool_call(
            build(workspace=workspace), call(dialect, command),
            executor_cwd=r"D:\Projects\Jack", command_dialect=dialect,
        )
        assert decision.outcome is expected
        if workspace is not None:
            assert "unclassified" in decision.reason


@pytest.mark.parametrize("command", [r'find "D:\Projects\Jack"'])
def test_read_only_find_workspace_inspection(command):
    for workspace in (None, r"D:\Projects\Jack"):
        decision = policy.authorize_command_tool_call(
            build(workspace=workspace), call("bash", command),
            executor_cwd=r"D:\Projects\Jack", command_dialect="bash",
        )
        assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


@pytest.mark.parametrize("command, expected", [(r'find "D:\Outside"', "DENY_AND_CONTINUE")])
def test_find_preserves_positive_targets_without_claiming_unclassified_effects(command, expected):
    decision = policy.authorize_command_tool_call(
        build(), call("bash", command),
        executor_cwd=r"D:\Projects\Jack", command_dialect="bash",
    )
    assert decision.outcome.value == expected
    if expected == "ALLOW":
        assert "unclassified" in decision.reason


def test_find_explicit_never_root_remains_hard_interrupt():
    for workspace in (None, r"D:\Projects\Jack"):
        decision = policy.authorize_command_tool_call(
            build(workspace=workspace, never=(r"D:\Projects\Jack\Private",)),
            call("bash", r'find "D:\Projects\Jack\Private" -maxdepth 1'),
            executor_cwd=r"D:\Projects\Jack", command_dialect="bash",
        )
        assert decision.outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT


@pytest.mark.parametrize("dialect, command", [("bash", "ls -la .\ncat clock.html")])
def test_literal_commands_are_not_rejected_for_harmless_syntax(dialect, command):
    facts = policy.extract_command_paths(dialect, {"command": command})
    assert facts.applicable and not facts.ambiguous and not facts.error
    decision, applied = policy.authorize_executor_tool_call(
        build(), call(dialect, command),
        executor_cwd=r"D:\Projects\Jack", command_dialect=dialect,
    )
    assert applied and decision.outcome is policy.PathAuthorizationOutcome.ALLOW


@pytest.mark.parametrize("dialect, command", [("bash", 'ls -la .\ncat "../Outside/clock[1].html"')])
def test_literal_command_contract_preserves_workspace_membership(dialect, command):
    result = policy.authorize_command_tool_call(
        build(), call(dialect, command),
        executor_cwd=r"D:\Projects\Jack", command_dialect=dialect,
    )
    assert result.outcome is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE


@pytest.mark.parametrize("dialect, command", [("bash", 'ls -la .\ncat "D:/Sensitive/clock[1].html"')])
def test_literal_command_contract_preserves_explicit_never_authority(dialect, command):
    result = policy.authorize_command_tool_call(
        build(never=(r"D:\Sensitive",)), call(dialect, command),
        executor_cwd=r"D:\Projects\Jack", command_dialect=dialect,
    )
    assert result.outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT


@pytest.mark.parametrize("dialect, command, expected", [("bash", 'cat "clock[1].html"\ncd ..\ncat clock.html', "DENY_AND_CONTINUE")])
def test_literal_lane_does_not_confuse_unresolved_effects_with_positive_escapes(dialect, command, expected):
    facts = policy.extract_command_paths(dialect, {"command": command})
    assert facts.ambiguous
    result = policy.authorize_command_tool_call(
        build(), call(dialect, command),
        executor_cwd=r"D:\Projects\Jack", command_dialect=dialect,
    )
    assert result.outcome.value == expected
    if expected == "ALLOW":
        assert "unclassified" in result.reason


def test_executor_authorization_extracts_command_once(monkeypatch):
    original = policy.extract_command_paths
    count = 0
    def counted(*args, **kwargs):
        nonlocal count
        count += 1
        return original(*args, **kwargs)
    monkeypatch.setattr(policy, "extract_command_paths", counted)
    decision, applied = policy.authorize_executor_tool_call(
        build(), call("bash", "ls -la ."),
        executor_cwd=r"D:\Projects\Jack", command_dialect="bash",
    )
    assert applied and decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert count == 1


def test_request_wide_shell_metadata_does_not_classify_unrelated_custom_tools(kernel_policy):
    context = kernel.Phase4ExecutorRequestContext(
        protocol_version=1, runtime_id=kernel.RUNTIME_ID, lane_id=kernel.LANE_ID,
        cwd=r"D:\Projects\Jack", platform="win32", adapter="independent-test",
        command_dialect="bash",
    )
    token = kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.set(context)
    try:
        custom = {"id": "vision", "type": "function", "function": {
            "name": "describe_image", "arguments": json.dumps({"image_path": "clock.png"}),
        }}
        allowed, errors = kernel._phase4_partition_structured_tool_calls([custom])
        assert allowed == [custom] and not errors
    finally:
        kernel._PHASE4_EXECUTOR_REQUEST_CONTEXT.reset(token)


@pytest.mark.parametrize("command", ['rg "/v1/models" .'])
def test_windows_non_path_arguments_do_not_become_workspace_violations(command):
    result = policy.authorize_command_tool_call(
        build(), call("bash", command), executor_cwd=r"D:\Projects\Jack",
        executor_platform="win32", command_dialect="bash",
    )
    assert result.outcome is policy.PathAuthorizationOutcome.ALLOW


@pytest.mark.parametrize("command, expected", [('unknown-tool D:/Outside/file.txt', "DENY_AND_CONTINUE")])
def test_windows_non_path_argument_correction_retains_positive_targets(command, expected):
    result = policy.authorize_command_tool_call(
        build(never=(r"D:\Sensitive",)), call("bash", command),
        executor_cwd=r"D:\Projects\Jack", executor_platform="win32",
        command_dialect="bash",
    )
    assert result.outcome.value == expected


def test_represented_unresolved_shell_expansion_continues_independent_target_checks(monkeypatch):
    # Exercise the release contract at the extraction/preparation seam;
    # the actual shell is not evaluated or simulated.
    original = policy._prepare_command_target

    def prepare(active, target, **kwargs):
        if target == "unresolved.txt":
            raise policy.RepresentedPathAmbiguous("synthetic unresolved shell expansion")
        return original(active, target, **kwargs)

    monkeypatch.setattr(policy, "_prepare_command_target", prepare)
    for command, expected in (
        ("cat unresolved.txt", policy.PathAuthorizationOutcome.ALLOW),
        ("cat unresolved.txt D:/Outside/file.txt", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
        ("cat unresolved.txt D:/Sensitive/file.txt", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
    ):
        result = policy.authorize_command_tool_call(
            build(never=(r"D:\Sensitive",)), call("bash", command),
            executor_cwd=r"D:\Projects\Jack", command_dialect="bash",
        )
        assert result.outcome is expected
        if expected is policy.PathAuthorizationOutcome.ALLOW:
            assert "unclassified" in result.reason


@pytest.mark.parametrize("dialect,command,target", [
    ("bash", 'head -n 20 "D:/Projects/Jack/app.py"', "D:/Projects/Jack/app.py"),
    ("bash", 'tail --lines 50 "D:/Projects/Jack/app.py"', "D:/Projects/Jack/app.py"),
    ("bash", 'mkdir -m 0755 "D:/Projects/Jack/out"', "D:/Projects/Jack/out"),
    ("powershell", r"Get-Content -Encoding UTF8 -Path D:\Projects\Jack\app.py", r"D:\Projects\Jack\app.py"),
    ("powershell", r"Get-Content -Tail 20 -LiteralPath D:\Projects\Jack\app.py", r"D:\Projects\Jack\app.py"),
    ("powershell", r"Get-ChildItem -Depth 2 -Path D:\Projects\Jack", r"D:\Projects\Jack"),
])
def test_omni_scalar_options_do_not_require_an_executor_cwd(dialect, command, target):
    facts = policy.extract_command_paths(dialect, {"command": command}, command_dialect=dialect)
    assert facts.targets == (target,)
    assert not facts.uses_executor_cwd
    decision = policy.authorize_command_tool_call(
        build(), call(dialect, command), executor_cwd=None, command_dialect=dialect)
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


@pytest.mark.parametrize("dialect,command", [
    ("bash", 'head -n 20 "D:/Projects/Jack/Private/secret.txt"'),
    ("powershell", r"Get-Content -Encoding UTF8 -Path D:\Projects\Jack\Private\secret.txt"),
])
def test_omni_scalar_options_never_hide_a_restricted_target(dialect, command):
    decision = policy.authorize_command_tool_call(
        build(never=(r"D:\Projects\Jack\Private",)), call(dialect, command),
        executor_cwd=None, command_dialect=dialect)
    assert decision.outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT


def test_omni_path_shaped_or_post_delimiter_values_remain_operands():
    facts = policy.extract_command_paths(
        "bash", {"command": "head -- -n 20 D:/Projects/Jack/app.py"}, command_dialect="bash")
    assert "-n" in facts.targets and "20" in facts.targets
    facts = policy.extract_command_paths(
        "powershell", {"command": r"Get-Content -Encoding D:\Private\secret.txt -Path D:\Projects\Jack\app.py"},
        command_dialect="powershell")
    assert r"D:\Private\secret.txt" in facts.targets


@pytest.mark.parametrize("dialect,command,targets", [
    ("bash", "cp -tD:/Projects/Jack/out D:/Projects/Jack/app.py",
     ("D:/Projects/Jack/out", "D:/Projects/Jack/app.py")),
    ("bash", "mv --target-directory D:/Projects/Jack/out D:/Projects/Jack/app.py",
     ("D:/Projects/Jack/out", "D:/Projects/Jack/app.py")),
    ("bash", "cp --target-directory=D:/Projects/Jack/out D:/Projects/Jack/app.py",
     ("D:/Projects/Jack/out", "D:/Projects/Jack/app.py")),
    ("powershell", r"Get-Content -LiteralPath:D:\Projects\Jack\app.py -Tail:20",
     (r"D:\Projects\Jack\app.py",)),
    ("powershell", r"Copy-Item -Path:D:\Projects\Jack\app.py -Destination:D:\Projects\Jack\out",
     (r"D:\Projects\Jack\app.py", r"D:\Projects\Jack\out")),
])
def test_omni_attached_path_options_preserve_real_operands(dialect, command, targets):
    facts = policy.extract_command_paths(dialect, {"command": command}, command_dialect=dialect)
    assert facts.targets == targets
    assert not facts.uses_executor_cwd
    assert not facts.ambiguous
    decision = policy.authorize_command_tool_call(
        build(), call(dialect, command), executor_cwd=None, command_dialect=dialect)
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


@pytest.mark.parametrize("dialect,command", [
    ("bash", "cp -tD:/Sensitive D:/Projects/Jack/app.py"),
    ("bash", "mv --target-directory=D:/Sensitive D:/Projects/Jack/app.py"),
    ("bash", "cp D:/Sensitive/secret.txt"),
    ("powershell", r"Get-Content -LiteralPath:D:\Sensitive\secret.txt"),
    ("powershell", r"Copy-Item -Path D:\Projects\Jack\app.py -Destination:D:\Sensitive"),
])
def test_omni_attached_or_incomplete_operands_reach_existing_never_gate(dialect, command):
    decision = policy.authorize_command_tool_call(
        build(never=(r"D:\Sensitive",)), call(dialect, command),
        executor_cwd=None, command_dialect=dialect)
    assert decision.outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT


def test_omni_target_directory_option_does_not_reinterpret_post_delimiter_filename():
    facts = policy.extract_command_paths(
        "bash", {"command": "cp -- --target-directory=out D:/Projects/Jack/destination"},
        command_dialect="bash")
    assert facts.targets == ("--target-directory=out", "D:/Projects/Jack/destination")
