from __future__ import annotations

import atexit
import hashlib
import json
import os
import re
import stat
import sys
import threading
import types
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from enum import Enum
from functools import wraps
from pathlib import Path, PosixPath, WindowsPath
from typing import Any, Dict, Iterator, Optional, Tuple


SOURCE_BASELINE_SCHEMA = "jack.source-authority.baseline.v1"
SOURCE_BASELINE_VERSION = 1
DEFAULT_PERIODIC_VERIFY_SECONDS = 1.0
_SOURCE_SCOPES = frozenset({"shared", "model", "authority", "executor", "orchestration", "observation"})
_COMPONENT_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
_MUTATING_ORCHESTRATION_PATHS = frozenset(
    {"/v1/tasks", "/v1/tasks/cancel", "/v1/session/new"}
)
_DEBUGGING_DURABLE_COMMIT_NAMES = (
    "_debugging_write_open_intake_report",
    "_debugging_freeze_intake",
    "_debugging_atomic_replace_report",
)


class SourceAuthorityState(str, Enum):
    INITIALIZING = "INITIALIZING"
    ACTIVE = "ACTIVE"
    SUSPENDED_UNVERIFIED = "SUSPENDED_UNVERIFIED"
    INVALIDATED = "INVALIDATED"


class SourceAuthorityError(RuntimeError):
    """Base Phase-8 source-authority error."""


class SourceBaselineCreationError(SourceAuthorityError):
    """The serving runtime could not establish its initial exact source identity."""


class SourceComponentSetSealed(SourceAuthorityError):
    """An authority-bearing source component attempted to join after activation."""


class SourceAuthorityUnavailable(SourceAuthorityError):
    """Kernel authority is not currently available from the source baseline."""


class SourceAuthorityInvalidated(SourceAuthorityUnavailable):
    """Confirmed source drift terminally invalidated this runtime's authority."""


class ProtectedSourceReloadDenied(SourceAuthorityError):
    """A sealed authority module must not be executed again in this runtime."""


class SourceMeasurementUnavailable(SourceAuthorityError):
    """Current source identity could not be deterministically measured."""


class _SourceComponentMissing(SourceAuthorityError):
    pass


class _SourceComponentKindChanged(SourceAuthorityError):
    pass


@dataclass(frozen=True)
class SourceComponentBaseline:
    component_id: str
    canonical_path: str
    expected_kind: str
    sha256: str
    scope: str = "shared"


@dataclass(frozen=True)
class RuntimeSourceBaseline:
    schema: str
    version: int
    baseline_instance_id: str
    runtime_id: str
    lane_id: str
    components: Tuple[SourceComponentBaseline, ...]
    aggregate_sha256: str

    @property
    def component_ids(self) -> Tuple[str, ...]:
        return tuple(item.component_id for item in self.components)


@dataclass(frozen=True)
class SourceVerificationResult:
    prior_state: SourceAuthorityState
    state: SourceAuthorityState
    transition_sequence: int
    baseline_instance_id: str
    verified: bool
    mismatched_component_ids: Tuple[str, ...] = ()
    unavailable_component_ids: Tuple[str, ...] = ()


@dataclass(frozen=True)
class SourceStateTransition:
    prior_state: SourceAuthorityState
    state: SourceAuthorityState
    transition_sequence: int
    changed: bool


@dataclass(frozen=True)
class _MeasuredSource:
    canonical_path: str
    sha256: str


def _sha256_stream(handle: Any) -> str:
    digest = hashlib.sha256()
    while True:
        chunk = handle.read(1024 * 1024)
        if not chunk:
            break
        digest.update(chunk)
    return digest.hexdigest()


def _measure_regular_file(path: Path) -> _MeasuredSource:
    """Measure one source file from exact bytes and explicit object kind.

    Missing paths and deterministic file-kind transitions are source mismatches.
    Other OS read failures are epistemically different: Jack cannot establish
    current identity and Phase 8 must suspend rather than falsely claim drift.
    Metadata such as mtime and size is never used as source identity.
    """

    # Sealed components already supply native Path objects. Avoid rebuilding
    # the same path or expanding a home directory on an absolute pathname.
    # Retain strict canonical resolution, pre-open kind check, open-handle
    # kind check and byte-for-byte hashing on EVERY measurement.
    raw = path if type(path) in (PosixPath, WindowsPath) else Path(path)
    if not raw.is_absolute():
        raw = raw.expanduser()
    try:
        canonical = raw.resolve(strict=True)
    except FileNotFoundError as exc:
        raise _SourceComponentMissing(str(raw)) from exc
    except OSError as exc:
        raise SourceMeasurementUnavailable(type(exc).__name__) from exc
    except RuntimeError as exc:
        raise SourceMeasurementUnavailable(type(exc).__name__) from exc

    # Classify path kind before opening. On Windows, opening a directory can
    # surface as PermissionError rather than IsADirectoryError; object kind is
    # nevertheless a deterministic fact and must not be mislabeled unavailable.
    try:
        path_mode = canonical.stat().st_mode
    except FileNotFoundError as exc:
        raise _SourceComponentMissing(str(canonical)) from exc
    except OSError as exc:
        raise SourceMeasurementUnavailable(type(exc).__name__) from exc
    if not stat.S_ISREG(path_mode):
        raise _SourceComponentKindChanged(str(canonical))

    try:
        with canonical.open("rb") as handle:
            handle_mode = os.fstat(handle.fileno()).st_mode
            if not stat.S_ISREG(handle_mode):
                raise _SourceComponentKindChanged(str(canonical))
            digest = _sha256_stream(handle)
    except FileNotFoundError as exc:
        raise _SourceComponentMissing(str(canonical)) from exc
    except _SourceComponentKindChanged:
        raise
    except OSError as exc:
        raise SourceMeasurementUnavailable(type(exc).__name__) from exc

    return _MeasuredSource(
        canonical_path=str(canonical),
        sha256=digest,
    )


