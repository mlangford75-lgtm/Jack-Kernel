"""Phase 9B-C experimental selected runtime-code enforcement.

Install ONLY in the secured --serve child after Phase 8 is active and before
the ASGI middleware stack is built. Phase 8 is not modified. This protects
consequential host-owned dispatch and HTTP release under a bounded capability
threat model; no in-process Python guard attests itself against an actor who
can rewrite all interpreter state or replace the outer ASGI call chain.
"""
from __future__ import annotations

from functools import wraps
from pathlib import Path
from typing import Any

from jack_source_drift_guard import RuntimeSourceAuthority, SourceAuthorityUnavailable

from jack_runtime_code_guard import (
    RuntimeCodeAuthority,
    RuntimeCodeIntegrityCompromised,
    RuntimeCodeIntegrityUnavailable,
)

DENIAL_BODY = b'{"error":"jack_runtime_code_integrity_unavailable"}'
_PHASE9B_MARKER = "_JACK_RUNTIME_CODE_ENFORCEMENT_INSTALLED"
# Read-only exception paths are deliberately small and proven not to run
# model inference, Pi transport, or executor-side effects. Never infer read-only
# authority from GET alone: /health, /v1/models and Pi events have dependencies.
OBSERVATION_PATHS = frozenset({"/", "/jack/runtime/status", "/jack/runtimes", "/jack/runtime-identity", "/jack/source-authority"})


def _http_authority_scopes(scope: Any) -> tuple[str, ...]:
    path = str(scope.get("path", ""))
    method = str(scope.get("method", "GET")).upper()
    # Keep this classification in the executable's own literal bytecode.
    # Do not consult a rebindable global exception set on the request path.
    if method == "GET" and path in (
        "/", "/jack/runtime/status", "/jack/runtimes", "/jack/runtime-identity",
        "/jack/source-authority",
    ):
        return ("observation",)
    if method == "POST" and path == "/jack/tool-lifecycle/observe":
        # Passive executor telemetry, not dispatch or execution evidence.
        return ("observation", "authority")
    if method == "POST" and path == "/jack/security/path-admission":
        return ("executor", "authority")
    if method == "POST" and path == "/jack/orchestration/tasks":
        # Creating a Pi task can cause model/tool execution. Its release
        # requires intact model, executor, Pi and common security authority.
        return ("orchestration", "model", "executor", "authority")
    if method == "POST" and path in (
        "/jack/orchestration/tasks/cancel",
        "/jack/orchestration/session/new",
    ):
        # Cancellation must remain available when model execution is blocked.
        # Its actual Pi proxy and shared auth must still be intact.
        return ("orchestration", "authority")
    if method == "GET" and path in (
        "/jack/orchestration/status", "/jack/orchestration/events",
    ):
        # Both depend on authenticated Pi transport, not just observation.
        return ("orchestration", "authority")
    if method == "POST" and path in (
        "/v1/chat/completions", "/v1/responses", "/jack/recovery/evidence",
    ):
        # Model result is permitted only after the protected tool-release
        # gate has separately verified executor authority for tool calls.
        return ("model", "authority")
    if method == "GET" and (
        path in ("/health", "/v1/models", "/api/v1/models")
        or (path.startswith("/jack/tool-evidence/") and path.count("/") == 3)
    ):
        return ("model", "authority")
    # Unknown routes are not automatically blessed as diagnostics. Since no
    # dependency graph has been qualified for them, require all consequential
    # authorities until explicitly mapped and independently validated.
    return ("model", "executor", "orchestration", "authority")


