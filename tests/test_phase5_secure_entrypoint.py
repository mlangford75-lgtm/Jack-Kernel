from __future__ import annotations

import logging

import jack_secure_entrypoint as entrypoint
import jack_source_drift_guard as source_guard
import jack_phase9b_enforcement as runtime_guard
import jack_phase10_path_enforcement as policy_guard
import jack_phase10_canary_enforcement as canary_guard
import jack_phase10_credential_enforcement as credential_guard
import jack_phase11_privacy as privacy_guard
from jack_runtime_code_guard import RuntimeCodeIntegrityUnavailable


def test_secure_entrypoint_launcher_uses_predecessor_extensions_without_source_activation(monkeypatch):
    events = []
    monkeypatch.setattr(entrypoint, "_report_runtime_compatibility", lambda *args: events.append("compatibility-notice"))

    monkeypatch.setattr(entrypoint.sys, "argv", ["jack_secure_entrypoint.py"])
    monkeypatch.setattr(
        entrypoint.jk,
        "_install_bundled_runtime_extensions",
        lambda: events.append("bundled"),
    )
    monkeypatch.setattr(
        source_guard,
        "install",
        lambda jk, *, launch_entrypoint_path=None, extra_components=(): events.append("source-baseline"),
    )
    monkeypatch.setattr(
        entrypoint,
        "_install_phase8_ledger_observer",
        lambda jk, authority: events.append("source-ledger-observer"),
    )
    monkeypatch.setattr(
        source_guard,
        "activate_runtime_enforcement",
        lambda jk, authority: events.append("source-enforcement"),
    )
    monkeypatch.setattr(
        entrypoint.jk,
        "main",
        lambda: events.append("kernel-main"),
    )

    entrypoint.main()

    assert events == ["bundled", "kernel-main"]


def test_secure_entrypoint_serving_process_seals_observes_then_activates_before_kernel_main(monkeypatch):
    events = []
    authority = object()

    def report_compatibility(platform, version, implementation):
        assert (platform, version, implementation) == (
            entrypoint.sys.platform, entrypoint.sys.version_info[:3], entrypoint.sys.implementation.name
        )
        events.append("compatibility-notice")

    monkeypatch.setattr(entrypoint, "_report_runtime_compatibility", report_compatibility)

    monkeypatch.setattr(entrypoint.sys, "argv", ["jack_secure_entrypoint.py", "--serve"])
    monkeypatch.setattr(
        entrypoint.jk,
        "_install_bundled_runtime_extensions",
        lambda: events.append("bundled"),
    )

    inventory = (("protected-test", entrypoint.Path(__file__), "shared"),)
    def prepare_inventory(*, include_policy, deep_reasoning):
        assert include_policy is True
        assert deep_reasoning is bool(entrypoint.jk.DEEP_REASONING_MODE)
        events.append("source-inventory")
        return inventory
    monkeypatch.setattr(runtime_guard, "protected_source_inventory", prepare_inventory)

    def install(jk, *, launch_entrypoint_path=None, extra_components=()):
        assert extra_components is inventory
        events.append("source-baseline")
        return authority

    def observe(jk, received):
        assert received is authority
        events.append("source-ledger-observer")
        return True

    def activate(jk, received):
        assert received is authority
        events.append("source-enforcement")
        return received

    monkeypatch.setattr(source_guard, "install", install)
    monkeypatch.setattr(entrypoint, "_install_phase8_ledger_observer", observe)
    def protect_loading(jk, received):
        assert received is authority
        events.append("source-loading-guard")
    monkeypatch.setattr(source_guard, "install_protected_source_loading", protect_loading)
    monkeypatch.setattr(source_guard, "activate_runtime_enforcement", activate)

    def phase9b_install(received, *, consolidated_source):
        assert received is entrypoint.jk
        assert consolidated_source is authority
        # Phase 9B is mandatory and cannot precede a successfully activated
        # Phase 8. This mock isolates ordering only; separate serving-child
        # tests prove the real manifest and HTTP release behavior.
        assert events[-4:] == ["path-policy-enforcement", "canary-policy-enforcement", "credential-policy-enforcement", "diagnostic-privacy"]
        events.append("runtime-code-enforcement")
        return object()

    monkeypatch.setattr(policy_guard, "install", lambda jk: events.append("path-policy-enforcement"))
    monkeypatch.setattr(canary_guard, "install", lambda jk: events.append("canary-policy-enforcement"))
    monkeypatch.setattr(credential_guard, "install", lambda jk: events.append("credential-policy-enforcement"))
    monkeypatch.setattr(privacy_guard, "install", lambda jk: events.append("diagnostic-privacy"))
    monkeypatch.setattr(runtime_guard, "install", phase9b_install)
    monkeypatch.setattr(
        entrypoint.jk,
        "main",
        lambda: events.append("kernel-main"),
    )

    entrypoint.main()

    assert events == [
        "bundled",
        "compatibility-notice",
        "source-inventory",
        "source-baseline",
        "source-ledger-observer",
        "source-loading-guard",
        "source-enforcement",
        "path-policy-enforcement",
        "canary-policy-enforcement",
        "credential-policy-enforcement",
        "diagnostic-privacy",
        "runtime-code-enforcement",
        "kernel-main",
    ]