def _baseline_digest(
    runtime_id: str,
    lane_id: str,
    components: Tuple[SourceComponentBaseline, ...],
) -> str:
    material = {
        "schema": SOURCE_BASELINE_SCHEMA,
        "version": SOURCE_BASELINE_VERSION,
        "runtime_id": runtime_id,
        "lane_id": lane_id,
        "components": [
            {
                "component_id": item.component_id,
                "canonical_path": item.canonical_path,
                "expected_kind": item.expected_kind,
                "sha256": item.sha256,
                **({"scope": item.scope} if item.scope != "shared" else {}),
            }
            for item in components
        ],
    }
    encoded = json.dumps(
        material,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


class RuntimeSourceAuthority:
    """Process-local Phase-8 source authority and immutable active baseline.

    The lock is the synchronization boundary shared by source-state transition
    and future final consequence/release admission. Callers must never hold an
    admission across model cognition; it is intentionally for the narrow final
    authority transition only.
    """

    def __init__(self, *, runtime_id: str, lane_id: str) -> None:
        self.runtime_id = str(runtime_id or "").strip()
        self.lane_id = str(lane_id or "").strip()
        if not self.runtime_id:
            raise ValueError("runtime_id must not be empty")
        if not self.lane_id:
            raise ValueError("lane_id must not be empty")

        self._lock = threading.RLock()
        self._state = SourceAuthorityState.INITIALIZING
        self._transition_sequence = 0
        self._pending_components: Dict[str, Path] = {}
        self._pending_scopes: Dict[str, str] = {}
        # Legacy all-shared installations retain their exact lifecycle semantics.
        self._scope_states: Optional[Dict[str, SourceAuthorityState]] = None
        self._baseline: Optional[RuntimeSourceBaseline] = None
        self._sealed_measurement_paths = types.MappingProxyType({})
        self._periodic_stop = threading.Event()
        self._periodic_thread: Optional[threading.Thread] = None
        self._periodic_interval_seconds: Optional[float] = None

    @property
    def state(self) -> SourceAuthorityState:
        with self._lock:
            return self._state

    @property
    def transition_sequence(self) -> int:
        with self._lock:
            return self._transition_sequence

    @property
    def baseline(self) -> RuntimeSourceBaseline:
        with self._lock:
            if self._baseline is None:
                raise SourceBaselineCreationError("source baseline is not sealed")
            return self._baseline

    def status_snapshot(self) -> Dict[str, Any]:
        """Return safe source-authority observability without source paths."""

        with self._lock:
            baseline = self._baseline
            thread = self._periodic_thread
            return {
                "state": self._state.value,
                "runtime_id": self.runtime_id,
                "lane_id": self.lane_id,
                "baseline_instance_id": (
                    baseline.baseline_instance_id if baseline is not None else None
                ),
                "baseline_sha256": (
                    baseline.aggregate_sha256 if baseline is not None else None
                ),
                "component_count": len(baseline.components) if baseline is not None else 0,
                **({"scope_states": {scope: self._effective_scope_state(scope).value
                                     for scope in sorted(_SOURCE_SCOPES)}}
                   if self._scope_states is not None else {}),
                "periodic_verification_running": bool(
                    thread is not None and thread.is_alive()
                ),
                "verification_interval_seconds": self._periodic_interval_seconds,
            }

    def register_component(self, component_id: str, path: Path, *, scope: str = "shared") -> None:
        """Register authority source only while INITIALIZING."""

        cid = str(component_id or "").strip()
        if _COMPONENT_ID_RE.fullmatch(cid) is None:
            raise ValueError("invalid Source Drift Protection source component_id")
        if scope not in _SOURCE_SCOPES:
            raise ValueError("unknown protected source scope")
        candidate = Path(path).expanduser()

        with self._lock:
            if self._state is not SourceAuthorityState.INITIALIZING:
                raise SourceComponentSetSealed(
                    "Source Drift Protection protected source set is sealed; restart is required"
                )
            prior = self._pending_components.get(cid)
            if prior is not None:
                if prior != candidate or self._pending_scopes[cid] != scope:
                    raise SourceBaselineCreationError(
                        f"source component {cid!r} cannot be rebound"
                    )
                return
            self._pending_components[cid] = candidate
            self._pending_scopes[cid] = scope

    def seal(self) -> RuntimeSourceBaseline:
        with self._lock:
            if self._state is not SourceAuthorityState.INITIALIZING:
                if self._baseline is None:
                    raise SourceBaselineCreationError("source baseline state is invalid")
                return self._baseline
            if not self._pending_components:
                raise SourceBaselineCreationError("protected source set is empty")

            measured = []
            seen_paths = set()
            try:
                for component_id in sorted(self._pending_components):
                    current = _measure_regular_file(
                        self._pending_components[component_id]
                    )
                    canonical_key = os.path.normcase(current.canonical_path)
                    if canonical_key in seen_paths:
                        raise SourceBaselineCreationError(
                            "multiple source component identities resolve to one canonical path"
                        )
                    seen_paths.add(canonical_key)
                    measured.append(
                        SourceComponentBaseline(
                            component_id=component_id,
                            canonical_path=current.canonical_path,
                            expected_kind="regular_file",
                            sha256=current.sha256,
                            scope=self._pending_scopes[component_id],
                        )
                    )
            except (_SourceComponentMissing, _SourceComponentKindChanged) as exc:
                raise SourceBaselineCreationError(
                    "protected source component is missing or not a regular file"
                ) from exc
            except SourceMeasurementUnavailable as exc:
                raise SourceBaselineCreationError(
                    "protected source identity could not be measured before activation"
                ) from exc

            components = tuple(measured)
            baseline = RuntimeSourceBaseline(
                schema=SOURCE_BASELINE_SCHEMA,
                version=SOURCE_BASELINE_VERSION,
                baseline_instance_id=str(uuid.uuid4()),
                runtime_id=self.runtime_id,
                lane_id=self.lane_id,
                components=components,
                aggregate_sha256=_baseline_digest(
                    self.runtime_id,
                    self.lane_id,
                    components,
                ),
            )
            # Cache only native pathname representations, never measurements,
            # metadata, selected-state outcomes, or authorization verdicts.
            self._sealed_measurement_paths = types.MappingProxyType({
                item.canonical_path: Path(item.canonical_path)
                for item in components
            })
            self._baseline = baseline
            if any(item.scope != "shared" for item in components):
                self._scope_states = {scope: SourceAuthorityState.ACTIVE for scope in _SOURCE_SCOPES}
            self._pending_components.clear()
            self._pending_scopes.clear()
            self._state = SourceAuthorityState.ACTIVE
            return baseline

    @contextmanager
    def admit(self) -> Iterator[RuntimeSourceBaseline]:
        """Serialize final authority admission against suspension/invalidation."""

        self._lock.acquire()
        try:
            if self._state is SourceAuthorityState.INVALIDATED:
                raise SourceAuthorityInvalidated(
                    "Source Drift Protection source authority is terminally invalidated"
                )
            if self._state is not SourceAuthorityState.ACTIVE:
                raise SourceAuthorityUnavailable(
                    "Source Drift Protection source authority is not currently verified"
                )
            if self._baseline is None:
                raise SourceAuthorityUnavailable("Source Drift Protection source baseline is unavailable")
            yield self._baseline
        finally:
            self._lock.release()

    @staticmethod
    def _selected_scopes(scopes: Tuple[str, ...]) -> frozenset[str]:
        if not scopes or any(not isinstance(scope, str) or scope not in _SOURCE_SCOPES for scope in scopes):
            raise ValueError("explicit known source authority scopes required")
        return frozenset((*scopes, "shared"))

    @staticmethod
    def _combined_state(states: Iterator[SourceAuthorityState]) -> SourceAuthorityState:
        values = tuple(states)
        for candidate in (SourceAuthorityState.INVALIDATED,
                          SourceAuthorityState.SUSPENDED_UNVERIFIED,
                          SourceAuthorityState.INITIALIZING):
            if candidate in values:
                return candidate
        return SourceAuthorityState.ACTIVE

    def _effective_scope_state(self, scope: str) -> SourceAuthorityState:
        # Called under the source lock. Shared authority is always a dependency.
        if self._scope_states is None:
            return self._state
        return self._combined_state(iter((self._scope_states["shared"], self._scope_states[scope])))

    def covers_source(self, path: Path, scope: str) -> bool:
        """True only for an exactly registered path at equal-or-stronger scope.

        Startup-only inventory query. Never treats an unsealed authority,
        unknown scope, or unresolvable path as coverage.
        """
        if scope not in _SOURCE_SCOPES:
            return False
        try:
            canonical = os.path.normcase(str(Path(path).resolve(strict=True)))
        except (OSError, RuntimeError):
            return False
        with self._lock:
            if self._baseline is None:
                return False
            return any(os.path.normcase(item.canonical_path) == canonical
                       and item.scope in ("shared", scope)
                       for item in self._baseline.components)

    @contextmanager
    def admit_scopes(self, *scopes: str) -> Iterator[RuntimeSourceBaseline]:
        """Check live sealed scope state, without performing disk I/O."""
        selected = self._selected_scopes(scopes)
        with self._lock:
            if self._scope_states is None:
                with self.admit() as baseline:
                    yield baseline
                return
            state = self._combined_state(self._scope_states[scope] for scope in selected)
            if state is SourceAuthorityState.INVALIDATED:
                raise SourceAuthorityInvalidated("Affected source authority is terminally invalidated")
            if state is not SourceAuthorityState.ACTIVE or self._baseline is None:
                raise SourceAuthorityUnavailable("Affected source authority is not currently verified")
            yield self._baseline

    def verify_for_scopes(self, *scopes: str) -> None:
        """Exactly remeasure selected dependencies at a consequential boundary."""
        self._selected_scopes(scopes)
        if self._scope_states is None:
            self.verify_for_authority_boundary()
            return
        try:
            self.verify_now(*scopes)
        except Exception as exc:
            # Unknown verifier failure cannot safely be attributed to one scope.
            self._suspend_unverified()
            raise SourceAuthorityUnavailable("Source authority verification unavailable") from exc
        with self.admit_scopes(*scopes):
            pass

    def _verify_scoped_locked(self, scopes: Tuple[str, ...]) -> SourceVerificationResult:
        baseline = self._baseline
        states = self._scope_states
        if baseline is None or states is None:
            raise SourceBaselineCreationError("scoped source baseline is not sealed")
        selected = self._selected_scopes(scopes) if scopes else _SOURCE_SCOPES
        prior_state = self._state
        mismatched = []
        unavailable = []
        mismatch_scopes = set()
        unavailable_scopes = set()
        for expected in baseline.components:
            if expected.scope not in selected or states[expected.scope] is SourceAuthorityState.INVALIDATED:
                continue
            try:
                path = self._sealed_measurement_paths.get(expected.canonical_path)
                if path is None:
                    path = Path(expected.canonical_path)
                observed = _measure_regular_file(path)
            except (_SourceComponentMissing, _SourceComponentKindChanged):
                mismatched.append(expected.component_id)
                mismatch_scopes.add(expected.scope)
                continue
            except SourceMeasurementUnavailable:
                unavailable.append(expected.component_id)
                unavailable_scopes.add(expected.scope)
                continue
            if observed.canonical_path != expected.canonical_path or observed.sha256 != expected.sha256:
                mismatched.append(expected.component_id)
                mismatch_scopes.add(expected.scope)
        for scope in selected:
            if states[scope] is SourceAuthorityState.INVALIDATED:
                continue
            states[scope] = (
                SourceAuthorityState.INVALIDATED if scope in mismatch_scopes else
                SourceAuthorityState.SUSPENDED_UNVERIFIED if scope in unavailable_scopes else
                SourceAuthorityState.ACTIVE
            )
        self._state = self._combined_state(iter(states.values()))
        if self._state is not prior_state:
            self._transition_sequence += 1
        return SourceVerificationResult(
            prior_state=prior_state, state=self._state,
            transition_sequence=self._transition_sequence,
            baseline_instance_id=baseline.baseline_instance_id,
            verified=self._state is SourceAuthorityState.ACTIVE,
            mismatched_component_ids=tuple(sorted(mismatched)),
            unavailable_component_ids=tuple(sorted(unavailable)),
        )

    def _suspend_unverified(self) -> SourceStateTransition:
        with self._lock:
            prior_state = self._state
            if self._scope_states is not None:
                for scope, state in self._scope_states.items():
                    if state is not SourceAuthorityState.INVALIDATED:
                        self._scope_states[scope] = SourceAuthorityState.SUSPENDED_UNVERIFIED
            if self._state is not SourceAuthorityState.INVALIDATED:
                self._state = SourceAuthorityState.SUSPENDED_UNVERIFIED
            changed = prior_state is not self._state
            if changed:
                self._transition_sequence += 1
            return SourceStateTransition(
                prior_state=prior_state,
                state=self._state,
                transition_sequence=self._transition_sequence,
                changed=changed,
            )

    def verify_now(self, *scopes: str) -> SourceVerificationResult:
        """Perform one bounded deterministic verification against the baseline.

        This does not claim continuous historical attestation. A mismatch found
        here terminally invalidates this runtime. An inability to measure moves
        authority to SUSPENDED_UNVERIFIED until a later exact verification
        succeeds. INVALIDATED is terminal and cannot be repaired in place.
        The returned transition fact is established entirely under this lock,
        including its monotonic source-owned transition sequence.
        """

        with self._lock:
            baseline = self._baseline
            if baseline is None:
                raise SourceBaselineCreationError("source baseline is not sealed")
            if scopes:
                self._selected_scopes(scopes)
            if self._scope_states is not None:
                return self._verify_scoped_locked(scopes)
            prior_state = self._state
            if self._state is SourceAuthorityState.INVALIDATED:
                return SourceVerificationResult(
                    prior_state=prior_state,
                    state=self._state,
                    transition_sequence=self._transition_sequence,
                    baseline_instance_id=baseline.baseline_instance_id,
                    verified=False,
                )

            mismatched = []
            unavailable = []
            for expected in baseline.components:
                try:
                    path = self._sealed_measurement_paths.get(expected.canonical_path)
                    if path is None:
                        path = Path(expected.canonical_path)
                    observed = _measure_regular_file(path)
                except (_SourceComponentMissing, _SourceComponentKindChanged):
                    mismatched.append(expected.component_id)
                    continue
                except SourceMeasurementUnavailable:
                    unavailable.append(expected.component_id)
                    continue

                if (
                    observed.canonical_path != expected.canonical_path
                    or observed.sha256 != expected.sha256
                ):
                    mismatched.append(expected.component_id)

            if mismatched:
                self._state = SourceAuthorityState.INVALIDATED
            elif unavailable:
                self._state = SourceAuthorityState.SUSPENDED_UNVERIFIED
            else:
                self._state = SourceAuthorityState.ACTIVE

            if prior_state is not self._state:
                self._transition_sequence += 1

            return SourceVerificationResult(
                prior_state=prior_state,
                state=self._state,
                transition_sequence=self._transition_sequence,
                baseline_instance_id=baseline.baseline_instance_id,
                verified=self._state is SourceAuthorityState.ACTIVE,
                mismatched_component_ids=tuple(sorted(mismatched)),
                unavailable_component_ids=tuple(sorted(unavailable)),
            )

    def verify_for_authority_boundary(self) -> None:
        """Remeasure at a required authority boundary, then atomically admit it."""

        try:
            self.verify_now()
        except Exception as exc:
            self._suspend_unverified()
            raise SourceAuthorityUnavailable(
                "Source Drift Protection source identity could not be verified at authority boundary"
            ) from exc
        with self.admit():
            pass

    def start_periodic_verification(
        self,
        *,
        interval_seconds: float = DEFAULT_PERIODIC_VERIFY_SECONDS,
    ) -> None:
        """Run bounded background remeasurement without claiming attestation."""

        interval = float(interval_seconds)
        if not (0.05 <= interval <= 60.0):
            raise ValueError(
                "Source Drift Protection verification interval must be between 0.05 and 60 seconds"
            )
        with self._lock:
            if self._baseline is None:
                raise SourceBaselineCreationError("source baseline is not sealed")
            if self._periodic_thread is not None and self._periodic_thread.is_alive():
                return
            self._periodic_interval_seconds = interval
            self._periodic_stop.clear()

            def worker() -> None:
                while not self._periodic_stop.wait(interval):
                    try:
                        result = self.verify_now()
                    except Exception:
                        # If the verifier itself cannot establish source truth,
                        # authority suspends rather than pretending it remains valid.
                        self._suspend_unverified()
                        continue
                    if result.state is SourceAuthorityState.INVALIDATED:
                        with self._lock:
                            # A local scope failure must not stop supervision of
                            # independent scopes. Shared failure is terminal for all.
                            if (self._scope_states is None or
                                    self._scope_states["shared"] is SourceAuthorityState.INVALIDATED):
                                return

            self._periodic_thread = threading.Thread(
                target=worker,
                name=f"jack-source-verify-{self.runtime_id}",
                daemon=True,
            )
            self._periodic_thread.start()

    def stop_periodic_verification(self, *, timeout: float = 2.0) -> None:
        self._periodic_stop.set()
        thread = self._periodic_thread
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=max(0.0, float(timeout)))


