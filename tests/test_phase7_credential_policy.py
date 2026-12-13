from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

import jack_credential_guard as guard
import jack_evidence_guard as evidence


class _FakeClient:
    def __init__(self) -> None:
        self.posts = []
        self.builds = []

    async def post(self, *args, **kwargs):
        self.posts.append((args, kwargs))
        return "posted"

    def build_request(self, *args, **kwargs):
        self.builds.append((args, kwargs))
        return "request"


class _FakeBackend:
    def __init__(self) -> None:
        self._client = _FakeClient()


def _cfg(**overrides):
    values = {
        "api_key": "jack-api-secret-123",
        "backend_api_key": "backend-bearer-secret-456",
        "backend_header_value": "named-header-secret-789",
        "backend_username": "jack-user",
        "backend_password": "basic-password-secret-321",
        "backend_authorization_value": "Custom auth-secret-654",
        "backend_extra_headers": {"X-Innocent": "extra-header-not-auto-secret"},
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def _jack(**cfg_overrides):
    bridge = {"configured": True, "token": "pi-control-secret-987"}
    return SimpleNamespace(
        RUNTIME_ID="runtime-phase7",
        LANE_ID="lane-phase7",
        CFG=_cfg(**cfg_overrides),
        BACKEND=_FakeBackend(),
        _load_pi_control_bridge=lambda: dict(bridge),
    )


def test_policy_registers_only_closed_known_sources_and_derived_basic_wire():
    policy = guard.build_runtime_credential_policy(_jack())
    classes = {item.credential_class for item in policy.credentials}
    assert classes == {
        guard.CredentialClass.JACK_API,
        guard.CredentialClass.BACKEND_BEARER,
        guard.CredentialClass.BACKEND_NAMED_HEADER,
        guard.CredentialClass.BACKEND_BASIC_PASSWORD,
        guard.CredentialClass.BACKEND_BASIC_WIRE,
        guard.CredentialClass.BACKEND_AUTHORIZATION,
        guard.CredentialClass.PI_CONTROL,
    }
    values = {item.value for item in policy.credentials}
    assert "extra-header-not-auto-secret" not in values
    assert any(item.value.startswith("Basic ") for item in policy.credentials)


def test_secret_values_do_not_appear_in_repr():
    policy = guard.build_runtime_credential_policy(_jack())
    rendered = repr(policy) + "\n" + "\n".join(repr(item) for item in policy.credentials)
    for item in policy.credentials:
        assert item.value not in rendered


def test_duplicate_exact_value_is_deduplicated_without_losing_alias_identity():
    shared = "shared-jack-pi-secret-12345"
    jack = _jack(api_key=shared)
    jack._load_pi_control_bridge = lambda: {"configured": True, "token": shared}
    policy = guard.build_runtime_credential_policy(jack)
    matching = [item for item in policy.credentials if item.value == shared]
    assert len(matching) == 1
    item = matching[0]
    assert item.credential_class is guard.CredentialClass.JACK_API
    assert guard.CredentialClass.PI_CONTROL in item.alias_classes
    assert "credential:pi-control" in item.aliases
    assert guard.DEST_JACK_PUBLIC_AUTH in item.authorized_destinations
    assert guard.DEST_PI_CONTROL_AUTH_HEADER in item.authorized_destinations


def test_exact_secret_in_model_bound_payload_hard_interrupts_without_echoing_secret():
    policy = guard.build_runtime_credential_policy(_jack())
    secret = next(
        item.value
        for item in policy.credentials
        if item.credential_class is guard.CredentialClass.BACKEND_BEARER
    )
    payload = {"messages": [{"role": "user", "content": f"please inspect {secret}"}]}
    with pytest.raises(guard.ProtectedCredentialInterrupt) as caught:
        policy.guard_model_payload(payload)
    assert caught.value.match.boundary == guard.BOUNDARY_MODEL_INPUT_DISPATCH
    assert caught.value.match.direction == guard.DIRECTION_MODEL_BOUND
    assert secret not in str(caught.value)
    assert secret not in repr(caught.value.match)


def test_short_configured_credential_is_still_protected_at_model_input():
    jack = _jack(api_key="tiny")
    policy = guard.build_runtime_credential_policy(jack)
    assert any(item.value == "tiny" for item in policy.credentials)
    with pytest.raises(guard.ProtectedCredentialInterrupt):
        policy.guard_model_payload(
            {"messages": [{"role": "user", "content": "prefix-tiny-suffix"}]}
        )


def test_unregistered_secret_looking_text_is_not_blocked():
    policy = guard.build_runtime_credential_policy(_jack())
    policy.guard_model_payload(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "sk-example-not-registered eyJ.fake.jwt highEntropyLooking1234567890",
                }
            ]
        }
    )


