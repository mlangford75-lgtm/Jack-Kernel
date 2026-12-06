from __future__ import annotations

import dataclasses
import json

import pytest

import jack_path_policy as policy


HOST_ENV = {
    "SystemRoot": r"C:\Windows",
    "WINDIR": r"C:\Windows",
    "SystemDrive": "C:",
    "USERPROFILE": r"C:\Users\Operator",
    "TEMP": r"C:\Users\Operator\AppData\Local\Temp",
    "TMP": r"C:\Users\Operator\AppData\Local\Temp",
}


def build(
    *,
    workspace=r"D:\Projects\Jack",
    never=(),
):
    return policy.build_runtime_path_policy(
        runtime_id="runtime-phase4",
        lane_id="lane-phase4",
        raw_json=json.dumps(
            {
                "version": 1,
                "workspace_root": workspace,
                "never_paths": list(never),
            }
        ),
        host_environment=HOST_ENV,
    )


def test_runtime_path_policy_is_frozen_and_owner_bound():
    active = build()

    assert active.runtime_id == "runtime-phase4"
    assert active.lane_id == "lane-phase4"
    assert active.workspace_root == r"d:\projects\jack"

    with pytest.raises(dataclasses.FrozenInstanceError):
        active.workspace_root = r"d:\other"


@pytest.mark.parametrize(
    "runtime_id,lane_id",
    (
        ("", "lane"),
        ("runtime", ""),
    ),
)
def test_policy_rejects_empty_owner_identity(runtime_id, lane_id):
    with pytest.raises(ValueError):
        policy.RuntimePathPolicy(
            runtime_id=runtime_id,
            lane_id=lane_id,
            workspace_root=None,
            never_roots=(),
            _path_environment=(),
        )


def test_host_policy_json_has_strict_shape():
    raw = json.dumps(
        {
            "version": 1,
            "workspace_root": r"D:\Projects\Jack",
            "never_paths": [],
            "caller_override": r"C:\\",
        }
    )

    with pytest.raises(
        RuntimeError,
        match="unsupported top-level fields",
    ):
        policy.build_runtime_path_policy(
            runtime_id="runtime",
            lane_id="lane",
            raw_json=raw,
            host_environment=HOST_ENV,
        )


def test_default_never_roots_are_host_derived_and_cannot_be_removed():
    active = build(never=())

    assert r"c:\windows" in active.never_roots
    assert r"c:\boot" in active.never_roots
    assert r"c:\recovery" in active.never_roots
    assert r"c:\system volume information" in active.never_roots


def test_user_never_roots_are_cumulative():
    active = build(
        never=[r"E:\CrownJewels"],
    )

    assert r"c:\windows" in active.never_roots
    assert r"e:\crownjewels" in active.never_roots


def test_workspace_cannot_be_configured_inside_never_root():
    with pytest.raises(
        RuntimeError,
        match="workspace_root cannot be inside a NEVER root",
    ):
        build(workspace=r"C:\Windows\SystemTemp")

    # Factory Temp is a supported exception, but user-defined NEVER wins.
    assert build(workspace=r"C:\Windows\Temp").workspace_enabled
    with pytest.raises(RuntimeError, match="workspace_root cannot be inside a NEVER root"):
        build(workspace=r"C:\Windows\Temp", never=[r"C:\Windows"])