_REQUIRED_AUTHORITY_MODULES: Tuple[Tuple[str, str], ...] = (
    ("jack_evidence_guard.py", "jack_evidence_guard"),
    ("jack_path_policy.py", "jack_path_policy"),
    ("jack_posix_paths.py", "jack_posix_paths"),
    ("jack_executor_contract.py", "jack_executor_contract"),
    ("jack_consequence_gate.py", "jack_consequence_gate"),
    ("jack_authority_ledger.py", "jack_authority_ledger"),
    ("jack_responses_compat.py", "jack_responses_compat"),
    ("jack_credential_guard.py", "jack_credential_guard"),
    ("jack_diagnostic_guard.py", "jack_diagnostic_guard"),
    ("jack_credential_resource_guard.py", "jack_credential_resource_guard"),
    ("jack_phase7_ledger.py", "jack_phase7_ledger"),
)

_REQUIRED_PREDECESSOR_MARKERS = (
    "_JACK_EVIDENCE_PROVENANCE_GUARD_INSTALLED",
    "_JACK_CONSEQUENCE_GATE_INSTALLED",
    "_JACK_AUTHORITY_LEDGER_INSTALLED",
    "_JACK_CREDENTIAL_GUARD_INSTALLED",
    "_JACK_DIAGNOSTIC_CREDENTIAL_DLP_INSTALLED",
    "_JACK_CREDENTIAL_RESOURCE_GUARD_INSTALLED",
    "_JACK_PHASE7_LEDGER_INSTALLED",
)