class Phase9BASGIGuard:
    """Pure ASGI ingress/egress guard; never uses BaseHTTPMiddleware.

    A stream that loses integrity after emitting a safe prefix is drained with
    later body bytes withheld. A non-stream with already-sent headers aborts
    instead of faking a successful empty response. Once integrity fails the
    authority's own terminal/suspension state decides future admissions.
    """

    def __init__(self, app: Any, *, authority: RuntimeCodeAuthority, note_stream_failure: Any = None,
                 consolidated_source: RuntimeSourceAuthority | None = None) -> None:
        self.app = app
        self.authority = authority
        self.note_stream_failure = note_stream_failure
        self.consolidated_source = consolidated_source

    @staticmethod
    async def _denied(send: Any) -> None:
        await send({
            "type": "http.response.start",
            "status": 503,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(DENIAL_BODY)).encode("ascii")),
                (b"cache-control", b"no-store"),
            ],
        })
        await send({"type": "http.response.body", "body": DENIAL_BODY, "more_body": False})

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        # Shared checker and route-table identity are checked for EVERY HTTP
        # path. Only consequence-specific slots are scoped, so an unrelated
        # model failure cannot discard safe status/diagnostic work.
        scopes = _http_authority_scopes(scope)
        try:
            self.authority.verify_for(*scopes)
            if self.consolidated_source is not None:
                self.consolidated_source.verify_for_scopes(*scopes)
        except (RuntimeCodeIntegrityUnavailable, SourceAuthorityUnavailable):
            await self._denied(send)
            return

        started = False
        is_sse = False
        blocked_stream = False

        async def guarded_send(event: Any) -> None:
            nonlocal started, is_sse, blocked_stream
            kind = event.get("type")
            if kind == "http.response.start":
                # Verify before irreversible headers. For a violation here,
                # raise and return a canonical 503 from the outer middleware.
                self.authority.verify_for(*scopes)
                if self.consolidated_source is not None:
                    self.consolidated_source.verify_for_scopes(*scopes)
                headers = event.get("headers") or ()
                is_sse = any(
                    bytes(k).lower() == b"content-type"
                    and b"text/event-stream" in bytes(v).lower()
                    for k, v in headers
                )
                await send(event)
                started = True
                return

            if kind == "http.response.body":
                if blocked_stream:
                    if not event.get("more_body", False):
                        await send({
                            "type": "http.response.body",
                            "body": b"",
                            "more_body": False,
                        })
                    return

                try:
                    self.authority.verify_for(*scopes)
                    if self.consolidated_source is not None:
                        if (not is_sse or not event.get("more_body", False)
                                or _consequential_stream_frame(event.get("body", b""))):
                            self.consolidated_source.verify_for_scopes(*scopes)
                        else:
                            with self.consolidated_source.admit_scopes(*scopes):
                                pass
                except (RuntimeCodeIntegrityUnavailable, SourceAuthorityUnavailable) as exc:
                    if is_sse:
                        if callable(self.note_stream_failure):
                            self.note_stream_failure(exc)
                        blocked_stream = True
                        if not event.get("more_body", False):
                            await send({
                                "type": "http.response.body",
                                "body": b"",
                                "more_body": False,
                            })
                        return
                    # No unverified data may be emitted after headers, even
                    # though this may require terminating the HTTP connection.
                    raise

            await send(event)

        try:
            await self.app(scope, receive, guarded_send)
        except (RuntimeCodeIntegrityUnavailable, SourceAuthorityUnavailable):
            if not started:
                await self._denied(send)
                return
            # For non-stream content whose headers are already sent, fail by
            # truncating/aborting rather than releasing an untrusted payload.
            raise


def _consequential_stream_frame(chunk: Any) -> bool:
    """Identify host transport completion/tool release, not a model qualifier.

    Unknown/ordinary fragments still receive the same executable and scoped
    state checks. No fragment is rejected on the basis of this classification.
    The host-owned tool, persistence and nonstream gates independently
    remeasure source before consequential operations.
    """
    if isinstance(chunk, str):
        raw = chunk
    elif isinstance(chunk, (bytes, bytearray)):
        raw = chunk.decode("utf-8", "replace")
    else:
        return False
    stripped = raw.strip()
    if stripped == "data: [DONE]":
        return True
    if stripped.startswith((
        "event: response.completed\n", "event: response.failed\n",
        "event: response.incomplete\n",
        "event: response.output_item.done\n",
        "event: response.output_text.done\n",
        "event: response.function_call_arguments.done\n",
    )):
        return True
    # Avoid parsing ordinary token fragments. Only these fields can carry
    # a Chat Completions finish or structured tool proposal.
    if '"tool_calls"' not in raw and '"finish_reason"' not in raw:
        return False
    from jack_evidence_guard import _parse_sse_object
    event = _parse_sse_object(raw)
    if event is None:
        return False
    choices = event.get("choices")
    if not isinstance(choices, list):
        return False
    return any(
        isinstance(choice, dict) and (
            choice.get("finish_reason") is not None or (
                isinstance(choice.get("delta"), dict)
                and bool(choice["delta"].get("tool_calls"))
            )
        )
        for choice in choices
    )


def _selected_required_routes(jk: Any) -> tuple[Any, ...]:
    base = str(getattr(jk, "ORCHESTRATION_BASE_PATH", "") or "")
    if not base or not base.startswith("/"):
        raise RuntimeCodeIntegrityUnavailable("required orchestration base path unavailable")

    required: dict[tuple[str, str], str] = {
        ("/v1/chat/completions", "POST"): "chat",
        ("/v1/responses", "POST"): "responses",
        ("/jack/tool-evidence/{tool_call_id}", "GET"): "tool-evidence",
        ("/jack/security/path-admission", "POST"): "executor",
        (base + "/tasks", "POST"): "pi-tasks",
        (base + "/tasks/cancel", "POST"): "pi-cancel",
        (base + "/session/new", "POST"): "pi-session",
    }
    # The real secured host must pin all consequence-bearing GET routes.
    # Minimal test hosts may omit them, but any present route is still pinned.
    extended = {
        (base + "/status", "GET"): "pi-status",
        (base + "/events", "GET"): "pi-events",
        ("/health", "GET"): "health",
        ("/v1/models", "GET"): "models",
        ("/api/v1/models", "GET"): "backend-models",
        ("/jack/recovery/evidence", "POST"): "recovery-evidence",
    }
    secured = getattr(jk, "_JACK_PHASE10_PATH_AUTHORITY", None) is not None
    required.update(extended if secured else {
        key: label for key, label in extended.items()
        if any(getattr(route, "path", None) == key[0]
               and key[1] in (getattr(route, "methods", ()) or ())
               for route in jk.APP.routes)
    })
    found: dict[str, Any] = {}
    for route in tuple(jk.APP.routes):
        path = getattr(route, "path", None)
        methods = getattr(route, "methods", ()) or ()
        for (needed_path, method), label in required.items():
            if path == needed_path and method in methods:
                if label in found:
                    raise RuntimeCodeIntegrityUnavailable("ambiguous protected route")
                found[label] = route
    if len(found) != len(required):
        raise RuntimeCodeIntegrityUnavailable("required protected HTTP route missing")
    return tuple((label, found[label]) for label in required.values())