def test_secure_serving_child_aborts_before_kernel_main_when_phase9b_cannot_seal(monkeypatch):
    events = []
    authority = object()
    monkeypatch.setattr(entrypoint.sys, "argv", ["jack_secure_entrypoint.py", "--serve"])
    monkeypatch.setattr(
        entrypoint.jk,
        "_install_bundled_runtime_extensions",
        lambda: events.append("bundled"),
    )
    monkeypatch.setattr(
        source_guard,
        "install",
        lambda jk, *, launch_entrypoint_path=None, extra_components=(): authority,
    )
    monkeypatch.setattr(
        entrypoint,
        "_install_phase8_ledger_observer",
        lambda jk, received: events.append("source-ledger-observer"),
    )
    monkeypatch.setattr(
        source_guard,
        "activate_runtime_enforcement",
        lambda jk, received: events.append("source-enforcement"),
    )

    monkeypatch.setattr(runtime_guard, "protected_source_inventory", lambda *, include_policy, deep_reasoning: ())
    monkeypatch.setattr(source_guard, "install_protected_source_loading",
                        lambda jk, received: events.append("source-loading-guard"))

    def reject_seal(jk, *, consolidated_source):
        assert consolidated_source is authority
        events.append("runtime-code-enforcement")
        raise RuntimeCodeIntegrityUnavailable("test: unable to seal P0 manifest")

    monkeypatch.setattr(policy_guard, "install", lambda jk: events.append("path-policy-enforcement"))
    monkeypatch.setattr(canary_guard, "install", lambda jk: events.append("canary-policy-enforcement"))
    monkeypatch.setattr(credential_guard, "install", lambda jk: events.append("credential-policy-enforcement"))
    monkeypatch.setattr(privacy_guard, "install", lambda jk: events.append("diagnostic-privacy"))
    monkeypatch.setattr(runtime_guard, "install", reject_seal)
    monkeypatch.setattr(entrypoint.jk, "main", lambda: events.append("kernel-main"))

    import pytest

    with pytest.raises(RuntimeCodeIntegrityUnavailable, match="unable to seal"):
        entrypoint.main()
    assert events == [
        "bundled",
        "source-ledger-observer",
        "source-loading-guard",
        "source-enforcement",
        "path-policy-enforcement",
        "canary-policy-enforcement",
        "credential-policy-enforcement",
        "diagnostic-privacy",
        "runtime-code-enforcement",
    ]

def test_runtime_compatibility_is_advisory_and_scoped_to_windows(caplog):
    with caplog.at_level(logging.INFO, logger=entrypoint.LOG.name):
        for version in ((3, 14, 0), (3, 14, 6), (3, 14, 10)):
            caplog.clear()
            entrypoint._report_runtime_compatibility("win32", version, "cpython")
            assert len(caplog.records) == 1
            assert caplog.records[0].levelno == logging.WARNING
            assert "Runtime Compatibility Warning" in caplog.text
            assert "3.14.11 is recommended" in caplog.text
            assert "Startup continues" in caplog.text

        for version, implementation in (((3, 12, 0), "cpython"), ((3, 14, 12), "cpython"), ((3, 14, 6), "pypy")):
            caplog.clear()
            entrypoint._report_runtime_compatibility("win32", version, implementation)
            assert len(caplog.records) == 1
            assert caplog.records[0].levelno == logging.INFO
            assert "Runtime Compatibility Notice" in caplog.text
            assert "Other compatible interpreters are permitted" in caplog.text
            assert "listening socket" not in caplog.text

        for platform, version in (("win32", (3, 14, 11)), ("linux", (3, 14, 6)), ("darwin", (3, 14, 6))):
            caplog.clear()
            entrypoint._report_runtime_compatibility(platform, version, "cpython")
            assert not caplog.records