def _canonical_execution_path(filename: str) -> Optional[str]:
    """Resolve a represented Python source filename, not a command or tool path."""
    if not filename or filename.startswith("<"):
        return None
    try:
        return os.path.normcase(str(Path(filename).resolve(strict=False)))
    except (OSError, RuntimeError, ValueError):
        return None


class ProtectedSourceLoadGuard:
    """Prevent standard Python loading/re-execution of sealed authority source.

    Only installed in the secured serving process. Cached imports remain
    usable; unrelated imports and ordinary dynamic Python execution are not
    restricted. A protected module is loaded once; replacement requires a
    fresh secured process, not in-place resealing. This is not an interpreter
    sandbox or provenance proof for arbitrary code with a fabricated filename.
    """

    def __init__(self, authority: RuntimeSourceAuthority) -> None:
        protected = {
            os.path.normcase(item.canonical_path): item.scope
            for item in authority.baseline.components
        }
        modules = []
        covered = set()
        # Capture actual loaded module names, including the serving entrypoint
        # when it runs as __main__. Do not require any optional provider.
        for name, module in tuple(sys.modules.items()):
            if not isinstance(module, types.ModuleType):
                continue
            filename = vars(module).get("__file__")
            if not isinstance(filename, str):
                continue
            canonical = _canonical_execution_path(filename)
            if canonical in protected:
                modules.append((name, protected[canonical]))
                covered.add(canonical)
        if covered != set(protected):
            raise SourceBaselineCreationError(
                "required source module was not preloaded before loading guard activation"
            )
        self.module_scopes = tuple(sorted(modules))
        self._names = frozenset(name for name, _scope in modules)
        self._paths = frozenset(protected)
        self._probe = object()
        self._audit_observed = False

    def find_spec(self, fullname, path=None, target=None):
        # Cached normal imports never call the finder. A missing/reloaded
        # protected name may not silently select a new loader or source path.
        if fullname in self._names:
            raise ProtectedSourceReloadDenied(
                "protected authority module replacement requires a fresh secured process"
            )
        return None

    def audit(self, event, args):
        if event == "jack.source_loading.probe" and args and args[0] is self._probe:
            self._audit_observed = True
        elif event == "exec" and args and isinstance(args[0], types.CodeType):
            # Standard SourceFileLoader, cached bytecode, direct file specs,
            # runpy and explicit exec of code attributed to protected source
            # all cross this event before execution. No source parsing.
            filename = args[0].co_filename
            if _canonical_execution_path(filename) in self._paths:
                raise ProtectedSourceReloadDenied(
                    "protected authority source re-execution requires a fresh secured process"
                )

    def activate(self) -> None:
        # Python can suppress an addaudithook RuntimeError from an existing
        # hook. Check delivery rather than assume registration succeeded.
        sys.addaudithook(self.audit)
        sys.audit("jack.source_loading.probe", self._probe)
        if not self._audit_observed:
            raise SourceBaselineCreationError("protected source execution guard unavailable")
        sys.meta_path.insert(0, self)