def _policy_source_modules(*, deep_reasoning: bool = False) -> tuple[tuple[Any, str], ...]:
    """Required security modules of the secured host, not optional providers.

    Keep their source and executable module registrations on one declaration.
    Call only for the full secured host; minimal/standalone hosts retain the
    original two source registrations.
    """
    import jack_policy_integrity as static
    import jack_phase10_path_enforcement as path_gate
    import jack_phase10_canary_enforcement as canary_gate
    import jack_phase10_credential_enforcement as credential_gate
    import jack_phase10_dynamic_authority as dynamic
    import jack_phase11_privacy as privacy
    import jack_credential_guard as credential
    import jack_credential_resource_guard as resource
    import jack_diagnostic_guard as diagnostic
    import jack_tool_recovery as recovery
    import jack_tool_outcomes as outcomes
    import jack_agentic_forensics as forensics
    import deep_reasoning_pi_stream as reasoning_stream
    import jack_loop_detector as loop_detector
    import jack_loop_shadow as loop_shadow
    import jack_tool_lifecycle as lifecycle

    # These modules are already used by the universal Kernel. The loop
    # detectors can change model release/retry decisions; lifecycle reporting
    # is observational and must not unnecessarily govern executor authority.
    active = (
        (static, "shared"), (path_gate, "shared"),
        (canary_gate, "model"), (credential_gate, "authority"),
        (dynamic, "authority"), (privacy, "shared"),
        (credential, "authority"), (resource, "authority"),
        (diagnostic, "shared"),
        (recovery, "model"), (outcomes, "model"), (forensics, "model"),
        (reasoning_stream, "model"),
        (loop_detector, "model"), (loop_shadow, "model"),
        (lifecycle, "observation"),
    )
    if deep_reasoning:
        # Only the active TAS topology loads and seals these additional
        # first-party authority components. No optional provider is imported.
        import jack_deep_reasoning_kernel as tas_kernel
        import jack_deep_reasoning_orchestrator as tas_orchestrator
        import jack_deep_reasoning_context as tas_context
        import jack_deep_reasoning_bridge as tas_bridge
        import jack_tas_r3_owner as tas_owner
        active += (
            (tas_kernel, "model"), (tas_orchestrator, "model"),
            (tas_context, "model"), (tas_bridge, "model"),
            (tas_owner, "model"),
        )
    return active


def _source_registration_manifest(
    policy_modules: tuple[tuple[Any, str], ...],
) -> tuple[tuple[str, Path, str], ...]:
    import jack_runtime_code_guard as code_guard

    return (
        ("source-phase9-code-guard", Path(code_guard.__file__).resolve(), "shared"),
        ("source-phase9-enforcement", Path(__file__).resolve(), "shared"),
        *(("source-" + module.__name__, Path(module.__file__).resolve(), scope)
          for module, scope in policy_modules),
    )


def protected_source_inventory(*, include_policy: bool,
                               deep_reasoning: bool = False) -> tuple[tuple[str, Path, str], ...]:
    """Return the same source inventory used by the executable verifier.

    This pre-seal startup preparation does not authorize source substitution,
    rebaselining, or reduced measurement cadence.
    """
    return _source_registration_manifest(
        _policy_source_modules(deep_reasoning=deep_reasoning) if include_policy else ())


