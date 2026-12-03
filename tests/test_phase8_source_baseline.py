from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import threading
from types import SimpleNamespace

import pytest

import jack_source_drift_guard as source_guard


def _authority_for(tmp_path: Path, content: bytes = b"alpha"):
    tmp_path.mkdir(parents=True, exist_ok=True)
    target = tmp_path / "authority.py"
    target.write_bytes(content)
    authority = source_guard.RuntimeSourceAuthority(
        runtime_id="runtime-a",
        lane_id="lane-a",
    )
    authority.register_component("authority.py", target)
    baseline = authority.seal()
    return authority, baseline, target


def test_baseline_uses_exact_bytes_and_seals_component_set(tmp_path):
    authority, baseline, target = _authority_for(tmp_path, b"exact-bytes")

    assert authority.state is source_guard.SourceAuthorityState.ACTIVE
    assert baseline.component_ids == ("authority.py",)
    assert baseline.components[0].canonical_path == str(target.resolve())
    assert baseline.components[0].expected_kind == "regular_file"
    assert len(baseline.components[0].sha256) == 64
    assert len(baseline.aggregate_sha256) == 64

    with pytest.raises(source_guard.SourceComponentSetSealed):
        authority.register_component("late.py", tmp_path / "late.py")


def test_confirmed_content_drift_is_terminal_even_if_original_bytes_return(tmp_path):
    authority, _baseline, target = _authority_for(tmp_path, b"alpha")

    target.write_bytes(b"bravo")
    result = authority.verify_now()
    assert result.state is source_guard.SourceAuthorityState.INVALIDATED
    assert result.mismatched_component_ids == ("authority.py",)

    target.write_bytes(b"alpha")
    result = authority.verify_now()
    assert result.state is source_guard.SourceAuthorityState.INVALIDATED
    assert result.verified is False

    with pytest.raises(source_guard.SourceAuthorityInvalidated):
        with authority.admit():
            pass


def test_measurement_unavailable_suspends_and_exact_reverification_restores_active(
    tmp_path,
    monkeypatch,
):
    authority, baseline, _target = _authority_for(tmp_path, b"alpha")
    original_measure = source_guard._measure_regular_file

    def unavailable(_path):
        raise source_guard.SourceMeasurementUnavailable("sharing violation")

    monkeypatch.setattr(source_guard, "_measure_regular_file", unavailable)
    result = authority.verify_now()
    assert result.state is source_guard.SourceAuthorityState.SUSPENDED_UNVERIFIED
    assert result.unavailable_component_ids == ("authority.py",)

    with pytest.raises(source_guard.SourceAuthorityUnavailable):
        with authority.admit():
            pass

    monkeypatch.setattr(source_guard, "_measure_regular_file", original_measure)
    result = authority.verify_now()
    assert result.state is source_guard.SourceAuthorityState.ACTIVE
    assert result.verified is True
    assert authority.baseline is baseline


def test_invalidation_and_final_admission_share_one_serialization_boundary(tmp_path):
    authority, _baseline, target = _authority_for(tmp_path, b"alpha")
    admitted = threading.Event()
    release = threading.Event()
    verification_finished = threading.Event()
    verification_result = []

    def consequence():
        with authority.admit():
            admitted.set()
            assert release.wait(timeout=5)

    def verifier():
        verification_result.append(authority.verify_now())
        verification_finished.set()

    consequence_thread = threading.Thread(target=consequence)
    consequence_thread.start()
    assert admitted.wait(timeout=5)

    target.write_bytes(b"changed")
    verifier_thread = threading.Thread(target=verifier)
    verifier_thread.start()

    assert verification_finished.wait(timeout=0.1) is False

    release.set()
    consequence_thread.join(timeout=5)
    verifier_thread.join(timeout=5)

    assert verification_finished.is_set()
    assert verification_result[0].state is source_guard.SourceAuthorityState.INVALIDATED
    with pytest.raises(source_guard.SourceAuthorityInvalidated):
        with authority.admit():
            pass