def install_protected_source_loading(jk: Any, authority: RuntimeSourceAuthority) -> ProtectedSourceLoadGuard:
    """Activate once after sealing and before secured runtime composition."""
    if authority is not getattr(jk, "_JACK_SOURCE_AUTHORITY", None):
        raise SourceBaselineCreationError("source loading authority ownership mismatch")
    if getattr(jk, "_JACK_PROTECTED_SOURCE_LOADER", None) is not None:
        raise SourceComponentSetSealed("protected source loading is already sealed")
    authority.verify_for_authority_boundary()
    guard = ProtectedSourceLoadGuard(authority)
    guard.activate()
    jk._JACK_PROTECTED_SOURCE_LOADER = guard
    return guard


def _loaded_module_source(module_name: str) -> Path:
    module = sys.modules.get(module_name)
    path = getattr(module, "__file__", None) if module is not None else None
    if not path:
        raise SourceBaselineCreationError(
            f"required authority module {module_name!r} was not loaded before Source Drift Protection sealing"
        )
    return Path(path)


def _default_component_paths(
    jk: Any,
    *,
    launch_entrypoint_path: Optional[Path],
) -> Tuple[Tuple[str, Path], ...]:
    kernel_path = getattr(jk, "__file__", None)
    if not kernel_path:
        raise SourceBaselineCreationError("Jack Kernel source path is unavailable")

    items = [("jack_kernel.py", Path(kernel_path))]
    items.extend(
        (component_id, _loaded_module_source(module_name))
        for component_id, module_name in _REQUIRED_AUTHORITY_MODULES
    )
    items.append(("jack_source_drift_guard.py", Path(__file__)))
    if launch_entrypoint_path is not None:
        items.append(("jack_secure_entrypoint.py", Path(launch_entrypoint_path)))
    return tuple(items)