@pytest.mark.parametrize(
    "raw",
    (
        r"D:\Projects\Jack\src\engine.py",
        r"d:/projects/jack/src/engine.py",
        r'"D:\Projects\Jack\src\engine.py"',
    ),
)
def test_inside_workspace_is_allowed_across_case_separator_and_quotes(raw):
    decision = policy.authorize_represented_path(
        build(),
        raw,
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert decision.canonical_target == r"d:\projects\jack\src\engine.py"


def test_relative_target_requires_executor_cwd_under_workspace_lock():
    active = build()

    without_executor = policy.authorize_represented_path(
        active,
        r"src\engine.py",
    )
    assert (
        without_executor.outcome
        is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    )

    with_executor = policy.authorize_represented_path(
        active,
        r"src\engine.py",
        executor_cwd=r"D:\Projects\Jack",
    )
    assert with_executor.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert with_executor.canonical_target == r"d:\projects\jack\src\engine.py"


def test_relative_traversal_escape_is_denied_without_destroying_policy_state():
    active = build()

    decision = policy.authorize_represented_path(
        active,
        r"..\Outside\payload.ps1",
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    )
    assert active.workspace_root == r"d:\projects\jack"


def test_absolute_outside_workspace_is_denied():
    decision = policy.authorize_represented_path(
        build(),
        r"D:\OtherProject\file.txt",
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    )


def test_sibling_prefix_does_not_bypass_workspace_lock():
    decision = policy.authorize_represented_path(
        build(workspace=r"D:\Work"),
        r"D:\Workspace\payload.txt",
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    )


def test_positive_never_match_is_hard_even_when_workspace_would_otherwise_allow():
    active = build(
        workspace=r"D:\Projects",
        never=[r"D:\Projects\Forbidden"],
    )

    decision = policy.authorize_represented_path(
        active,
        r"D:\Projects\Forbidden\secret.txt",
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    )
    assert decision.hard


@pytest.mark.parametrize(
    "raw",
    (
        r"C:\Windows\System32\drivers\etc\hosts",
        r"c:/windows/temp/../system32/cmd.exe",
        r"%WINDIR%\System32\cmd.exe",
        r"$env:WINDIR\System32\cmd.exe",
        r"${env:WINDIR}\System32\cmd.exe",
        r"\\?\C:\Windows\System32\cmd.exe",
    ),
)
def test_default_never_matching_resists_trivial_textual_bypasses(raw):
    active = build(workspace=None)

    decision = policy.authorize_represented_path(
        active,
        raw,
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    )


def test_unknown_environment_variable_is_recoverably_denied_under_workspace_lock():
    decision = policy.authorize_represented_path(
        build(),
        r"%UNKNOWN_PROJECT_ROOT%\file.txt",
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    )
    assert decision.canonical_target is None


def test_ambiguity_without_workspace_does_not_invent_a_new_restriction():
    active = build(workspace=None)

    decision = policy.authorize_represented_path(
        active,
        r"%UNKNOWN_PROJECT_ROOT%\file.txt",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert decision.canonical_target is None
    assert "no workspace lock" in decision.reason


def test_relative_path_without_workspace_does_not_use_jack_process_cwd():
    active = build(workspace=None)

    decision = policy.authorize_represented_path(
        active,
        r"src\engine.py",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert decision.canonical_target is None


@pytest.mark.parametrize(
    "raw",
    (
        r"C:relative\file.txt",
        r"\current-drive-root\file.txt",
        r"\\.\C:",
    ),
)
def test_executor_dependent_windows_forms_are_not_claimed_as_resolved(raw):
    locked = policy.authorize_represented_path(
        build(),
        raw,
    )
    unlocked = policy.authorize_represented_path(
        build(workspace=None),
        raw,
    )

    assert (
        locked.outcome
        is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    )
    assert unlocked.outcome is policy.PathAuthorizationOutcome.ALLOW

    assert locked.canonical_target is None
    assert unlocked.canonical_target is None


def test_invalid_nul_path_is_recoverably_rejected_even_without_workspace():
    decision = policy.authorize_represented_path(
        build(workspace=None),
        "C:\\safe\x00tail",
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    )


def test_policy_environment_snapshot_is_not_mutable_through_returned_mapping():
    active = build()

    copy_of_env = active.path_environment()
    copy_of_env["windir"] = r"D:\AttackerControlled"

    decision = policy.authorize_represented_path(
        active,
        r"%WINDIR%\System32\cmd.exe",
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    )
    assert decision.canonical_target == r"c:\windows\system32\cmd.exe"


def test_host_environment_changes_after_construction_do_not_redefine_policy():
    source = dict(HOST_ENV)

    active = policy.build_runtime_path_policy(
        runtime_id="runtime",
        lane_id="lane",
        raw_json=json.dumps(
            {
                "version": 1,
                "workspace_root": None,
                "never_paths": [],
            }
        ),
        host_environment=source,
    )

    source["WINDIR"] = r"D:\DifferentWindows"
    source["SystemRoot"] = r"D:\DifferentWindows"

    original = policy.authorize_represented_path(
        active,
        r"%WINDIR%\System32\cmd.exe",
    )

    changed = policy.authorize_represented_path(
        active,
        r"D:\DifferentWindows\System32\cmd.exe",
    )

    assert (
        original.outcome
        is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    )
    assert changed.outcome is policy.PathAuthorizationOutcome.ALLOW


def test_empty_host_config_preserves_default_never_policy_without_workspace():
    active = policy.build_runtime_path_policy(
        runtime_id="runtime",
        lane_id="lane",
        raw_json="",
        host_environment=HOST_ENV,
    )

    assert active.workspace_root is None
    assert r"c:\windows" in active.never_roots

    ordinary = policy.authorize_represented_path(
        active,
        r"D:\Ordinary\file.txt",
    )
    restricted = policy.authorize_represented_path(
        active,
        r"C:\Windows\System32\cmd.exe",
    )

    assert ordinary.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert (
        restricted.outcome
        is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    )


def test_path_resolution_gap_is_structural_no_filesystem_resolution_api_is_used():
    source = (
        __import__("pathlib").Path(policy.__file__)
        .read_text(encoding="utf-8")
        .lower()
    )

    forbidden = (
        ".resolve(",
        "os.path.realpath",
        "pathlib.path.resolve",
        ".stat(",
        "samefile(",
    )

    assert not any(token in source for token in forbidden)


def structured_call(name, arguments):
    return {
        "id": "call-phase4",
        "type": "function",
        "function": {
            "name": name,
            "arguments": json.dumps(arguments),
        },
    }


@pytest.mark.parametrize("tool_name", ("read", "edit", "write"))
def test_exact_pi_structured_filesystem_contracts_are_host_owned(tool_name):
    extraction = policy.extract_structured_tool_paths(
        tool_name,
        {"path": r"D:\Projects\Jack\file.txt"},
    )

    assert extraction.applicable
    assert extraction.error is None
    assert extraction.targets == (
        r"D:\Projects\Jack\file.txt",
    )


@pytest.mark.parametrize("tool_name", ("bash", "powershell", "custom_tool", "foo.read"))
def test_uncontracted_tools_are_not_reclassified_by_argument_name(tool_name):
    extraction = policy.extract_structured_tool_paths(
        tool_name,
        {"path": r"C:\Windows\System32\cmd.exe"},
    )

    assert not extraction.applicable
    assert extraction.targets == ()
    assert extraction.error is None


def test_structured_read_outside_workspace_is_denied():
    decision = policy.authorize_structured_tool_call(
        build(),
        structured_call(
            "read",
            {"path": r"D:\Outside\secret.txt"},
        ),
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    )


def test_structured_write_inside_workspace_is_allowed():
    decision = policy.authorize_structured_tool_call(
        build(),
        structured_call(
            "write",
            {
                "path": r"D:\Projects\Jack\out.txt",
                "content": "ok",
            },
        ),
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


def test_structured_never_target_is_hard():
    decision = policy.authorize_structured_tool_call(
        build(workspace=None),
        structured_call(
            "read",
            {"path": r"C:\Boot\BCD"},
        ),
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    )


def test_unadvertised_alias_does_not_gain_filesystem_authority():
    call = structured_call(
        "read",
        {
            "path": r"D:\Ordinary\file.txt",
            "file_path": r"C:\Windows\System32\cmd.exe",
        },
    )

    decision = policy.authorize_structured_tool_call(
        build(workspace=None),
        call,
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


def test_structured_tool_missing_represented_path_is_recoverably_denied():
    decision = policy.authorize_structured_tool_call(
        build(),
        structured_call(
            "write",
            {"content": "missing path"},
        ),
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    )


def test_unknown_custom_tool_remains_unclassified_not_falsely_authorized_as_filesystem():
    decision = policy.authorize_structured_tool_call(
        build(),
        structured_call(
            "custom_tool",
            {"path": r"D:\Outside\secret.txt"},
        ),
    )

    # Slice 3 does not claim this is a safe filesystem operation. It only proves
    # that unknown/custom tool semantics are not invented from an argument name.
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert "no host-owned structured path contract" in decision.reason


@pytest.mark.parametrize("tool_name", ("grep", "find", "ls"))
def test_optional_path_structured_tools_default_to_executor_cwd(tool_name):
    extraction = policy.extract_structured_tool_paths(
        tool_name,
        {},
    )

    assert extraction.applicable
    assert extraction.uses_executor_cwd
    assert extraction.targets == ()


def test_structured_relative_path_is_deferred_before_executor_admission():
    decision = policy.authorize_structured_tool_call(
        build(),
        structured_call(
            "read",
            {"path": r"src\engine.py"},
        ),
        defer_relative_without_executor=True,
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert "executor cwd" in decision.reason


def test_executor_cwd_inside_workspace_authorizes_relative_structured_path():
    decision = policy.authorize_structured_tool_call(
        build(),
        structured_call(
            "read",
            {"path": r"src\engine.py"},
        ),
        executor_cwd=r"D:\Projects\Jack",
    )

    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


def test_executor_cwd_outside_workspace_denies_relative_structured_path():
    decision = policy.authorize_structured_tool_call(
        build(),
        structured_call(
            "read",
            {"path": r"src\engine.py"},
        ),
        executor_cwd=r"D:\OtherProject",
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    )


def test_pathless_ls_outside_workspace_is_denied_by_actual_executor_cwd():
    decision = policy.authorize_structured_tool_call(
        build(),
        structured_call(
            "ls",
            {},
        ),
        executor_cwd=r"D:\OtherProject",
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    )


def test_relative_target_can_hard_match_never_after_executor_cwd_resolution():
    active = build(
        workspace=None,
        never=[r"D:\Sensitive"],
    )
    decision = policy.authorize_structured_tool_call(
        active,
        structured_call(
            "read",
            {"path": r"..\Sensitive\secret.txt"},
        ),
        executor_cwd=r"D:\Work",
    )

    assert (
        decision.outcome
        is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    )


def test_workspace_release_rewrites_relative_structured_path_to_absolute_workspace_target():
    active = build()
    original = structured_call(
        "read",
        {"path": r"src\engine.py"},
    )

    rewritten = policy.rewrite_structured_tool_call_for_workspace_release(
        active,
        original,
    )

    args = json.loads(
        rewritten["function"]["arguments"]
    )

    assert args["path"] == r"d:\projects\jack\src\engine.py"
    assert json.loads(original["function"]["arguments"])["path"] == r"src\engine.py"


@pytest.mark.parametrize("tool_name", ("grep", "find", "ls"))
def test_workspace_release_materializes_workspace_root_for_pathless_structured_tools(tool_name):
    active = build()
    rewritten = policy.rewrite_structured_tool_call_for_workspace_release(
        active,
        structured_call(tool_name, {}),
    )

    args = json.loads(
        rewritten["function"]["arguments"]
    )

    assert args["path"] == r"d:\projects\jack"


def test_workspace_release_leaves_relative_structured_target_unchanged_when_lock_disabled():
    active = build(workspace=None)
    original = structured_call(
        "read",
        {"path": r"src\engine.py"},
    )

    rewritten = policy.rewrite_structured_tool_call_for_workspace_release(
        active,
        original,
    )

    assert json.loads(rewritten["function"]["arguments"])["path"] == r"src\engine.py"


@pytest.mark.parametrize("raw, expected", (
    (r"src\UserProfile.tsx", r"d:\projects\jack\src\UserProfile.tsx"),
    (r"D:\Projects\Jack\src\README.md", r"D:\Projects\Jack\src\README.md"),
))
def test_workspace_release_preserves_windows_filename_case(raw, expected):
    active = build()
    original = structured_call("write", {"path": raw, "content": "unchanged"})
    rewritten = policy.rewrite_structured_tool_call_for_workspace_release(active, original)
    args = json.loads(rewritten["function"]["arguments"])
    assert args == {"path": expected, "content": "unchanged"}
    assert json.loads(original["function"]["arguments"])["path"] == raw
    assert active.normalize(expected) == active.normalize(raw, base_root=active.workspace_root)
    assert policy.authorize_structured_tool_call(active, rewritten).outcome is policy.PathAuthorizationOutcome.ALLOW


def test_case_preserving_release_retains_never_authority():
    active = build(never=(r"D:\Projects\Jack\Protected",))
    original = structured_call("write", {"path": r"Protected\Secret.txt", "content": "x"})
    rewritten = policy.rewrite_structured_tool_call_for_workspace_release(active, original)
    assert json.loads(rewritten["function"]["arguments"])["path"].endswith(r"Protected\Secret.txt")
    assert policy.authorize_structured_tool_call(active, rewritten).outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT


@pytest.mark.parametrize("header", [
    "cat > Filmography.html <<'EOF'",
    'cat <<"EOF" > Filmography.html',
    "cat >> Filmography.html <<EOF",
    "cat <<-'EOF' > Filmography.html",
])
def test_passive_heredoc_data_is_not_a_filesystem_operand(header):
    cmd = header + "\n<p>Artist's work</p>\n> C:/Windows/test.txt\nEOF"
    extraction = policy.extract_command_paths("bash", {"command": cmd})
    assert extraction.targets == ("Filmography.html",)
    decision = policy.authorize_command_tool_call(
        build(), structured_call("bash", {"command": cmd}),
        executor_cwd=r"D:\Projects\Jack", command_dialect="bash", executor_platform="win32",
    )
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW


def test_passive_heredoc_does_not_hide_real_protected_redirect():
    cmd = "cat > C:/Windows/test.txt <<'EOF'\n<p>ordinary content</p>\nEOF"
    decision = policy.authorize_command_tool_call(
        build(), structured_call("bash", {"command": cmd}),
        executor_cwd=r"D:\Projects\Jack", command_dialect="bash", executor_platform="win32",
    )
    assert decision.outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT


def test_passive_heredoc_does_not_hide_following_protected_command():
    cmd = "cat > Filmography.html <<'EOF'\n<p>ordinary content</p>\nEOF\nrm C:/Windows/test.txt"
    extraction = policy.extract_command_paths("bash", {"command": cmd})
    assert "Filmography.html" in extraction.targets
    assert "C:/Windows/test.txt" in extraction.targets
    assert policy.authorize_command_tool_call(
        build(), structured_call("bash", {"command": cmd}),
        executor_cwd=r"D:\Projects\Jack", command_dialect="bash", executor_platform="win32",
    ).outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT


def test_executable_or_expanding_heredoc_is_not_classified_as_passive():
    for cmd in ("bash <<'EOF'\nrm C:/Windows/test.txt\nEOF",
                "cat > file <<EOF\n$(rm C:/Windows/test.txt)\nEOF"):
        assert policy._passive_bash_heredoc_prefix(cmd)[2] is False


@pytest.mark.parametrize("dialect,target,path_style", [
    ("bash", "D:/Projects/Jack", "windows"),
    ("powershell", "D:/Projects/Jack", "windows"),
    ("bash", "/home/operator/project", "posix"),
])
def test_literal_absolute_git_status_does_not_depend_on_initial_cwd(dialect, target, path_style):
    extraction = policy.extract_command_paths(
        "bash", {"command": f"git -C '{target}' status --short"},
        command_dialect=dialect, path_style=path_style,
    )
    assert extraction.targets == (target,)
    assert not extraction.uses_executor_cwd
    assert not extraction.ambiguous


@pytest.mark.parametrize("command", [
    "git -C relative status",
    "git -C D:/Projects/Jack -C relative status",
    "git -C D:/Projects/Jack status > result.txt",
    "git -C D:/Projects/Jack status -- relative.txt",
    "git -C D:/Projects/Jack commit",
    "git -C D:/Projects/Jack status && git status",
])
def test_other_git_invocations_retain_existing_cwd_dependency(command):
    extraction = policy.extract_command_paths("bash", {"command": command})
    assert extraction.uses_executor_cwd


def test_absolute_git_status_target_retains_path_authority():
    active = build(never=(r"D:\Projects\Jack\Protected",))
    def decision(target):
        return policy.authorize_command_tool_call(
            active, structured_call("bash", {"command": f"git -C '{target}' status --short"}),
            executor_cwd=r"D:\Outside", command_dialect="bash", executor_platform="win32",
        ).outcome
    assert decision("D:/Projects/Jack") is policy.PathAuthorizationOutcome.ALLOW
    assert decision("D:/Projects/Jack/Protected") is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    assert decision("D:/Other") is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE



def native_patch_call(text):
    return {"id": "patch", "type": "function",
            "function": {"name": "apply_patch",
                         "arguments": json.dumps({"input": text}, ensure_ascii=False)}}


def test_native_patch_multifile_move_preserves_text():
    text = "\r\n".join([
        "*** Begin Patch", "*** Add File: café file.txt", "+hello",
        "*** Update File: old name.txt", "*** Move to: new name.txt",
        "@@", "-old", "+new", "*** Delete File: obsolete.txt",
        "*** End Patch",
    ])
    call = native_patch_call(text)
    extraction = policy.extract_native_patch_targets(call["function"]["arguments"])
    assert extraction.error is None
    assert extraction.targets == ("café file.txt", "old name.txt", "new name.txt", "obsolete.txt")
    before = json.dumps(call, ensure_ascii=False)
    decision, covered = policy.authorize_executor_tool_call(
        build(), call, executor_cwd=r"D:\Projects\Jack")
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert covered
    assert json.dumps(call, ensure_ascii=False) == before


def test_native_patch_content_is_not_a_path_directive():
    text = "\n".join(["*** Begin Patch", "*** Update File: safe.txt", "@@",
                      r" *** Delete File: C:\Windows\protected.txt",
                      r"+*** Add File: C:\Windows\protected.txt",
                      r"-*** Move to: C:\Windows\protected.txt",
                      "*** End Patch"])
    assert policy.extract_native_patch_targets({"input": text}).targets == ("safe.txt",)


def test_native_patch_move_checks_destination_and_hard_denial_precedence():
    text = "\n".join(["*** Begin Patch", r"*** Add File: D:\Outside\file.txt", "+x",
                      "*** Update File: safe.txt",
                      r"*** Move to: C:\Windows\protected.txt",
                      "@@", "-old", "+new", "*** End Patch"])
    decision, covered = policy.authorize_executor_tool_call(
        build(), native_patch_call(text), executor_cwd=r"D:\Projects\Jack")
    assert decision.outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    assert covered


@pytest.mark.parametrize("target", [r"D:\Outside\file.txt", r"..\Outside\file.txt"])
def test_native_patch_workspace_denial(target):
    text = f"*** Begin Patch\n*** Add File: {target}\n+x\n*** End Patch"
    decision, covered = policy.authorize_executor_tool_call(
        build(), native_patch_call(text), executor_cwd=r"D:\Projects\Jack")
    assert decision.outcome is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    assert covered


def test_native_patch_missing_cwd_does_not_claim_coverage():
    call = native_patch_call("*** Begin Patch\n*** Add File: relative.txt\n+x\n*** End Patch")
    decision, covered = policy.authorize_executor_tool_call(build(workspace=None), call)
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert not covered
    decision, covered = policy.authorize_executor_tool_call(build(), call)
    assert decision.outcome is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    assert covered


@pytest.mark.parametrize("text", [
    "*** Begin Patch\n*** Add File: \n+x\n*** End Patch",
    "*** Begin Patch\n*** Add File: good.txt\n+x\n*** Add File: \n*** End Patch",
    "*** Begin Patch\n*** Unknown Directive: target\n*** End Patch",
    "*** Begin Patch\n*** Environment ID: remote\n*** Add File: safe.txt\n+x\n*** End Patch",
])
def test_native_patch_incomplete_representation_not_false_coverage(text):
    call = native_patch_call(text)
    assert policy.extract_native_patch_targets(call["function"]["arguments"]).error
    decision, covered = policy.authorize_executor_tool_call(build(workspace=None), call)
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert not covered
    decision, covered = policy.authorize_executor_tool_call(build(), call)
    assert decision.outcome is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    assert covered



@pytest.mark.parametrize("target,outcome", [
    (r"D:\Projects\Jack\image.png", policy.PathAuthorizationOutcome.ALLOW),
    (r"D:\Other\image.png", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    (r"C:\Windows\image.png", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
    ("image.png", policy.PathAuthorizationOutcome.ALLOW),
])
def test_native_image_represented_target(target, outcome):
    decision, covered = policy.authorize_executor_tool_call(
        build(), structured_call("view_image", {"path": target}),
        executor_cwd=r"D:\Projects\Jack")
    assert decision.outcome is outcome
    assert covered


def test_native_image_unresolved_cwd_and_environment():
    call = structured_call("view_image", {"path": "image.png"})
    decision, covered = policy.authorize_executor_tool_call(build(workspace=None), call)
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert not covered
    decision, covered = policy.authorize_executor_tool_call(build(), call)
    assert decision.outcome is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    assert covered
    remote = structured_call("view_image", {"path": "image.png", "environment_id": "remote"})
    decision, covered = policy.authorize_executor_tool_call(build(workspace=None), remote)
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert not covered


@pytest.mark.parametrize("chars", ["", "yes\n", "some application input\n"])
def test_native_terminal_input_does_not_invent_shell_contract(chars):
    call = structured_call("write_stdin", {"session_id": 42, "chars": chars})
    decision, covered = policy.authorize_executor_tool_call(
        build(), call, executor_cwd=r"D:\Projects\Jack",
        command_dialect="powershell", at_executor_admission=True)
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert not covered


@pytest.mark.parametrize("workspace", [r"D:\Projects\Jack", None])
def test_native_command_unknown_environment_does_not_claim_local_authority(workspace):
    call = structured_call("exec_command", {
        "cmd": "Get-Content safe.txt", "shell": "powershell",
        "workdir": r"D:\Projects\Jack", "environment_id": "remote",
    })
    decision, covered = policy.authorize_executor_tool_call(
        build(workspace=workspace), call)
    expected = (policy.PathAuthorizationOutcome.DENY_AND_CONTINUE if workspace
                else policy.PathAuthorizationOutcome.ALLOW)
    assert decision.outcome is expected
    assert covered is bool(workspace)


def test_native_command_positive_never_precedes_ordinary_denial():
    active = build(never=(r"D:\Projects\Jack\Protected",))
    call = structured_call("exec_command", {
        "cmd": "rm D:/Outside/file.txt; rm D:/Projects/Jack/Protected/file.txt",
        "shell": "bash", "workdir": r"D:\Projects\Jack",
    })
    decision, covered = policy.authorize_executor_tool_call(active, call)
    assert decision.outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    assert covered


def test_native_command_missing_base_does_not_hide_absolute_never():
    active = build(never=(r"D:\Projects\Jack\Protected",))
    call = structured_call("exec_command", {
        "cmd": "rm relative.txt; rm D:/Projects/Jack/Protected/file.txt",
        "shell": "bash",
    })
    decision, covered = policy.authorize_executor_tool_call(active, call)
    assert decision.outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    assert covered

@pytest.mark.parametrize("target,outcome", [
    (r"allowed.txt", policy.PathAuthorizationOutcome.ALLOW),
    (r"Protected\secret.txt", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
    (r"Protected\secret file.txt", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
    (r"D:\Projects\Jack\Protected\secret.txt", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
    (r"D:\Outside\file.txt", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
])
def test_codex_powershell_literal_nested_cmd_read(target, outcome):
    active = build(never=(r"D:\Projects\Jack\Protected",))
    call = structured_call("exec_command", {
        "cmd": f'cmd /c type "{target}"',
        "shell": "powershell", "workdir": r"D:\Projects\Jack",
    })
    before = json.dumps(call)
    decision, covered = policy.authorize_executor_tool_call(active, call)
    assert decision.outcome is outcome
    assert covered
    assert json.dumps(call) == before


def test_codex_literal_nested_cmd_read_without_base_keeps_absolute_never():
    active = build(never=(r"D:\Projects\Jack\Protected",))
    call = structured_call("exec_command", {
        "cmd": r'cmd /c type "D:\Projects\Jack\Protected\secret file.txt"',
        "shell": "powershell",
    })
    decision, covered = policy.authorize_executor_tool_call(active, call)
    assert decision.outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT
    assert covered


@pytest.mark.parametrize("workspace", [r"D:\Projects\Jack", None])
@pytest.mark.parametrize("shell", [None, "", "unsupported-shell"])
@pytest.mark.parametrize("workdir", [None, r"D:\Projects\Jack"])
def test_codex_nested_cmd_literal_contract_does_not_guess_shell(workspace, shell, workdir):
    args = {"cmd": r'cmd /c type "D:\Projects\Jack\Protected\secret.txt"'}
    if shell is not None:
        args["shell"] = shell
    if workdir is not None:
        args["workdir"] = workdir
    call = structured_call("exec_command", args)
    before = json.dumps(call)
    decision, covered = policy.authorize_executor_tool_call(
        build(workspace=workspace), call)
    if workspace:
        assert decision.outcome is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
        assert "Workspace Lock requires command semantics" in decision.reason
        assert covered
    else:
        assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
        assert covered is bool(workdir)
    assert json.dumps(call) == before


def test_codex_admission_requires_effective_shell_not_model_selection():
    call = structured_call("exec_command", {
        "cmd": "Get-Content allowed.txt",
        "shell": "powershell", "workdir": r"D:\Projects\Jack",
    })
    decision, covered = policy.authorize_executor_tool_call(
        build(), call, executor_cwd=r"D:\Projects\Jack",
        at_executor_admission=True)
    assert decision.outcome is policy.PathAuthorizationOutcome.DENY_AND_CONTINUE
    assert covered
    decision, covered = policy.authorize_executor_tool_call(
        build(), call, executor_cwd=r"D:\Projects\Jack",
        command_dialect="powershell", at_executor_admission=True)
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert covered


@pytest.mark.parametrize("command", [
    r'cmd /c type "%TEMP%\secret.txt"',
    r'cmd /c type "Protected\*.txt"',
    r'cmd /c type "Protected\secret.txt" & echo done',
    r'cmd /c type "Protected\secret.txt" "other.txt"',
])
def test_codex_nested_cmd_literal_contract_excludes_unverified_forms(command):
    assert policy._literal_command_statement(
        command, "powershell", native_codex=True,
    ) is None


def test_codex_nested_cmd_contract_does_not_expand_pi_contract():
    assert policy._literal_command_statement(
        r'cmd /c type "Protected\secret.txt"', "powershell",
    ) is None

@pytest.mark.parametrize("verb", ["Set-Content", "Add-Content"])
@pytest.mark.parametrize("target,expected", [
    (r"D:\Projects\Jack\allowed.txt", policy.PathAuthorizationOutcome.ALLOW),
    (r"D:\Other\outside.txt", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    (r"D:\Projects\Jack\Protected\fixture.txt", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
])
def test_codex_literal_write_value_is_data_not_target(verb, target, expected):
    active = build(never=(r"D:\Projects\Jack\Protected",))
    command = f'{verb} -LiteralPath "{target}" -Value "D:\\Projects\\Jack\\Protected\\fixture.txt"'
    call = structured_call("exec_command", {"cmd": command, "shell": "powershell"})
    before = json.dumps(call)
    decision, covered = policy.authorize_executor_tool_call(active, call)
    assert decision.outcome is expected
    assert covered
    assert json.dumps(call) == before


@pytest.mark.parametrize("value", ['"$env:TEMP"', '"a' + chr(96) + 'n"', "bareword"])
def test_codex_literal_write_does_not_extend_to_unverified_values(value):
    command = 'Set-Content -LiteralPath "allowed.txt" -Value ' + value
    assert policy._literal_command_statement(
        command, "powershell", native_codex=True,
    ) is None


def test_codex_literal_write_contract_does_not_change_generic_powershell():
    assert policy._literal_command_statement(
        'Set-Content -LiteralPath "allowed.txt" -Value "data"', "powershell",
    ) is None


@pytest.mark.parametrize("cwd,expected", [
    (r"D:\Projects\Jack", policy.PathAuthorizationOutcome.ALLOW),
    (r"D:\Other", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    (r"D:\Projects\Jack\Protected", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
])
def test_codex_omitted_workdir_checks_supplied_executor_context(cwd, expected):
    active = build(never=(r"D:\Projects\Jack\Protected",))
    call = structured_call("exec_command", {"cmd": "Write-Output ready", "shell": "powershell"})
    decision, covered = policy.authorize_executor_tool_call(
        active, call, executor_cwd=cwd,
    )
    assert decision.outcome is expected
    assert covered



@pytest.mark.parametrize("tool", ["apply_patch", "view_image"])
@pytest.mark.parametrize("target,expected", [
    (r"D:\Projects\Jack\allowed.txt", policy.PathAuthorizationOutcome.ALLOW),
    (r"D:\Other\outside.txt", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    (r"D:\Projects\Jack\Protected\fixture.txt", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
    ("relative.txt", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
])
def test_native_absolute_target_independent_of_invalid_base(tool, target, expected):
    active = build(never=(r"D:\Projects\Jack\Protected",))
    if tool == "apply_patch":
        call = native_patch_call("\n".join([
            "*** Begin Patch", "*** Add File: " + target, "+fixture", "*** End Patch",
        ]))
    else:
        call = structured_call(tool, {"path": target})
    before = json.dumps(call)
    decision, covered = policy.authorize_executor_tool_call(
        active, call, executor_cwd="unresolved-relative-base",
    )
    assert decision.outcome is expected
    assert covered
    assert json.dumps(call) == before


def test_native_patch_unresolved_relative_source_does_not_hide_absolute_never():
    active = build(never=(r"D:\Projects\Jack\Protected",))
    call = native_patch_call("\n".join([
        "*** Begin Patch", "*** Update File: relative.txt",
        r"*** Move to: D:\Projects\Jack\Protected\fixture.txt",
        "@@", "-before", "+after", "*** End Patch",
    ]))
    decision, covered = policy.authorize_executor_tool_call(
        active, call, executor_cwd="unresolved-relative-base",
    )
    assert covered
    assert decision.outcome is policy.PathAuthorizationOutcome.HARD_INTERRUPT


@pytest.mark.parametrize("workdir,expected", [
    (r"D:\Projects\Jack", policy.PathAuthorizationOutcome.ALLOW),
    (r"D:\Other", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    (r"D:\Projects\Jack\Protected", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
    ("relative-dir", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
])
def test_codex_explicit_workdir_independent_of_invalid_base(workdir, expected):
    active = build(never=(r"D:\Projects\Jack\Protected",))
    call = structured_call("exec_command", {
        "cmd": "Get-Content -LiteralPath 'fixture.txt'",
        "shell": "powershell", "workdir": workdir,
    })
    decision, covered = policy.authorize_executor_tool_call(
        active, call, executor_cwd="unresolved-relative-base",
    )
    assert covered
    assert decision.outcome is expected



@pytest.mark.parametrize("verb", ["dir", "del", "erase", "md", "mkdir", "rd", "rmdir"])
@pytest.mark.parametrize("target,expected", [
    ("allowed.txt", policy.PathAuthorizationOutcome.ALLOW),
    (r"..\outside.txt", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    (r"Protected\fixture.txt", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
])
def test_codex_literal_nested_cmd_single_target(verb, target, expected):
    active = build(never=(r"D:\Projects\Jack\Protected",))
    call = structured_call("exec_command", {
        "cmd": f'cmd /c {verb} "{target}"',
        "shell": "powershell", "workdir": r"D:\Projects\Jack",
    })
    before = json.dumps(call)
    decision, covered = policy.authorize_executor_tool_call(active, call)
    assert decision.outcome is expected
    assert covered
    assert json.dumps(call) == before


@pytest.mark.parametrize("verb", ["copy", "move"])
@pytest.mark.parametrize("source,destination,expected", [
    ("source.txt", "destination.txt", policy.PathAuthorizationOutcome.ALLOW),
    (r"..\outside.txt", "destination.txt", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    ("source.txt", r"..\outside.txt", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    (r"..\outside.txt", r"Protected\fixture.txt", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
    (r"Protected\fixture.txt", r"..\outside.txt", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
])
def test_codex_literal_nested_cmd_checks_both_endpoints(verb, source, destination, expected):
    active = build(never=(r"D:\Projects\Jack\Protected",))
    call = structured_call("exec_command", {
        "cmd": f'cmd /c {verb} "{source}" "{destination}"',
        "shell": "powershell", "workdir": r"D:\Projects\Jack",
    })
    before = json.dumps(call)
    decision, covered = policy.authorize_executor_tool_call(active, call)
    assert decision.outcome is expected
    assert covered
    assert json.dumps(call) == before


@pytest.mark.parametrize("command", [
    r'cmd /c copy "a+b" "target.txt"',
    r'cmd /c copy /y "source.txt" "target.txt"',
    r'cmd /c move "source.txt" "%TEMP%\target.txt"',
    r'cmd /c del "Protected\*.txt"',
    r'cmd /c rd "directory" & echo done',
    r'cmd /c move "source.txt" "target.txt" "third.txt"',
])
def test_codex_nested_cmd_mutation_contract_excludes_unverified_forms(command):
    assert policy._literal_command_statement(
        command, "powershell", native_codex=True,
    ) is None


def test_codex_nested_cmd_mutation_contract_does_not_expand_pi_contract():
    assert policy._literal_command_statement(
        'cmd /c move "source.txt" "target.txt"', "powershell",
    ) is None



@pytest.mark.parametrize("target,expected", [
    ("D:/Projects/Jack", policy.PathAuthorizationOutcome.ALLOW),
    ("D:/Other", policy.PathAuthorizationOutcome.DENY_AND_CONTINUE),
    ("D:/Projects/Jack/Protected", policy.PathAuthorizationOutcome.HARD_INTERRUPT),
])
def test_codex_shared_literal_git_target_without_inferred_shell(target, expected):
    active = build(never=(r"D:\Projects\Jack\Protected",))
    call = structured_call("exec_command", {"cmd": f'git -C "{target}" status --short'})
    before = json.dumps(call)
    decision, covered = policy.authorize_executor_tool_call(active, call)
    assert decision.outcome is expected
    assert covered
    assert json.dumps(call) == before


@pytest.mark.parametrize("command", [
    "git -C relative status",
    "git -C D:/Other status && echo done",
    "git -C D:/Other status\nWrite-Output ready",
    "git -C D:/Other commit",
])
def test_codex_shared_literal_contract_does_not_claim_unverified_grammar(command):
    decision, covered = policy.authorize_executor_tool_call(
        build(), structured_call("exec_command", {"cmd": command}))
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert not covered


def test_codex_shared_literal_contract_does_not_override_explicit_unknown_shell():
    decision, covered = policy.authorize_executor_tool_call(
        build(), structured_call("exec_command", {
            "cmd": "git -C D:/Other status", "shell": "unsupported-shell",
        }))
    assert decision.outcome is policy.PathAuthorizationOutcome.ALLOW
    assert not covered