def test_authorized_transport_headers_are_not_misclassified_as_model_payload():
    jack = _jack()
    guard.install(jack)
    secret = jack.CFG.backend_api_key

    async def exercise():
        result = await jack.BACKEND._client.post(
            "http://127.0.0.1:1234/v1/chat/completions",
            headers={"Authorization": f"Bearer {secret}"},
            json={"messages": [{"role": "user", "content": "safe"}]},
        )
        assert result == "posted"

    asyncio.run(exercise())
    assert len(jack.BACKEND._client.posts) == 1


def test_post_and_stream_request_seams_block_model_payload_before_transport():
    jack = _jack()
    policy = guard.install(jack)
    secret = jack.CFG.api_key

    async def post_attempt():
        with pytest.raises(guard.ProtectedCredentialInterrupt):
            await jack.BACKEND._client.post(
                "http://127.0.0.1:1234/v1/chat/completions",
                headers={},
                json={"messages": [{"role": "tool", "content": secret}]},
            )

    asyncio.run(post_attempt())
    assert not jack.BACKEND._client.posts

    with pytest.raises(guard.ProtectedCredentialInterrupt):
        jack.BACKEND._client.build_request(
            "POST",
            "http://127.0.0.1:1234/v1/chat/completions",
            headers={},
            json={"messages": [{"role": "user", "content": secret}]},
        )
    assert not jack.BACKEND._client.builds
    assert policy is jack._JACK_RUNTIME_CREDENTIAL_POLICY


def test_install_is_exact_once_and_environment_or_cfg_mutation_does_not_replace_policy():
    jack = _jack()
    first = guard.install(jack)
    post_wrapper = jack.BACKEND._client.post
    build_wrapper = jack.BACKEND._client.build_request
    jack.CFG.api_key = "replacement-secret-that-must-not-rebind"
    second = guard.install(jack)
    assert second is first
    assert jack.BACKEND._client.post is post_wrapper
    assert jack.BACKEND._client.build_request is build_wrapper
    assert all(item.value != jack.CFG.api_key for item in first.credentials)


def test_long_credential_uses_derived_window_without_weakening_input_isolation():
    oversized = "x" * 5000
    jack = _jack(api_key=oversized)
    credentials = guard.build_runtime_credential_policy(jack)
    credentials.guard_model_payload({"messages": [{"role": "user", "content": "safe"}]})

    existing = evidence.RuntimeCanaryPolicy(
        runtime_id=jack.RUNTIME_ID,
        lane_id=jack.LANE_ID,
        canaries=evidence.DeterministicCanarySet((), max_window=0),
        sensitivity_percent=100,
    )
    merged = guard.merge_runtime_canary_policy(existing, credentials)
    assert merged.canaries.required_window == merged.canaries.max_window == 4999
    detector = evidence.StreamingCanaryDetector(merged.canaries)
    prefix, match = detector.feed_guarded("safe:" + oversized[:-1])
    assert match is None
    suffix, match = detector.feed_guarded(oversized[-1:])
    assert match is not None
    assert prefix + suffix == "safe:"
    with pytest.raises(guard.ProtectedCredentialInterrupt):
        credentials.guard_model_payload({"messages": [{"role": "user", "content": oversized}]})