def _canonical_requested_identity(
    requested: Tuple[Tuple[str, Path], ...],
) -> Dict[str, str]:
    """Resolve repeat-install component identities without re-measuring bytes."""

    identity: Dict[str, str] = {}
    for component_id, path in requested:
        try:
            canonical_path = os.path.normcase(
                str(Path(path).expanduser().resolve(strict=False))
            )
        except (OSError, RuntimeError) as exc:
            raise SourceComponentSetSealed(
                "Source Drift Protection protected source identity cannot be re-established; restart is required"
            ) from exc

        prior = identity.get(component_id)
        if prior is not None and prior != canonical_path:
            raise SourceComponentSetSealed(
                "Source Drift Protection protected source set is sealed; restart is required"
            )
        identity[component_id] = canonical_path
    return identity


def _install_kernel_release_enforcement(
    jk: Any,
    authority: RuntimeSourceAuthority,
) -> None:
    kernel = getattr(jk, "KERNEL", None)
    if kernel is None:
        raise RuntimeError("Source Drift Protection requires Jack KERNEL")
    current_run = getattr(kernel, "run", None)
    current_stream = getattr(kernel, "stream", None)
    if not callable(current_run) or not callable(current_stream):
        raise RuntimeError("Source Drift Protection requires Kernel run/stream release seams")

    if not getattr(current_run, "_jack_phase8_source_authority", False):
        original_run = current_run

        @wraps(original_run)
        async def source_governed_run(*args: Any, **kwargs: Any):
            authority.verify_for_scopes("model", "authority")
            result = await original_run(*args, **kwargs)
            authority.verify_for_scopes("model", "authority")
            return result

        source_governed_run._jack_phase8_source_authority = True
        source_governed_run._jack_phase8_original = original_run
        kernel.run = source_governed_run

    if not getattr(current_stream, "_jack_phase8_source_authority", False):
        original_stream = current_stream

        @wraps(original_stream)
        async def source_governed_stream(*args: Any, **kwargs: Any):
            authority.verify_for_scopes("model", "authority")
            source_stream = original_stream(*args, **kwargs)
            try:
                async for chunk in source_stream:
                    try:
                        with authority.admit_scopes("model", "authority"):
                            pass
                    except SourceAuthorityUnavailable as exc:
                        # Notify the suspended transaction owner before closing.
                        # Never advance an interrupted stream toward a commit.
                        note = getattr(kernel, "_note_outer_stream_failure", None)
                        if callable(note):
                            note(exc)
                        raise
                    yield chunk
            finally:
                close = getattr(source_stream, "aclose", None)
                if callable(close):
                    await close()

        source_governed_stream._jack_phase8_source_authority = True
        source_governed_stream._jack_phase8_original = original_stream
        kernel.stream = source_governed_stream


def _install_tool_release_enforcement(
    jk: Any,
    authority: RuntimeSourceAuthority,
) -> None:
    current = getattr(jk, "_phase4_partition_structured_tool_calls", None)
    if not callable(current) or getattr(current, "_jack_phase8_source_authority", False):
        return
    original = current

    @wraps(original)
    def source_governed_tool_release(*args: Any, **kwargs: Any):
        authority.verify_for_scopes("model", "executor", "authority")
        return original(*args, **kwargs)

    source_governed_tool_release._jack_phase8_source_authority = True
    source_governed_tool_release._jack_phase8_original = original
    jk._phase4_partition_structured_tool_calls = source_governed_tool_release


def _install_tool_checkpoint_enforcement(jk: Any, authority: RuntimeSourceAuthority) -> None:
    kernel = getattr(jk, "KERNEL", None)
    current = getattr(kernel, "_register_stage_tool_resume", None)
    if not callable(current) or getattr(current, "_jack_phase8_source_authority", False):
        return

    @wraps(current)
    async def source_governed_checkpoint(*args: Any, **kwargs: Any):
        authority.verify_for_scopes("model", "executor", "authority")
        return await current(*args, **kwargs)

    source_governed_checkpoint._jack_phase8_source_authority = True
    source_governed_checkpoint._jack_phase8_original = current
    kernel._register_stage_tool_resume = source_governed_checkpoint