def test_missing_or_type_changed_component_is_confirmed_drift(tmp_path):
    authority, _baseline, target = _authority_for(tmp_path, b"alpha")
    target.unlink()
    result = authority.verify_now()
    assert result.state is source_guard.SourceAuthorityState.INVALIDATED

    authority2, _baseline2, target2 = _authority_for(tmp_path / "second", b"alpha")
    target2.unlink()
    target2.mkdir()
    result = authority2.verify_now()
    assert result.state is source_guard.SourceAuthorityState.INVALIDATED


def test_mtime_only_change_with_identical_bytes_is_not_drift(tmp_path):
    authority, baseline, target = _authority_for(tmp_path, b"alpha")
    stat_before = target.stat()
    target.touch()
    stat_after = target.stat()

    assert stat_after.st_mtime_ns >= stat_before.st_mtime_ns
    result = authority.verify_now()
    assert result.state is source_guard.SourceAuthorityState.ACTIVE
    assert result.verified is True
    assert authority.baseline.aggregate_sha256 == baseline.aggregate_sha256


def test_install_requires_predecessor_authority_before_sealing(tmp_path):
    kernel_file = tmp_path / "jack_kernel.py"
    kernel_file.write_bytes(b"kernel")
    jk = SimpleNamespace(
        RUNTIME_ID="runtime-a",
        LANE_ID="lane-a",
        __file__=str(kernel_file),
    )

    with pytest.raises(source_guard.SourceBaselineCreationError):
        source_guard.install(jk)


def test_invalidated_state_is_not_reactivated_by_register_or_seal(tmp_path):
    authority, baseline, target = _authority_for(tmp_path, b"alpha")
    target.write_bytes(b"changed")
    authority.verify_now()

    with pytest.raises(source_guard.SourceComponentSetSealed):
        authority.register_component("new.py", tmp_path / "new.py")
    assert authority.seal() is baseline
    assert authority.state is source_guard.SourceAuthorityState.INVALIDATED


def test_repeat_install_same_component_ids_and_same_canonical_paths_returns_existing(monkeypatch, tmp_path):
    path_a = tmp_path / "a.py"
    path_a.write_bytes(b"a")
    authority = source_guard.RuntimeSourceAuthority(runtime_id="runtime-a", lane_id="lane-a")
    authority.register_component("X", path_a)
    authority.seal()

    jk = SimpleNamespace(
        _JACK_SOURCE_AUTHORITY=authority,
        _JACK_SOURCE_AUTHORITY_INSTALLED=True,
    )
    monkeypatch.setattr(
        source_guard,
        "_default_component_paths",
        lambda _jk, *, launch_entrypoint_path=None: (("X", path_a),),
    )

    assert source_guard.install(jk) is authority


def test_repeat_install_same_component_id_but_different_canonical_path_is_rejected(monkeypatch, tmp_path):
    path_a = tmp_path / "a.py"
    path_b = tmp_path / "b.py"
    path_a.write_bytes(b"a")
    path_b.write_bytes(b"b")
    authority = source_guard.RuntimeSourceAuthority(runtime_id="runtime-a", lane_id="lane-a")
    authority.register_component("X", path_a)
    authority.seal()

    jk = SimpleNamespace(
        _JACK_SOURCE_AUTHORITY=authority,
        _JACK_SOURCE_AUTHORITY_INSTALLED=True,
    )
    monkeypatch.setattr(
        source_guard,
        "_default_component_paths",
        lambda _jk, *, launch_entrypoint_path=None: (("X", path_b),),
    )

    with pytest.raises(source_guard.SourceComponentSetSealed):
        source_guard.install(jk)