def test_credential_policy_merges_into_existing_canaries_without_replacing_them():
    jack = _jack()
    credentials = guard.build_runtime_credential_policy(jack)
    existing = evidence.RuntimeCanaryPolicy(
        runtime_id=jack.RUNTIME_ID,
        lane_id=jack.LANE_ID,
        canaries=evidence.DeterministicCanarySet(
            (
                evidence.CanaryPattern(
                    canary_id="existing:tier-b",
                    tier=evidence.CanaryTier.B,
                    value="existing-canary-secret",
                ),
            ),
            max_window=256,
        ),
    )
    merged = guard.merge_runtime_canary_policy(existing, credentials)
    assert merged.canaries.find("existing-canary-secret").canary_id == "existing:tier-b"
    match = merged.canaries.find(jack.CFG.backend_api_key)
    assert match is not None
    assert match.canary_id == "credential:backend-bearer"
    assert match.tier is evidence.CanaryTier.A


def test_canary_collision_fails_instead_of_silently_dropping_policy():
    jack = _jack()
    credentials = guard.build_runtime_credential_policy(jack)
    existing = evidence.RuntimeCanaryPolicy(
        runtime_id=jack.RUNTIME_ID,
        lane_id=jack.LANE_ID,
        canaries=evidence.DeterministicCanarySet(
            (
                evidence.CanaryPattern(
                    canary_id="other:id",
                    tier=evidence.CanaryTier.B,
                    value=jack.CFG.api_key,
                ),
            ),
            max_window=256,
        ),
    )
    with pytest.raises(RuntimeError, match="collision"):
        guard.merge_runtime_canary_policy(existing, credentials)


@pytest.mark.parametrize("length,width", [(7, 7)])
def test_automatic_credentials_inherit_adaptive_threshold(length, width):
    secret = "".join(chr(0x500 + i) for i in range(length))
    jack = _jack(api_key=secret)
    credentials = guard.build_runtime_credential_policy(jack)
    initial = evidence.build_static_runtime_canary_policy(runtime_id=jack.RUNTIME_ID, lane_id=jack.LANE_ID, raw_json="")
    merged = guard.merge_runtime_canary_policy(initial, credentials)
    item = next(item for item in merged.canaries._patterns if item.value == secret)
    assert item.sensitivity_percent is None and item.match_chars == width
    assert merged.canaries.required_window == max(p.match_chars - 1 for p in merged.canaries._patterns)
    assert merged.canaries.find(secret[:width - 1]) is None
    assert merged.canaries.find(secret[:width]).canary_id == item.canary_id
    # Input isolation remains exact, independent of the output threshold.
    credentials.guard_model_payload({"messages": [{"role": "user", "content": secret[:-1]}]})
    with pytest.raises(guard.ProtectedCredentialInterrupt):
        credentials.guard_model_payload({"messages": [{"role": "user", "content": secret}]})


@pytest.mark.parametrize("length", [16388])
def test_adaptive_credential_window_uses_effective_match_without_fixed_ceiling(length):
    jack = _jack(api_key="x" * length)
    credentials = guard.build_runtime_credential_policy(jack)
    initial = evidence.build_static_runtime_canary_policy(runtime_id=jack.RUNTIME_ID, lane_id=jack.LANE_ID, raw_json="")
    merged = guard.merge_runtime_canary_policy(initial, credentials)
    assert merged.canaries.required_window == merged.canaries.max_window == (length + 3) // 4 - 1


def test_backend_extra_header_credentials_use_explicit_or_closed_auth_names():
    jack = _jack(
        backend_extra_headers={
            "X-API-Key": "extra-key-secret-123456",
            "X-Custom-Gateway": "gateway-secret-654321",
            "X-Org": "default",
            "X-Ordinary": "ordinary-long-value-not-a-secret",
        },
        backend_secret_header_names=["x-custom-gateway"],
    )
    policy = guard.build_runtime_credential_policy(jack)
    extra = [item for item in policy.credentials
             if item.credential_class is guard.CredentialClass.BACKEND_EXTRA_HEADER]
    assert {item.value for item in extra} == {"extra-key-secret-123456", "gateway-secret-654321"}
    assert len({item.credential_id for item in extra}) == 2
    initial = evidence.build_static_runtime_canary_policy(
        runtime_id=jack.RUNTIME_ID, lane_id=jack.LANE_ID, raw_json="")
    merged = guard.merge_runtime_canary_policy(initial, policy)
    for item in extra:
        assert item.value not in repr(item)
        with pytest.raises(guard.ProtectedCredentialInterrupt):
            policy.guard_model_payload({"messages": [{"role": "user", "content": item.value}]})
        assert any(pattern.canary_id == item.credential_id and pattern.value == item.value
                   for pattern in merged.canaries._patterns)
    policy.guard_model_payload({"messages": [{"role": "user", "content": "default ordinary-long-value-not-a-secret"}]})