def _install_executor_admission_enforcement(
    jk: Any,
    authority: RuntimeSourceAuthority,
) -> None:
    current = getattr(jk, "_phase4_executor_admission_decision", None)
    if not callable(current):
        raise RuntimeError("Source Drift Protection requires Restricted Paths / Workspace Lock executor admission seam")
    if getattr(current, "_jack_phase8_source_authority", False):
        return
    original = current

    @wraps(original)
    def source_governed_executor_admission(*args: Any, **kwargs: Any):
        authority.verify_for_scopes("executor", "authority")
        return original(*args, **kwargs)

    source_governed_executor_admission._jack_phase8_source_authority = True
    source_governed_executor_admission._jack_phase8_original = original
    jk._phase4_executor_admission_decision = source_governed_executor_admission


def _install_debugging_durable_commit_enforcement(
    jk: Any,
    authority: RuntimeSourceAuthority,
) -> None:
    """Gate Jack-owned disk mutations without blocking safe pending cognition."""

    for name in _DEBUGGING_DURABLE_COMMIT_NAMES:
        current = getattr(jk, name, None)
        if not callable(current) or getattr(current, "_jack_phase8_source_authority", False):
            continue
        original = current

        @wraps(original)
        def source_governed_commit(*args: Any, __original=original, **kwargs: Any):
            authority.verify_for_scopes("model", "executor", "authority")
            return __original(*args, **kwargs)

        source_governed_commit._jack_phase8_source_authority = True
        source_governed_commit._jack_phase8_original = original
        setattr(jk, name, source_governed_commit)


def _install_orchestration_enforcement(
    jk: Any,
    authority: RuntimeSourceAuthority,
) -> None:
    current = getattr(jk, "_proxy_pi_control_request", None)
    if not callable(current):
        return
    if getattr(current, "_jack_phase8_source_authority", False):
        return
    original = current

    @wraps(original)
    async def source_governed_proxy(
        request: Any,
        method: str,
        path: str,
        *args: Any,
        **kwargs: Any,
    ):
        if (
            str(method or "").upper() == "POST"
            and str(path or "") in _MUTATING_ORCHESTRATION_PATHS
        ):
            # This is the source-authority admission point. Once admitted, the
            # external worker action may settle; later drift cannot rewrite truth.
            if str(path or "") == "/v1/tasks":
                authority.verify_for_scopes("orchestration", "model", "executor", "authority")
            else:
                authority.verify_for_scopes("orchestration", "authority")
        return await original(request, method, path, *args, **kwargs)

    source_governed_proxy._jack_phase8_source_authority = True
    source_governed_proxy._jack_phase8_original = original
    jk._proxy_pi_control_request = source_governed_proxy


def _install_evidence_release_enforcement(
    jk: Any,
    authority: RuntimeSourceAuthority,
) -> None:
    current = getattr(jk, "_project_tool_evidence_release", None)
    if not callable(current) or getattr(current, "_jack_phase8_source_authority", False):
        return

    @wraps(current)
    def source_governed_evidence(*args: Any, **kwargs: Any):
        authority.verify_for_scopes("model", "authority")
        result = current(*args, **kwargs)
        authority.verify_for_scopes("model", "authority")
        return result

    source_governed_evidence._jack_phase8_source_authority = True
    source_governed_evidence._jack_phase8_original = current
    jk._project_tool_evidence_release = source_governed_evidence


def _install_http_observability(
    jk: Any,
    authority: RuntimeSourceAuthority,
) -> None:
    app = getattr(jk, "APP", None)
    json_response = getattr(jk, "JSONResponse", None)
    if app is None or not callable(json_response):
        return

    async def source_authority_unavailable_handler(_request: Any, _exc: Exception):
        snapshot = authority.status_snapshot()
        return json_response(
            status_code=503,
            content={
                "error": "jack_source_authority_unavailable",
                "source_authority_state": snapshot["state"],
                "runtime_id": authority.runtime_id,
                "lane_id": authority.lane_id,
            },
        )

    add_handler = getattr(app, "add_exception_handler", None)
    if callable(add_handler):
        add_handler(SourceAuthorityUnavailable, source_authority_unavailable_handler)

    routes = getattr(app, "routes", ())
    if any(getattr(route, "path", None) == "/jack/source-authority" for route in routes):
        return
    get = getattr(app, "get", None)
    if not callable(get):
        return

    @get("/jack/source-authority")
    async def source_authority_status(request: Any):
        enforce = getattr(jk, "enforce_kernel_auth", None)
        if callable(enforce):
            await enforce(request)
        return authority.status_snapshot()


def activate_runtime_enforcement(
    jk: Any,
    authority: RuntimeSourceAuthority,
    *,
    start_periodic: bool = True,
    periodic_interval_seconds: float = DEFAULT_PERIODIC_VERIFY_SECONDS,
) -> RuntimeSourceAuthority:
    """Activate Phase-8C live enforcement without redefining Phase-8B install."""

    if not isinstance(authority, RuntimeSourceAuthority):
        raise TypeError("authority must be RuntimeSourceAuthority")
    if authority is not getattr(jk, "_JACK_SOURCE_AUTHORITY", None):
        raise RuntimeError("Source Drift Protection authority does not own this Jack runtime")
    if not getattr(jk, "_JACK_SOURCE_AUTHORITY_INSTALLED", False):
        raise RuntimeError("Source Drift Protection requires an installed Source Drift Protection baseline")

    # Separate activation verification preserves the Phase-8A ordering:
    # sealed baseline -> exact pre-ready verification -> live enforcement -> ready.
    authority.verify_for_authority_boundary()

    if not getattr(jk, "_JACK_SOURCE_RUNTIME_ENFORCEMENT_INSTALLED", False):
        _install_kernel_release_enforcement(jk, authority)
        _install_tool_release_enforcement(jk, authority)
        _install_tool_checkpoint_enforcement(jk, authority)
        _install_executor_admission_enforcement(jk, authority)
        _install_debugging_durable_commit_enforcement(jk, authority)
        _install_orchestration_enforcement(jk, authority)
        _install_evidence_release_enforcement(jk, authority)
        _install_http_observability(jk, authority)
        jk._JACK_SOURCE_RUNTIME_ENFORCEMENT_INSTALLED = True

    if not getattr(jk, "_JACK_SOURCE_RUNTIME_ATEXIT_REGISTERED", False):
        atexit.register(authority.stop_periodic_verification)
        jk._JACK_SOURCE_RUNTIME_ATEXIT_REGISTERED = True

    if start_periodic:
        authority.start_periodic_verification(
            interval_seconds=periodic_interval_seconds,
        )
    return authority