def install(jk: Any, *, consolidated_source: RuntimeSourceAuthority | None = None) -> RuntimeCodeAuthority:
    """Seal selected, effective post-Phase-8 bindings before ASGI startup.

    Bootstrapping is strictly in the secure service, not interactive CLI.
    Refuse an already constructed ASGI middleware stack (no silent rebaseline).
    """
    existing = getattr(jk, "_JACK_RUNTIME_CODE_AUTHORITY", None)
    if getattr(jk, _PHASE9B_MARKER, False):
        if isinstance(existing, RuntimeCodeAuthority):
            return existing
        raise RuntimeCodeIntegrityUnavailable("Runtime Code Integrity installation marker inconsistent")
    if not getattr(jk, "_JACK_SOURCE_RUNTIME_ENFORCEMENT_INSTALLED", False):
        raise RuntimeCodeIntegrityUnavailable("Runtime Code Integrity requires active Source Drift Protection")
    if getattr(jk.APP, "middleware_stack", None) is not None:
        raise RuntimeCodeIntegrityUnavailable("Runtime Code Integrity must install before ASGI startup")

    import jack_consequence_gate as consequence
    import jack_evidence_guard as evidence
    import jack_path_policy as path_policy
    import jack_posix_paths as posix_paths
    import jack_executor_contract as executor_contract
    import jack_responses_compat as responses
    import jack_source_drift_guard as source
    import jack_runtime_code_guard as code_guard
    import sys

    if consolidated_source is not None and (
        consolidated_source is not jk._JACK_SOURCE_AUTHORITY
        or not isinstance(consolidated_source, RuntimeSourceAuthority)
    ):
        raise RuntimeCodeIntegrityUnavailable("consolidated source authority ownership mismatch")

    guard = RuntimeCodeAuthority()

    def verify_source(*scopes: str) -> None:
        if consolidated_source is not None:
            consolidated_source.verify_for_scopes(*scopes)

    # Register the *effective* Phase-8 wrapped bindings first. These are
    # replaced below with Phase-9 wrappers; the final manifest is captured
    # only after the complete wrapping composition.
    original_run = jk.KERNEL.run
    original_stream = jk.KERNEL.stream
    original_tools = jk._phase4_partition_structured_tool_calls
    original_executor = jk._phase4_executor_admission_decision
    original_proxy = jk._proxy_pi_control_request
    if not all(callable(x) for x in (
        original_run, original_stream, original_tools, original_executor,
        original_proxy,
    )):
        raise RuntimeCodeIntegrityUnavailable("required P0 executable is not callable")

    @wraps(original_run)
    async def guarded_run(*args: Any, **kwargs: Any) -> Any:
        guard.verify_for("model", "authority")
        verify_source("model", "authority")
        result = await original_run(*args, **kwargs)
        guard.verify_for("model", "authority")
        verify_source("model", "authority")
        return result

    @wraps(original_stream)
    async def guarded_stream(*args: Any, **kwargs: Any):
        guard.verify_for("model", "authority")
        verify_source("model", "authority")
        # A confirmed code-integrity violation can also affect hidden
        # inference-stage tool actions. Merely draining the predecessor would
        # keep executing code whose authority cannot be trusted. Preserve the
        # already-released safe prefix and interrupt *future* work instead.
        source_stream = original_stream(*args, **kwargs)
        try:
            async for chunk in source_stream:
                guard.verify_for("model", "authority")
                if consolidated_source is not None:
                    if _consequential_stream_frame(chunk):
                        verify_source("model", "authority")
                    else:
                        with consolidated_source.admit_scopes("model", "authority"):
                            pass
                yield chunk
            verify_source("model", "authority")
        except (RuntimeCodeIntegrityUnavailable, SourceAuthorityUnavailable) as exc:
            note = getattr(jk.KERNEL, "_note_outer_stream_failure", None)
            if callable(note):
                note(exc)
            raise
        finally:
            close = getattr(source_stream, "aclose", None)
            if callable(close):
                await close()

    @wraps(original_tools)
    def guarded_tool_release(*args: Any, **kwargs: Any) -> Any:
        # A model tool-call proposal is a future executor consequence; never
        # release it while the executor admission code cannot be trusted.
        guard.verify_for("model", "executor", "authority")
        verify_source("model", "executor", "authority")
        result = original_tools(*args, **kwargs)
        guard.verify_for("model", "executor", "authority")
        verify_source("model", "executor", "authority")
        return result

    @wraps(original_executor)
    def guarded_executor(*args: Any, **kwargs: Any) -> Any:
        guard.verify_for("executor", "authority")
        verify_source("executor", "authority")
        result = original_executor(*args, **kwargs)
        guard.verify_for("executor", "authority")
        verify_source("executor", "authority")
        return result

    @wraps(original_proxy)
    async def guarded_proxy(request: Any, method: str, path: str, *args: Any, **kwargs: Any) -> Any:
        # The Pi proxy is an actual shared delegate for both status reads and
        # mutating operations. A GET is not independent of a mutated proxy.
        scopes = (("orchestration", "model", "executor", "authority")
                  if str(method).upper() == "POST" and str(path) == "/v1/tasks"
                  else ("orchestration", "authority"))
        guard.verify_for(*scopes)
        verify_source(*scopes)
        result = await original_proxy(request, method, path, *args, **kwargs)
        # A physical worker settlement is not rolled back by a release
        # denial. Verify authority to publish it, never reissue the action.
        guard.verify_for(*scopes)
        verify_source(*scopes)
        return result

    jk.KERNEL.run = guarded_run
    jk.KERNEL.stream = guarded_stream
    jk._phase4_partition_structured_tool_calls = guarded_tool_release
    jk._phase4_executor_admission_decision = guarded_executor
    jk._proxy_pi_control_request = guarded_proxy

    # Declare the consequence owned by each executable slot. Shared checker
    # and ASGI identities protect every request; ordinary read-only status
    # paths do not depend on model execution or mutating Pi orchestration.
    for label, owner, attr, scope in (
        ("http-auth", jk, "enforce_kernel_auth", "shared"),
        ("agent-request-sanitizer", jk, "sanitize_agent_request", "model"),
        ("executor-context", jk, "_phase4_executor_context_from_request", "model"),
        ("stream-public-release", jk, "_safe_public_stream", "model"),
        ("completion-envelope", jk, "completion_envelope", "model"),
        ("tool-evidence-recover", jk, "recover_pi_tool_evidence", "model"),
        ("tool-evidence-release", jk, "_project_tool_evidence_release", "model"),
        ("tool-evidence-canary-scan", evidence, "_find_canary_in_evidence_value", "model"),
        ("kernel-run", jk.KERNEL, "run", "model"),
        ("kernel-stream", jk.KERNEL, "stream", "model"),
        ("tool-release", jk, "_phase4_partition_structured_tool_calls", "model"),
        ("executor-admission", jk, "_phase4_executor_admission_decision", "executor"),
        ("pi-control", jk, "_proxy_pi_control_request", "orchestration"),
        ("source-measure", source, "_measure_regular_file", "shared"),
        ("source-sha256-stream", source, "_sha256_stream", "shared"),
        ("source-verify", jk._JACK_SOURCE_AUTHORITY, "verify_for_authority_boundary", "shared"),
        ("source-observe", jk._JACK_SOURCE_AUTHORITY, "verify_now", "shared"),
        ("path-represented", path_policy, "authorize_represented_path", "shared"),
        ("path-structured", path_policy, "authorize_structured_tool_call", "shared"),
        ("path-executor", path_policy, "authorize_executor_tool_call", "shared"),
        ("debugging-tool-surface", jk, "_debugging_report_only_tool_surface", "model"),
        ("debugging-tool-classification", jk, "_debugging_tool_is_direct_mutator", "model"),
        ("planner-registered-inspection", jk, "_coder_registered_inspection_contract", "model"),
        ("planner-inspection-surface", jk, "_coder_planner_tools", "model"),
        ("planner-inspection-validation", jk, "_coder_planner_tool_errors", "model"),
        ("inspector-startup-selection", jk, "_inspector_enabled", "shared"),
        ("inspector-local-tool-blocklist", jk, "_inspector_tool_blocked", "shared"),
        ("inspector-inspection-validation", jk, "_inspector_call_allowed", "shared"),
        ("inspector-inspection-surface", jk, "_inspector_project_tools", "model"),
        ("consequence", consequence, "evaluate_consequence", "shared"),
        ("responses-stream", responses, "_stream", "model"),
        ("responses-nonstream", responses, "_nonstream", "model"),
        ("p9-verify", code_guard.RuntimeCodeAuthority, "verify_for", "shared"),
        ("p9-check", code_guard.RuntimeCodeAuthority, "_check_locked", "shared"),
        ("p9-resolve", code_guard, "_resolve", "shared"),
        ("p9-measure", code_guard, "_function_shape", "shared"),
        ("p9-live-shape", code_guard, "_live_shape", "shared"),
        ("p9-structural-plan-match", code_guard, "_matches_shape_plan", "shared"),
        ("p9-route-snapshot", code_guard, "_route_snapshot", "shared"),
        ("p9-handler-snapshot", code_guard, "_exception_handler_snapshot", "shared"),
        ("p9-route-classifier", sys.modules[__name__], "_http_authority_scopes", "shared"),
        ("source-consequence-frame", sys.modules[__name__], "_consequential_stream_frame", "shared"),
        ("p9-asgi", Phase9BASGIGuard, "__call__", "shared"),
    ):
        guard.register(name=label, owner=owner, attribute=attr, scope=scope)

    for label, module, scope in (
        ("module-source", source, "shared"),
        ("module-code-guard", code_guard, "shared"),
        ("module-phase9b-enforcement", sys.modules[__name__], "shared"),
        ("module-path-policy", path_policy, "shared"),
        ("module-posix-paths", posix_paths, "shared"),
        ("module-executor-contract", executor_contract, "shared"),
        ("module-consequence", consequence, "shared"),
        ("module-evidence", evidence, "shared"),
        ("module-responses", responses, "model"),
    ):
        guard.register_module(name=label, module_name=module.__name__, scope=scope)

    # These are actual global/class delegates called by the release filter,
    # rather than inferred dependencies based on a model's syntax. Protect
    # their identities before either streaming boundary releases output.
    for label, owner, attr in (
        ("evidence-marker-feed", evidence.ReservedEvidenceMarkerFilter, "feed"),
        ("evidence-marker-flush", evidence.ReservedEvidenceMarkerFilter, "flush"),
        ("evidence-marker-classify", evidence.ReservedEvidenceMarkerFilter, "_classify_candidate"),
        ("evidence-marker-whitespace", evidence.ReservedEvidenceMarkerFilter, "_skip_whitespace"),
        ("text-quarantine-feed", evidence.StreamingIRQTextQuarantine, "feed"),
        ("text-quarantine-flush", evidence.StreamingIRQTextQuarantine, "flush"),
        ("sse-parse", evidence, "_parse_sse_object"),
        ("sse-encode", evidence, "_encode_sse_object"),
        ("sse-flush", evidence, "_flush_event"),
        ("sse-template", evidence, "_chat_chunk_template"),
        ("stream-tool-fragment-index", evidence, "resolve_tool_fragment_index"),
        ("stream-reasoning-delta", evidence, "native_reasoning_delta"),
    ):
        guard.register(name=label, owner=owner, attribute=attr, scope="model")
    for label, attr in (
        ("evidence-marker-class", "ReservedEvidenceMarkerFilter"),
        ("text-quarantine-class", "StreamingIRQTextQuarantine"),
    ):
        guard.register_holder(name=label, owner=evidence, attribute=attr, scope="model")

    for label, route in _selected_required_routes(jk):
        scope = ("model" if label in ("chat", "responses", "tool-evidence",
                                      "health", "models", "backend-models", "recovery-evidence") else
                 "executor" if label == "executor" else "orchestration")
        for attribute in ("endpoint", "app"):
            guard.register(name=f"route-{label}-{attribute}",
                           owner=route, attribute=attribute, scope=scope)
        dependency = getattr(route, "dependant", None)
        if dependency is None:
            raise RuntimeCodeIntegrityUnavailable("required FastAPI route dependency absent")
        guard.register(name=f"route-{label}-dependent", owner=dependency,
                       attribute="call", scope=scope)

    # Protect the observational routes themselves. They may continue serving
    # verified read-only state when a separate consequence path is compromised.
    # Optional observational routes are absent in isolated minimal ASGI tests.
    for route in tuple(jk.APP.routes):
        path = getattr(route, "path", None)
        methods = getattr(route, "methods", ()) or ()
        if not ((path in OBSERVATION_PATHS and "GET" in methods)
                or (path == "/jack/tool-lifecycle/observe" and "POST" in methods)):
            continue
        if not all(callable(getattr(route, attr, None)) for attr in ("endpoint", "app")):
            raise RuntimeCodeIntegrityUnavailable("required observational route not measurable")
        safe_name = path.replace("/", "_") or "_root"
        for attribute in ("endpoint", "app"):
            guard.register(name=f"route-observation-{safe_name}-{attribute}",
                           owner=route, attribute=attribute, scope="observation")
        dependency = getattr(route, "dependant", None)
        if dependency is not None and callable(getattr(dependency, "call", None)):
            guard.register(name=f"route-observation-{safe_name}-dependent",
                           owner=dependency, attribute="call", scope="observation")

    # Pin the passive telemetry consumer as well as its HTTP route, where
    # present on the real host. No model or executor dispatch is involved.
    observer = getattr(jk, "TOOL_LIFECYCLE_OBSERVER", None)
    if observer is not None:
        guard.register_holder(name="lifecycle-observer-holder", owner=jk,
                              attribute="TOOL_LIFECYCLE_OBSERVER", scope="observation")
        guard.register(name="lifecycle-observe", owner=observer,
                       attribute="observe", scope="observation")

    # In secured composition the exact source inventory has one owner.
    # Standalone executable authority retains its original source checks.
    # Consolidation requires actual equal-or-stronger sealed coverage;
    # do not silently skip a missing or differently scoped source.
    secured = getattr(jk, "_JACK_PHASE10_PATH_AUTHORITY", None) is not None
    policy_modules = (_policy_source_modules(
        deep_reasoning=bool(getattr(jk, "DEEP_REASONING_MODE", False))) if secured else ())
    for label, path, scope in _source_registration_manifest(policy_modules):
        if consolidated_source is None:
            guard.register_source(name=label, path=path, scope=scope)
        elif not consolidated_source.covers_source(path, scope):
            raise RuntimeCodeIntegrityUnavailable("consolidated source inventory lacks required coverage")
    if consolidated_source is not None:
        for attribute in (
            "verify_for_scopes", "admit_scopes", "_verify_scoped_locked",
            "_selected_scopes", "_combined_state", "_suspend_unverified",
        ):
            guard.register(name="source-scoped-" + attribute,
                           owner=consolidated_source, attribute=attribute, scope="shared")
        guard.register_holder(name="consolidated-source-authority", owner=jk,
                              attribute="_JACK_SOURCE_AUTHORITY", scope="shared")
        loader_guard = getattr(jk, "_JACK_PROTECTED_SOURCE_LOADER", None)
        if secured and not isinstance(loader_guard, source.ProtectedSourceLoadGuard):
            raise RuntimeCodeIntegrityUnavailable("protected source loading guard unavailable")
        if loader_guard is not None:
            guard.register_holder(name="protected-source-loader", owner=jk,
                                  attribute="_JACK_PROTECTED_SOURCE_LOADER", scope="shared")
            for attr in ("find_spec", "audit"):
                guard.register(name="protected-source-loader-" + attr,
                               owner=loader_guard, attribute=attr, scope="shared")
            guard.register(name="protected-source-execution-path", owner=source,
                           attribute="_canonical_execution_path", scope="shared")
            for module_name, module_scope in loader_guard.module_scopes:
                guard.register_module(name="source-loaded-" + module_name,
                                      module_name=module_name, scope=module_scope)
    if secured:
        import jack_policy_integrity as static
        import jack_phase10_path_enforcement as path_gate
        import jack_phase10_dynamic_authority as dynamic
        import jack_phase11_privacy as privacy
        import jack_credential_guard as credential
        import jack_credential_resource_guard as resource
        import jack_diagnostic_guard as diagnostic
        import jack_tool_recovery as recovery
        import deep_reasoning_pi_stream as reasoning_stream
        for module, scope in policy_modules:
            guard.register_module(name="module-" + module.__name__,
                                  module_name=module.__name__, scope=scope)
        for name, owner, attr, scope in (
            ("pending-authority-holder", jk.KERNEL, "_pending_authority", "authority"),
            ("pending-live-map-holder", jk.KERNEL, "_pending_tool_resumes", "authority"),
            ("pending-lock-holder", jk.KERNEL, "_pending_tool_resume_lock", "authority"),
            ("privacy-holder", jk, "_JACK_DIAGNOSTIC_PRIVACY", "shared"),
            ("privacy-values", jk._JACK_DIAGNOSTIC_PRIVACY, "_values", "shared"),
            ("privacy-fragments", jk._JACK_DIAGNOSTIC_PRIVACY, "_fragments", "shared"),
            ("path-authority-holder", jk, "_JACK_PHASE10_PATH_AUTHORITY", "shared"),
            ("canary-authority-holder", jk, "_JACK_PHASE10_CANARY_AUTHORITY", "model"),
            ("credential-authority-holder", jk, "_JACK_PHASE10_CREDENTIAL_AUTHORITY", "authority"),
        ):
            guard.register_holder(name=name, owner=owner, attribute=attr, scope=scope)
        if getattr(jk.KERNEL._pending_authority, "_durable", None) is not None:
            guard.register_holder(name="pending-durable-holder", owner=jk.KERNEL._pending_authority,
                                  attribute="_durable", scope="authority")
            for method in ("publish", "load", "load_interrupted_evidence", "seal_committed_wire", "attach_incomplete_handoff", "_exact_record",
                           "_interrupted_owner_absent", "_abrupt_conventional_retry",
                           "mark", "_seal", "_open", "_transaction", "_locator"):
                guard.register(name="pending-durable-" + method, owner=dynamic.DurablePendingStore,
                               attribute=method, scope="authority")
            guard.register(name="pending-durable-restore", owner=jk.KERNEL,
                           attribute="_restore_durable_tool_resume", scope="model")
            guard.register(name="pending-durable-evidence", owner=jk.KERNEL,
                           attribute="_recover_interrupted_task_evidence", scope="model")
            guard.register(name="pending-incomplete-handoff-publish", owner=jk.KERNEL,
                           attribute="_publish_incomplete_handoff", scope="model")
            guard.register(name="pending-committed-wire-publish", owner=jk.KERNEL,
                           attribute="_committed_wire_publisher", scope="model")
            guard.register(name="pending-durable-corroboration", owner=jk.KERNEL,
                           attribute="_corroborate_durable_frontier", scope="model")
        for name, owner, attr in (
            ("canary-pattern-class", evidence, "CanaryPattern"),
            ("canary-set-class", evidence, "DeterministicCanarySet"),
            ("canary-detector-class", evidence, "StreamingCanaryDetector"),
            ("canary-threshold-property", evidence.CanaryPattern, "match_chars"),
        ):
            guard.register_holder(name=name, owner=owner, attribute=attr, scope="model")
        for label, owner, attr, scope in (
            ("canary-threshold", evidence.CanaryPattern.match_chars, "fget", "model"),
            ("canary-search", evidence.DeterministicCanarySet, "_find_with_position", "model"),
            ("canary-find", evidence.DeterministicCanarySet, "find", "model"),
            ("canary-stream-feed", evidence.StreamingCanaryDetector, "feed_guarded", "model"),
            ("canary-stream-detect", evidence.StreamingCanaryDetector, "feed_detection", "model"),
            ("canary-stream-flush", evidence.StreamingCanaryDetector, "flush_safe", "model"),
            ("canary-stream-guard", evidence, "_guarded_stream", "model"),
            ("reasoning-stream-interrupt", reasoning_stream, "interrupt_current_reasoning_stream", "model"),
            ("reasoning-stream-settle", reasoning_stream, "settle_interrupted_reasoning_stream", "model"),
            ("reasoning-stream-owner", reasoning_stream, "bind_reasoning_resume_owner", "model"),
            ("canary-release-value", evidence, "_find_canary_in_release_value", "model"),
            ("canary-nonstream-result", evidence, "_find_canary_in_nonstream_result", "model"),
            ("policy-verify", static.RuntimePolicyAuthority, "verify_for", "shared"),
            ("policy-check", static.RuntimePolicyAuthority, "_check_locked", "shared"),
            ("policy-read", static.RuntimePolicyAuthority, "_read", "shared"),
            ("policy-digest", static, "_digest", "shared"),
            ("policy-material", static, "_canonical_material", "shared"),
            ("pending-verify", dynamic.PendingAuthority, "verify", "authority"),
            ("pending-digest", dynamic.PendingAuthority, "_digest", "authority"),
            ("pending-material", dynamic, "_material", "authority"),
            ("pending-recovery-material", dynamic, "_recovery_material", "authority"),
            ("tool-recovery-fail", recovery.ToolRecoveryState, "fail", "model"),
            ("tool-recovery-progress", recovery.ToolRecoveryState, "progress", "model"),
            ("tool-recovery-observed-return", recovery.ToolRecoveryState, "observed_return", "model"),
            ("tool-recovery-operation-observations", recovery.ToolRecoveryState, "observe_operation_batch", "model"),
            ("tool-recovery-reset-streak", recovery.ToolRecoveryState, "_reset_failure_streak", "model"),
            ("tool-outcome", jk, "reported_tool_outcome", "model"),
            ("pending-register", dynamic.PendingAuthority, "register", "authority"),
            ("pending-transition", dynamic.PendingAuthority, "transition", "authority"),
            ("pending-interrupt", dynamic.PendingAuthority, "interrupt", "authority"),
            ("private-tool-proposal-screen", jk, "_screen_private_tool_recovery", "model"),
            ("private-tool-proposal-values", evidence, "_private_tool_proposal_values", "model"),
            ("private-tool-recovery-markers", evidence, "_contains_reserved_recovery_marker", "model"),
            ("schema-retry-payload", jk, "_schema_retry_payload", "model"),
            ("tool-retry-request-view", jk, "_tool_retry_request_view", "model"),
            ("pending-retire", dynamic.PendingAuthority, "retire", "authority"),
            ("pending-request", dynamic.PendingAuthority, "verify_request", "authority"),
            ("pending-expire", dynamic.PendingAuthority, "expire", "authority"),
            ("pending-freeze", dynamic.PendingAuthority, "freeze", "authority"),
            ("pending-ids", dynamic, "_ids", "authority"),
            ("pending-index-verify", dynamic.PendingAuthority, "_verify_index", "authority"),
            ("pending-index-transition", dynamic.PendingAuthority, "_replace_index", "authority"),
            ("pending-admission", jk.KERNEL, "_phase4_pending_tool_call_snapshot", "executor"),
            ("pending-consume", jk.KERNEL, "_consume_pending_tool_resume", "model"),
            ("pending-create", jk.KERNEL, "_register_stage_tool_resume", "model"),
            ("credential-resource-fact", resource, "fact_for_canonical_target", "authority"),
            ("credential-resource-snapshot", path_gate, "_resource_policy_snapshot", "authority"),
            ("credential-match", credential.RuntimeCredentialPolicy, "find", "authority"),
            ("diagnostic-policy-match", diagnostic, "_policy_match", "shared"),
            ("credential-post", jk.BACKEND._client, "post", "model"),
            ("credential-build", jk.BACKEND._client, "build_request", "model"),
            ("credential-publish", jk.OrchestrationEventHub, "_publish", "orchestration"),
            ("privacy-redact", privacy.PrivacyBoundary, "redact", "shared"),
            ("privacy-match", privacy.PrivacyBoundary, "_contains", "shared"),
            ("privacy-fragment-match", privacy.PrivacyBoundary, "_contains_fragment", "shared"),
            ("privacy-archive", privacy.PrivacyBoundary, "permits_archive", "shared"),
            ("privacy-diagnostic", privacy.PrivacyBoundary, "permits_diagnostic", "shared"),
            ("privacy-text-sink", jk, "_diagnostic_text", "shared"),
            ("privacy-upstream-sink", jk, "_upstream_diagnostic", "shared"),
            ("privacy-archive-sink", jk, "_diagnostic_archive_allowed", "shared"),
            ("privacy-log-install", privacy, "protect_logging_handlers", "shared"),
            ("privacy-formatter", privacy.ProtectedDiagnosticFormatter, "format", "shared"),
        ):
            guard.register(name=label, owner=owner, attribute=attr, scope=scope)

    guard.register_route_table(name="all-http-routes", app=jk.APP)
    guard.register_exception_handlers(name="http-exception-handlers", app=jk.APP)
    guard.seal()
    if consolidated_source is not None:
        consolidated_source.verify_for_authority_boundary()

    # The *outer* HTTP guard makes it impossible to defeat request/response
    # checks just by swapping jk.KERNEL.run in an otherwise unchanged APP.
    # ASGI wrapping itself remains inside the same interpreter trust domain.
    jk.APP.add_middleware(
        Phase9BASGIGuard, authority=guard,
        note_stream_failure=getattr(jk.KERNEL, "_note_outer_stream_failure", None),
        consolidated_source=consolidated_source,
    )
    jk._JACK_RUNTIME_CODE_AUTHORITY = guard
    setattr(jk, _PHASE9B_MARKER, True)
    return guard