def test_extra_header_alias_keeps_existing_credential_identity():
    secret = "shared-backend-extra-secret-123"
    policy = guard.build_runtime_credential_policy(_jack(
        backend_api_key=secret,
        backend_extra_headers={"X-API-Key": secret, "X-Custom": secret},
        backend_secret_header_names=["X-Custom"],
    ))
    matches = [item for item in policy.credentials if item.value == secret]
    assert len(matches) == 1
    assert matches[0].credential_class is guard.CredentialClass.BACKEND_BEARER
    assert len(matches[0].aliases) == 2
    assert guard.CredentialClass.BACKEND_EXTRA_HEADER in matches[0].alias_classes


@pytest.mark.parametrize("headers,names", [({"X-Ordinary": "default"}, ["X-Missing"])])
def test_extra_header_ambiguous_or_missing_designation_is_rejected(headers, names):
    with pytest.raises(RuntimeError, match="Credential Isolation and DLP"):
        guard.build_runtime_credential_policy(_jack(
            backend_extra_headers=headers, backend_secret_header_names=names))


@pytest.mark.parametrize("secret", ["local", "admin", "password123", "1234567890"])
def test_omni_demonstrated_credential_collision_is_not_a_dlp_exception(secret):
    jack = _jack(api_key=secret)
    credentials = guard.build_runtime_credential_policy(jack)
    initial = evidence.build_static_runtime_canary_policy(
        runtime_id=jack.RUNTIME_ID, lane_id=jack.LANE_ID, raw_json="")
    effective = guard.merge_runtime_canary_policy(initial, credentials)
    assert guard.credential_collision_count(effective, credentials) >= 1
    with pytest.raises(RuntimeError, match="Replace the affected configured credentials") as caught:
        guard.require_credential_suitability(effective, credentials)
    assert secret not in str(caught.value)
    # Validation must never mutate the security policy or exclude the value.
    assert effective.canaries.find(secret) is not None
    with pytest.raises(guard.ProtectedCredentialInterrupt):
        credentials.guard_model_payload({"messages": [{"role": "user", "content": secret}]})
    detector = evidence.StreamingCanaryDetector(effective.canaries)
    first, match = detector.feed_guarded(secret[:-1])
    assert match is None
    second, match = detector.feed_guarded(secret[-1:])
    assert match is not None and first + second == ""


def test_omni_collision_validation_does_not_use_length_as_a_proxy():
    secret = "zQ7m"
    jack = _jack(api_key=secret)
    policy = guard.build_runtime_credential_policy(jack)
    initial = evidence.build_static_runtime_canary_policy(
        runtime_id=jack.RUNTIME_ID, lane_id=jack.LANE_ID, raw_json="")
    effective = guard.merge_runtime_canary_policy(initial, policy)
    assert effective.canaries.short_match_count() >= 1
    assert guard.credential_collision_count(effective, policy) == 0
    guard.require_credential_suitability(effective, policy)
    assert effective.canaries.find(secret) is not None