def install(
    jk: Any,
    *,
    launch_entrypoint_path: Optional[Path] = None,
    extra_components: Tuple[Tuple[str, Path, str], ...] = (),
) -> RuntimeSourceAuthority:
    """Seal one process-local active-source baseline exactly once."""

    requested = _default_component_paths(
        jk,
        launch_entrypoint_path=launch_entrypoint_path,
    )

    # The original standalone inventory and component labels remain unchanged.
    # The secured host may extend it before sealing. Deduplicate only across
    # the explicit extra inventory; an ambiguous original manifest still fails.
    requested_scoped = [(label, path, "shared") for label, path in requested]
    canonical_indices: Dict[str, int] = {}
    # Keep all declared labels, including aliases removed from the inventory.
    # Otherwise a later declaration can silently rebind a deduplicated alias.
    declared_labels: Dict[str, str] = {}
    for index, (label, path, _scope) in enumerate(requested_scoped):
        try:
            canonical = os.path.normcase(str(Path(path).resolve(strict=True)))
        except (OSError, RuntimeError) as exc:
            raise SourceBaselineCreationError("required source path unavailable") from exc
        if canonical in canonical_indices:
            raise SourceBaselineCreationError("multiple source component identities resolve to one canonical path")
        if label in declared_labels and declared_labels[label] != canonical:
            raise SourceBaselineCreationError("source component label cannot be rebound")
        declared_labels[label] = canonical
        canonical_indices[canonical] = index
    for label, path, scope in extra_components:
        if scope not in _SOURCE_SCOPES or _COMPONENT_ID_RE.fullmatch(label) is None:
            raise SourceBaselineCreationError("invalid extended source registration")
        try:
            canonical = os.path.normcase(str(Path(path).resolve(strict=True)))
        except (OSError, RuntimeError) as exc:
            raise SourceBaselineCreationError("extended source path unavailable") from exc
        prior_canonical = declared_labels.get(label)
        if prior_canonical is not None and prior_canonical != canonical:
            raise SourceBaselineCreationError("extended source component label cannot be rebound")
        declared_labels[label] = canonical
        index = canonical_indices.get(canonical)
        if index is not None:
            prior_label, prior_path, prior_scope = requested_scoped[index]
            # Different non-shared scopes form a conservative shared dependency.
            if prior_scope != scope:
                requested_scoped[index] = (prior_label, prior_path, "shared")
        else:
            canonical_indices[canonical] = len(requested_scoped)
            requested_scoped.append((label, Path(path), scope))

    existing = getattr(jk, "_JACK_SOURCE_AUTHORITY", None)
    if getattr(jk, "_JACK_SOURCE_AUTHORITY_INSTALLED", False):
        if not isinstance(existing, RuntimeSourceAuthority):
            raise RuntimeError("Source Drift Protection source-authority marker exists without valid state")

        sealed_identity = {
            item.component_id: (os.path.normcase(item.canonical_path), item.scope)
            for item in existing.baseline.components
        }
        requested_identity = _canonical_requested_identity(tuple(
            (label, path) for label, path, _scope in requested_scoped
        ))
        scoped_identity = {label: (requested_identity[label], scope)
                           for label, _path, scope in requested_scoped}
        if sealed_identity != scoped_identity:
            raise SourceComponentSetSealed(
                "Source Drift Protection protected source set is sealed; restart is required"
            )
        return existing

    missing = [
        name
        for name in _REQUIRED_PREDECESSOR_MARKERS
        if not getattr(jk, name, False)
    ]
    if missing:
        raise SourceBaselineCreationError(
            "Source Drift Protection baseline requires all predecessor authority extensions before sealing"
        )

    runtime_id = str(getattr(jk, "RUNTIME_ID", "") or "").strip()
    lane_id = str(getattr(jk, "LANE_ID", "") or "").strip()
    authority = RuntimeSourceAuthority(runtime_id=runtime_id, lane_id=lane_id)

    for component_id, path, scope in requested_scoped:
        authority.register_component(component_id, path, scope=scope)

    baseline = authority.seal()

    jk._JACK_SOURCE_AUTHORITY = authority
    jk._JACK_SOURCE_AUTHORITY_INSTALLED = True
    jk.SourceAuthorityState = SourceAuthorityState
    jk.SourceAuthorityUnavailable = SourceAuthorityUnavailable
    jk.SourceAuthorityInvalidated = SourceAuthorityInvalidated
    jk.RUNTIME_SOURCE_BASELINE_SHA256 = baseline.aggregate_sha256
    jk.RUNTIME_SOURCE_BASELINE_COMPONENTS = tuple(baseline.component_ids)

    register = getattr(jk, "_register_runtime_manifest_components", None)
    if callable(register):
        register({"jack_source_drift_guard.py": Path(__file__).resolve()})

    return authority