def test_live_kernel_installs_phase8_only_after_predecessors_and_seals_real_source_set(tmp_path):
    code = r'''
from pathlib import Path
import jack_kernel as kernel
import jack_source_drift_guard as source_guard

kernel._install_bundled_runtime_extensions()
authority = source_guard.install(
    kernel,
    launch_entrypoint_path=Path("jack_secure_entrypoint.py").resolve(),
)
expected = {
    "jack_kernel.py",
    "jack_evidence_guard.py",
    "jack_path_policy.py",
    "jack_posix_paths.py",
    "jack_executor_contract.py",
    "jack_consequence_gate.py",
    "jack_authority_ledger.py",
    "jack_responses_compat.py",
    "jack_credential_guard.py",
    "jack_diagnostic_guard.py",
    "jack_credential_resource_guard.py",
    "jack_phase7_ledger.py",
    "jack_source_drift_guard.py",
    "jack_secure_entrypoint.py",
}
assert authority.state is source_guard.SourceAuthorityState.ACTIVE
assert set(authority.baseline.component_ids) == expected
assert kernel._JACK_SOURCE_AUTHORITY is authority
assert kernel._JACK_SOURCE_AUTHORITY_INSTALLED is True
assert kernel.RUNTIME_SOURCE_BASELINE_SHA256 == authority.baseline.aggregate_sha256
assert set(kernel.RUNTIME_SOURCE_BASELINE_COMPONENTS) == expected
assert kernel.RUNTIME_MANIFEST_COMPONENTS["jack_source_drift_guard.py"] != "UNAVAILABLE"
assert authority.verify_now().verified is True
kernel._JACK_AUTHORITY_LEDGER.close()
'''
    env = dict(os.environ)
    env.update(
        {
            "JACK_AUTHORITY_LEDGER_DIR": str(tmp_path / "ledger"),
            "JACK_FORENSIC_ARCHIVE_MODE": "off",
            "JACK_BACKEND_MODEL": "test-model",
            "JACK_BACKEND_PROFILE": "lmstudio",
        }
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=Path(__file__).resolve().parents[1],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stdout + "\n" + result.stderr


def test_source_authority_interruption_closes_without_draining(tmp_path):
    import asyncio

    authority, _, target = _authority_for(tmp_path)
    trace = []
    failures = []

    async def run(*args, **kwargs):
        return None

    async def stream(*args, **kwargs):
        try:
            yield b"safe-prefix"
            target.write_bytes(b"changed-source")
            assert authority.verify_now().state is source_guard.SourceAuthorityState.INVALIDATED
            yield b"blocked"
            trace.append("unwanted-commit")
            yield b"unwanted"
        finally:
            trace.append("closed")

    kernel = SimpleNamespace(run=run, stream=stream,
                             _note_outer_stream_failure=failures.append)
    source_guard._install_kernel_release_enforcement(
        SimpleNamespace(KERNEL=kernel), authority,
    )

    async def exercise():
        released = []
        with pytest.raises(source_guard.SourceAuthorityUnavailable) as caught:
            async for chunk in kernel.stream({}):
                released.append(chunk)
        assert released == [b"safe-prefix"]
        assert failures == [caught.value]
        assert trace == ["closed"]

    asyncio.run(exercise())


def _inventory_host(monkeypatch, tmp_path):
    base = tmp_path / "shared.py"
    base.write_bytes(b"shared")
    host = SimpleNamespace(RUNTIME_ID="runtime-a", LANE_ID="lane-a")
    for marker in source_guard._REQUIRED_PREDECESSOR_MARKERS:
        setattr(host, marker, True)
    monkeypatch.setattr(
        source_guard, "_default_component_paths",
        lambda _jk, *, launch_entrypoint_path=None: (("shared.py", base),),
    )
    return host, base


def test_extended_inventory_preserves_shared_coverage_and_rejects_alias_rebinding(
    monkeypatch, tmp_path,
):
    host, base = _inventory_host(monkeypatch, tmp_path)
    model = tmp_path / "model.py"
    model.write_bytes(b"model")
    extras = (
        ("alias-shared", base, "model"),
        ("model.py", model, "model"),
    )
    authority = source_guard.install(host, extra_components=extras)
    assert len(authority.baseline.components) == 2
    assert authority.covers_source(base, "executor")
    assert authority.covers_source(model, "model")
    assert not authority.covers_source(model, "executor")
    assert not authority.covers_source(model, "unknown")
    assert source_guard.install(host, extra_components=extras) is authority

    fresh, _ = _inventory_host(monkeypatch, tmp_path)
    with pytest.raises(source_guard.SourceBaselineCreationError):
        source_guard.install(fresh, extra_components=(
            ("alias-shared", base, "model"),
            ("alias-shared", model, "model"),
        ))
    assert not getattr(fresh, "_JACK_SOURCE_AUTHORITY_INSTALLED", False)


def test_extended_inventory_merges_different_scopes_conservatively(monkeypatch, tmp_path):
    host, _ = _inventory_host(monkeypatch, tmp_path)
    file = tmp_path / "overlap.py"
    file.write_bytes(b"overlap")
    authority = source_guard.install(host, extra_components=(
        ("model-alias", file, "model"),
        ("executor-alias", file, "executor"),
    ))
    assert len(authority.baseline.components) == 2
    assert authority.covers_source(file, "shared")
    assert authority.covers_source(file, "observation")


@pytest.mark.parametrize("scope", ["model", "executor", "orchestration", "authority", "observation"])
def test_scoped_source_drift_is_terminal_but_preserves_independent_authority(tmp_path, scope):
    authority = source_guard.RuntimeSourceAuthority(runtime_id="runtime-a", lane_id="lane-a")
    shared = tmp_path / "shared.py"
    shared.write_bytes(b"shared")
    target = tmp_path / "scoped.py"
    target.write_bytes(b"original")
    authority.register_component("shared.py", shared)
    authority.register_component("scoped.py", target, scope=scope)
    authority.seal()
    independent = "model" if scope == "observation" else "observation"
    authority.verify_for_scopes(scope, independent)
    target.write_bytes(b"changed")
    with pytest.raises(source_guard.SourceAuthorityInvalidated):
        authority.verify_for_scopes(scope)
    authority.verify_for_scopes(independent)
    with authority.admit_scopes(independent):
        pass
    target.write_bytes(b"original")
    with pytest.raises(source_guard.SourceAuthorityInvalidated):
        authority.verify_for_scopes(scope)
    shared.write_bytes(b"changed")
    with pytest.raises(source_guard.SourceAuthorityInvalidated):
        authority.verify_for_scopes(independent)


def test_scoped_measurement_unavailability_preserves_unaffected_work_and_recovers(
    monkeypatch, tmp_path,
):
    authority = source_guard.RuntimeSourceAuthority(runtime_id="runtime-a", lane_id="lane-a")
    shared = tmp_path / "shared.py"
    model = tmp_path / "model.py"
    shared.write_bytes(b"shared")
    model.write_bytes(b"model")
    authority.register_component("shared.py", shared)
    authority.register_component("model.py", model, scope="model")
    baseline = authority.seal()
    original = source_guard._measure_regular_file

    def unavailable(path):
        if path == model.resolve():
            raise source_guard.SourceMeasurementUnavailable("temporary sharing violation")
        return original(path)

    monkeypatch.setattr(source_guard, "_measure_regular_file", unavailable)
    with pytest.raises(source_guard.SourceAuthorityUnavailable) as blocked:
        authority.verify_for_scopes("model")
    assert not isinstance(blocked.value, source_guard.SourceAuthorityInvalidated)
    authority.verify_for_scopes("observation", "orchestration", "authority")
    monkeypatch.setattr(source_guard, "_measure_regular_file", original)
    authority.verify_for_scopes("model")
    assert authority.baseline is baseline


def test_protected_source_loading_is_narrow_and_prevents_reexecution(tmp_path):
    # Audit hooks are process-local and cannot be removed. Exercise the real
    # import machinery in a fresh child, never install into pytest itself.
    code = r'''
import importlib
import importlib.util
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

import jack_source_drift_guard as source

root = Path(sys.argv[1])
root.mkdir(exist_ok=True)
sys.path.insert(0, str(root))
target = root / "audit4_protected_fixture.py"
target.write_text("VALUE = 'trusted'\n", encoding="utf-8")
module = importlib.import_module("audit4_protected_fixture")
authority = source.RuntimeSourceAuthority(runtime_id="test", lane_id="test")
authority.register_component("fixture.py", target)
authority.seal()
host = SimpleNamespace(_JACK_SOURCE_AUTHORITY=authority)
guard = source.install_protected_source_loading(host, authority)
assert ("audit4_protected_fixture", "shared") in guard.module_scopes
assert importlib.import_module(module.__name__) is module

def denied(operation):
    try:
        operation()
    except source.ProtectedSourceReloadDenied:
        return
    raise AssertionError("protected code execution was not denied")

denied(lambda: importlib.reload(module))
marker = root / "unexpected_effect.txt"
target.write_text(
    "from pathlib import Path\nPath(" + repr(str(marker)) + ").write_text('unsafe')\n",
    encoding="utf-8",
)
denied(lambda: runpy.run_path(str(target)))
spec = importlib.util.spec_from_file_location("other_name", target)
alias = importlib.util.module_from_spec(spec)
denied(lambda: spec.loader.exec_module(alias))
denied(lambda: exec(compile(target.read_bytes(), str(target), "exec"), {}))
del sys.modules[module.__name__]
denied(lambda: importlib.import_module(module.__name__))
assert not marker.exists()
assert authority.verify_now().state is source.SourceAuthorityState.INVALIDATED

# No broad import lock, Python execution prohibition, or provider whitelist.
other = root / "audit4_optional_fixture.py"
other.write_text("VALUE = 7\n", encoding="utf-8")
optional = importlib.import_module("audit4_optional_fixture")
assert optional.VALUE == 7
assert importlib.reload(optional) is optional
assert runpy.run_path(str(other))["VALUE"] == 7
namespace = {}
exec("answer = 42", namespace)
assert namespace["answer"] == 42
'''
    result = subprocess.run(
        [sys.executable, "-c", code, str(tmp_path)],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_loading_guard_does_not_accept_unloaded_authority_source(tmp_path):
    authority, _baseline, _target = _authority_for(tmp_path)
    with pytest.raises(source_guard.SourceBaselineCreationError, match="not preloaded"):
        source_guard.ProtectedSourceLoadGuard(authority)


@pytest.mark.parametrize("size", [0, 4096, 65536, 1048577])
def test_native_path_reuse_preserves_exact_source_bytes(tmp_path, size):
    import hashlib

    target = tmp_path / "unicode café.py"
    data = (b"\x00\xff\r\n" * ((size + 3) // 4))[:size]
    target.write_bytes(data)
    measured = source_guard._measure_regular_file(target)
    assert measured.canonical_path == str(target.resolve(strict=True))
    assert measured.sha256 == hashlib.sha256(data).hexdigest()
    assert source_guard._measure_regular_file(str(target)) == measured


@pytest.mark.parametrize("scoped", [False, True])
def test_sealed_path_reuse_never_reuses_measurement(tmp_path, monkeypatch, scoped):
    target = tmp_path / "authority.py"
    target.write_bytes(b"alpha")
    authority = source_guard.RuntimeSourceAuthority(runtime_id="r", lane_id="l")
    authority.register_component("authority.py", target,
                                 scope="model" if scoped else "shared")
    baseline = authority.seal()
    original = source_guard._measure_regular_file
    calls = []

    def tracked(path):
        calls.append(path)
        return original(path)

    monkeypatch.setattr(source_guard, "_measure_regular_file", tracked)
    authority.verify_now()
    authority.verify_now()
    assert len(calls) == 2 and calls[0] is calls[1]
    assert str(calls[0]) == baseline.components[0].canonical_path
    # Same size and restored timestamps cannot disguise changed bytes.
    before = target.stat()
    target.write_bytes(b"bravo")
    os.utime(target, ns=(before.st_atime_ns, before.st_mtime_ns))
    assert authority.verify_now().state is source_guard.SourceAuthorityState.INVALIDATED
    assert len(calls) == 3
    target.write_bytes(b"alpha")
    assert authority.verify_now().state is source_guard.SourceAuthorityState.INVALIDATED


def test_source_path_fastpath_keeps_relative_and_home_resolution(tmp_path, monkeypatch):
    target = tmp_path / "authority.py"
    target.write_bytes(b"alpha")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    expected = source_guard._measure_regular_file(target)
    assert source_guard._measure_regular_file(Path("authority.py")) == expected
    assert source_guard._measure_regular_file(Path("~/authority.py")) == expected