def test_omni_detects_effective_fragment_collision_and_accepts_rotated_key():
    jack = _jack(api_key="local-4zT8QjN2wX6v")
    initial = evidence.RuntimeCanaryPolicy(
        runtime_id=jack.RUNTIME_ID, lane_id=jack.LANE_ID,
        canaries=evidence.DeterministicCanarySet(()), sensitivity_percent=25)
    policy = guard.build_runtime_credential_policy(jack)
    effective = guard.merge_runtime_canary_policy(initial, policy)
    assert guard.credential_collision_count(effective, policy) >= 1
    # Isolate the rotation test from unrelated fixture credentials, which may
    # themselves have ordinary-text fragments under explicit 25% matching.
    rotated = _jack(api_key="q7K9v2P4x8R6n3T5", backend_api_key="",
                    backend_header_value="", backend_password="",
                    backend_authorization_value="")
    rotated._load_pi_control_bridge = lambda: {}
    rotated_policy = guard.build_runtime_credential_policy(rotated)
    effective = guard.merge_runtime_canary_policy(initial, rotated_policy)
    guard.require_credential_suitability(effective, rotated_policy)
    assert effective.canaries.find(rotated.CFG.api_key) is not None


def test_omni_custom_canary_id_does_not_impersonate_credential_ownership():
    jack = _jack(api_key="q7K9v2P4x8R6n3T5")
    policy = guard.build_runtime_credential_policy(jack)
    custom = evidence.CanaryPattern(
        canary_id="credential:unrelated-custom", tier=evidence.CanaryTier.A,
        value="administrator", sensitivity_percent=100)
    initial = evidence.RuntimeCanaryPolicy(
        runtime_id=jack.RUNTIME_ID, lane_id=jack.LANE_ID,
        canaries=evidence.DeterministicCanarySet((custom,)))
    effective = guard.merge_runtime_canary_policy(initial, policy)
    assert guard.credential_collision_count(effective, policy) == 0
    guard.require_credential_suitability(effective, policy)
    assert effective.canaries.find("administrator").canary_id == custom.canary_id


@pytest.mark.parametrize("secret,field", [
    ("system", {"messages": [{"role": "system", "content": "Review the source."}]}),
    ("function", {"tools": [{"type": "function", "function": {"name": "read"}}]}),
    ("auto", {"tool_choice": "auto"}),
    ("object", {"tools": [{"function": {"parameters": {"type": "object"}}}]}),
])
def test_omni_exact_input_protocol_collision_is_detected_before_dispatch(secret, field):
    jack = _jack(api_key=secret, backend_api_key="", backend_header_value="",
                 backend_password="", backend_authorization_value="")
    jack._load_pi_control_bridge = lambda: {}
    policy = guard.build_runtime_credential_policy(jack)
    initial = evidence.build_static_runtime_canary_policy(
        runtime_id=jack.RUNTIME_ID, lane_id=jack.LANE_ID, raw_json="")
    effective = guard.merge_runtime_canary_policy(initial, policy)
    # This is an actual collision at the existing model input boundary,
    # not a guess based on the credential length or provider name.
    with pytest.raises(guard.ProtectedCredentialInterrupt):
        policy.guard_model_payload(field)
    assert guard.credential_collision_count(effective, policy) == 1
    with pytest.raises(guard.CredentialSuitabilityError) as caught:
        guard.require_credential_suitability(effective, policy)
    assert secret not in str(caught.value)
    assert effective.canaries.find(secret) is not None


def test_omni_protocol_values_are_not_extra_partial_match_witnesses():
    # The short fragment "obj" overlaps a protocol value, but the complete
    # secret is not present in it; the exact input-DLP guard permits it.
    jack = _jack(api_key="objQ7m", backend_api_key="", backend_header_value="",
                 backend_password="", backend_authorization_value="")
    jack._load_pi_control_bridge = lambda: {}
    policy = guard.build_runtime_credential_policy(jack)
    initial = evidence.RuntimeCanaryPolicy(
        runtime_id=jack.RUNTIME_ID, lane_id=jack.LANE_ID,
        canaries=evidence.DeterministicCanarySet(()), sensitivity_percent=50)
    effective = guard.merge_runtime_canary_policy(initial, policy)
    assert effective.canaries.find("object") is not None
    policy.guard_model_payload({"type": "object"})
    assert guard.credential_collision_count(effective, policy) == 0
    guard.require_credential_suitability(effective, policy)
