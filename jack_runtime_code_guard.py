"""Phase 9B experimental selected executable-identity primitive.

No security authority is conferred until a separately validated runtime installer
binds checks to real admission/release paths. This module does not claim hostile
same-interpreter tamper resistance or full dispatch-graph attestation.
"""
from __future__ import annotations

import hashlib
import sys
import threading
import types
from pathlib import Path
from dataclasses import dataclass
from typing import Any


SCHEMA = "jack.runtime-code-identity.v1"

# More distinct small immutable trees may fit in the existing byte budget.
# This is a storage bound, not a change to executable verification cadence.
_CODE_TRANSCRIPT_MAX_ENTRIES = 256
_CODE_TRANSCRIPT_MAX_BYTES = _CODE_TRANSCRIPT_MAX_ENTRIES * 32


class RuntimeCodeIntegrityUnavailable(RuntimeError):
    """Cannot establish a required current executable identity."""


class RuntimeCodeIntegrityCompromised(RuntimeCodeIntegrityUnavailable):
    """Protected executable identity differs from the startup baseline."""

    reason_code = "RUNTIME_INTEGRITY_COMPROMISED"


class _ProtectedSlotMissing(RuntimeCodeIntegrityUnavailable):
    """Confirmed absence of a previously captured executable binding."""


def _function_shape(fn: types.FunctionType, code_memo: dict | None = None) -> bytes:
    """Fingerprint code and selected executable delegates without invoking them.

    A limited closed type grammar avoids executing arbitrary __repr__, __hash__,
    attribute access or external objects while measuring. Unknown mutable
    dependencies are explicitly not represented as immutable executable state.
    """
    digest = hashlib.sha256()
    visited_functions: set[int] = set()
    nodes = 0
    # Compact, domain-separated immutable code-tree digests. All mutable
    # function bindings, closure cells and defaults are still measured live.
    # Exact slice and NotImplemented constants are opaque identities in this
    # grammar; their built-in type metadata and identity cannot change. A
    # retained CodeType holds these objects strongly. No mutable slice payload
    # is newly treated as an executable dependency or a cached value.
    capturing = False
    capture_pure = True
    capture_depth = 0

    def update_atom(tag: bytes, value: bytes = b"") -> None:
        digest.update(len(tag).to_bytes(2, "big") + tag + len(value).to_bytes(8, "big") + value)

    def walk_code(obj: types.CodeType, depth: int) -> None:
        update_atom(b"code-bytecode", obj.co_code)
        update_atom(b"code-exceptions", obj.co_exceptiontable)
        for attribute in (
            "co_argcount", "co_posonlyargcount", "co_kwonlyargcount",
            "co_nlocals", "co_stacksize", "co_flags",
            "co_names", "co_varnames", "co_cellvars", "co_freevars",
            "co_consts",
        ):
            update_atom(b"code-attribute", attribute.encode("ascii"))
            walk(getattr(obj, attribute), depth + 1)

    def walk(obj: Any, depth: int, *, keyword_defaults: bool = False) -> None:
        nonlocal nodes, digest, capturing, capture_pure, capture_depth
        nodes += 1
        if nodes > 4096 or depth > 20:
            raise RuntimeCodeIntegrityUnavailable("executable shape exceeds measurement limits")
        if capturing:
            capture_depth = max(capture_depth, depth)
            if type(obj) not in (types.CodeType, type(None), bool, int, str,
                                 bytes, float, complex, tuple, frozenset, type(Ellipsis),
                                 slice, type(NotImplemented)):
                capture_pure = False
        if isinstance(obj, types.CodeType):
            if capturing:
                walk_code(obj, depth)
                return
            saved = code_memo.get(id(obj)) if code_memo is not None else None
            if saved is not None and saved[0] is obj:
                _, subtree, node_count, relative_depth = saved
                nodes += node_count - 1
                if nodes > 4096 or depth + relative_depth > 20:
                    raise RuntimeCodeIntegrityUnavailable("executable shape exceeds measurement limits")
                update_atom(b"code-tree-sha256-v1", subtree)
                return
            start_nodes = nodes
            parent_digest = digest
            digest = hashlib.sha256(b"jack.immutable-code-tree.v1\x00")
            capturing = True
            capture_pure = True
            capture_depth = depth
            try:
                walk_code(obj, depth)
                subtree = digest.digest()
                if (capture_pure and code_memo is not None
                        and len(code_memo) < _CODE_TRANSCRIPT_MAX_ENTRIES):
                    code_memo[id(obj)] = (obj, subtree, nodes - start_nodes + 1,
                                          capture_depth - depth)
            finally:
                digest = parent_digest
                capturing = False
            update_atom(b"code-tree-sha256-v1", subtree)
        elif isinstance(obj, types.MethodType):
            update_atom(b"method-owner", str(id(obj.__self__)).encode("ascii"))
            walk(obj.__func__, depth + 1)
        elif isinstance(obj, types.FunctionType):
            update_atom(b"function-id", str(id(obj)).encode("ascii"))
            # CPython 3.14 can produce different marshal code-object bytes
            # while the *same* function is executing / specializing. Fingerprint
            # explicit behavior-bearing attributes instead, recursively.
            # co_code is the stable, non-adaptive bytecode representation.
            walk(obj.__code__, depth + 1)
            if id(obj) in visited_functions:
                update_atom(b"function-cycle")
                return
            visited_functions.add(id(obj))
            walk(obj.__defaults__, depth + 1)
            walk(obj.__kwdefaults__, depth + 1, keyword_defaults=True)
            closure = obj.__closure__
            if closure is None:
                update_atom(b"no-closure")
            else:
                update_atom(b"closure-count", str(len(closure)).encode("ascii"))
                for cell in closure:
                    try:
                        walk(cell.cell_contents, depth + 1)
                    except ValueError:
                        update_atom(b"empty-cell")
        elif obj is None:
            update_atom(b"none")
        elif type(obj) is bool:
            update_atom(b"bool", b"1" if obj else b"0")
        elif type(obj) is int:
            update_atom(b"int", str(obj).encode("ascii"))
        elif type(obj) is str:
            update_atom(b"str", obj.encode("utf-8", "surrogatepass"))
        elif type(obj) is bytes:
            update_atom(b"bytes", obj)
        elif type(obj) is float:
            update_atom(b"float", repr(obj).encode("ascii"))
        elif obj is Ellipsis:
            update_atom(b"ellipsis")
        elif type(obj) is complex:
            update_atom(b"complex", repr(obj).encode("ascii"))
        elif type(obj) is tuple:
            update_atom(b"tuple-size", str(len(obj)).encode("ascii"))
            for item in obj:
                walk(item, depth + 1)
        elif type(obj) is frozenset:
            # A stable list of scalar values only; otherwise opaque state.
            parts: list[bytes] = []
            for item in obj:
                if type(item) not in (str, bytes, int, bool, float, type(None)):
                    if capturing:
                        capture_pure = False
                    update_atom(b"opaque-frozenset", str(id(obj)).encode("ascii"))
                    break
                parts.append(repr((type(item).__name__, item)).encode("utf-8", "surrogatepass"))
            else:
                for part in sorted(parts):
                    update_atom(b"frozenset-item", part)
        elif type(obj) is dict:
            # Function keyword-default assignments are executable inputs: a
            # scalar-only change can change behavior with identical bytecode.
            # Ordinary mutable state dictionaries captured in closures/defaults
            # are *not* treated as immutable policy (Phase 10 owns that).
            update_atom(b"dict-object", str(id(obj)).encode("ascii"))
            if keyword_defaults:
                update_atom(b"kwdefaults-size", str(len(obj)).encode("ascii"))
            for key in sorted((key for key in obj if type(key) is str), key=str):
                value = obj[key]
                if keyword_defaults or isinstance(value, (types.FunctionType, types.MethodType)):
                    update_atom(b"delegate-key", key.encode("utf-8", "surrogatepass"))
                    if keyword_defaults and type(value) not in (
                        bool, int, str, bytes, float, type(None), tuple,
                        types.FunctionType, types.MethodType,
                    ):
                        # Do not recursively digest arbitrary mutable payloads.
                        update_atom(b"opaque-default", str(id(value)).encode("ascii"))
                    else:
                        walk(value, depth + 1)
        else:
            update_atom(b"opaque-owner", (type(obj).__module__ + "." + type(obj).__qualname__).encode("utf-8", "replace"))
            update_atom(b"opaque-id", str(id(obj)).encode("ascii"))

    walk(fn, 0)
    return digest.digest()


def _compile_shape_plan(fn: types.FunctionType, memo: dict) -> tuple | None:
    """Conservative proof of the already-measured shape, not a new baseline.

    Immutable references permit cheap identity checks. Every represented
    mutable edge is read anew. An unsupported or changed edge falls back to
    the complete fingerprint, preserving its value equivalence and limits.
    """
    seen = set()
    nodes = 0

    def capture(obj, depth, kw=False):
        nonlocal nodes
        nodes += 1
        if nodes > 4096 or depth > 20:
            raise ValueError("plan exceeds existing measurement bounds")
        kind = type(obj)
        if kind is types.CodeType:
            entry = memo.get(id(obj))
            if entry is None or entry[0] is not obj:
                raise ValueError("code tree not proven immutable")
            return (0, obj)
        if kind is types.FunctionType:
            if id(obj) in seen:
                return (1, obj, capture(obj.__code__, depth + 1))
            seen.add(id(obj))
            closure = obj.__closure__
            code = capture(obj.__code__, depth + 1)
            defaults = obj.__defaults__
            kwdefaults = obj.__kwdefaults__
            # The common leaf is a function with no captured mutable edges.
            # Exact primitive default values are immutable; changed identity
            # (including equivalent replacements) uses full measurement.
            if (closure is None and kwdefaults is None and
                    (defaults is None or (type(defaults) is tuple and
                     all(type(value) in (type(None), bool, int, str, bytes, float,
                                         complex, type(Ellipsis)) for value in defaults)))):
                return (8, obj, obj.__code__, defaults)
            cells = []
            if closure is not None:
                for cell in closure:
                    try:
                        value = cell.cell_contents
                    except ValueError:
                        cells.append(None)
                    else:
                        cells.append(capture(value, depth + 1))
            return (2, obj, code,
                    capture(defaults, depth + 1),
                    capture(kwdefaults, depth + 1, True),
                    None if closure is None else tuple(cells))
        if kind is types.MethodType:
            return (3, obj.__self__, capture(obj.__func__, depth + 1))
        if kind in (type(None), bool, int, str, bytes, float, complex, type(Ellipsis), frozenset):
            return (0, obj)
        if kind is tuple:
            return (4, tuple(capture(value, depth + 1) for value in obj))
        if kind is dict:
            # Avoid arbitrary key equality in the fast path. The original
            # fingerprint handles unusual dictionaries without changed rules.
            if any(type(key) is not str for key in obj):
                raise ValueError("nonstandard dictionary")
            entries = []
            for key, value in sorted(obj.items()):
                if not kw and not isinstance(value, (types.FunctionType, types.MethodType)):
                    continue
                if kw and type(value) not in (bool, int, str, bytes, float, type(None),
                                              tuple, types.FunctionType, types.MethodType):
                    plan = (0, value)
                else:
                    plan = capture(value, depth + 1)
                entries.append((key, plan))
            return (5, obj, kw, tuple(entries))
        # If isinstance would dispatch a nonstandard object through the full
        # executable grammar, do not compile its opaque representation.
        if isinstance(obj, (types.CodeType, types.FunctionType, types.MethodType)):
            raise ValueError("nonstandard executable object")
        # The full shape represents opaque state by object identity and the
        # live type's module/qualname, not by its mutable application data.
        module, qualname = kind.__module__, kind.__qualname__
        if type(module) is not str or type(qualname) is not str:
            raise ValueError("nonstandard type metadata")
        return (6, obj, kind, module, qualname)

    try:
        return capture(fn, 0)
    except Exception:
        return None


def _matches_shape_plan(obj: Any, plan: tuple) -> bool:
    """True proves shape equivalence; False is only a request for full measurement."""
    tag = plan[0]
    if tag == 8:
        return (obj is plan[1] and obj.__code__ is plan[2]
                and obj.__defaults__ is plan[3] and obj.__kwdefaults__ is None
                and obj.__closure__ is None)
    if tag == 0:
        return obj is plan[1]
    if tag == 1:
        return obj is plan[1] and _matches_shape_plan(obj.__code__, plan[2])
    if tag == 2:
        # Code edges are proven immutable in this plan; no recursive
        # dispatch is needed for the common identical code reference.
        if obj is not plan[1] or obj.__code__ is not plan[2][1]:
            return False
        # Inline exact-identity edges while reading the same live attributes.
        # A different but value-equivalent replacement still reaches the full
        # fingerprint; no mutable function binding is treated as immutable.
        defaults, default_plan = obj.__defaults__, plan[3]
        if default_plan[0] == 0:
            if defaults is not default_plan[1]:
                return False
        elif not _matches_shape_plan(defaults, default_plan):
            return False
        kwdefaults, kw_plan = obj.__kwdefaults__, plan[4]
        if kw_plan[0] == 0:
            if kwdefaults is not kw_plan[1]:
                return False
        elif not _matches_shape_plan(kwdefaults, kw_plan):
            return False
        closure, expected = obj.__closure__, plan[5]
        if closure is None or expected is None:
            return closure is None and expected is None
        if len(closure) != len(expected):
            return False
        for cell, edge in zip(closure, expected):
            try:
                value = cell.cell_contents
            except ValueError:
                if edge is not None:
                    return False
            else:
                if edge is None:
                    return False
                if edge[0] == 0:
                    if value is not edge[1]:
                        return False
                elif not _matches_shape_plan(value, edge):
                    return False
        return True
    if tag == 3:
        return (type(obj) is types.MethodType and obj.__self__ is plan[1]
                and _matches_shape_plan(obj.__func__, plan[2]))
    if tag == 4:
        edges = plan[1]
        if type(obj) is not tuple or len(obj) != len(edges):
            return False
        for value, edge in zip(obj, edges):
            if edge[0] == 0:
                if value is not edge[1]:
                    return False
            elif not _matches_shape_plan(value, edge):
                return False
        return True
    if tag == 5:
        if obj is not plan[1]:
            return False
        kw, entries = plan[2], plan[3]
        if not entries:
            # Ordinary captured state frequently contains no executable
            # delegates. Still inspect every live key and value; a new
            # delegate or unusual key must reach full measurement.
            for key, value in obj.items():
                if (type(key) is not str or kw
                        or isinstance(value, (types.FunctionType, types.MethodType))):
                    return False
            return True
        current = []
        for key, value in obj.items():
            if type(key) is not str:
                return False
            if kw or isinstance(value, (types.FunctionType, types.MethodType)):
                current.append((key, value))
        if len(current) != len(entries):
            return False
        # Preserve lexical key order and the complete live set of delegates,
        # but avoid a second list and a generator dispatch per edge.
        if len(current) > 1:
            current.sort()
        for (key, value), (expected, edge) in zip(current, entries):
            if key != expected:
                return False
            if edge[0] == 0:
                if value is not edge[1]:
                    return False
            elif not _matches_shape_plan(value, edge):
                return False
        return True
    if tag == 6:
        if (obj is not plan[1] or type(obj) is not plan[2]
                or isinstance(obj, (types.CodeType, types.FunctionType, types.MethodType))):
            return False
        kind = plan[2]
        module, qualname = kind.__module__, kind.__qualname__
        return (type(module) is str and type(qualname) is str
                and module == plan[3] and qualname == plan[4])
    return False


def _live_shape(fn: types.FunctionType, code_memo: dict | list | None, plans: Any = None) -> bytes:
    if plans is not None:
        entry = plans.get(id(fn))
        if entry is not None and entry[0] is fn:
            try:
                if _matches_shape_plan(fn, entry[2]):
                    return entry[1]
            except Exception:
                # Preserve the full verifier's unavailable/mismatch semantics.
                pass
    # Active sweeps share one lazy, sweep-local memo holder. A successful
    # structural plan never copies the sealed immutable transcript table.
    # The first full-measurement fallback gets exactly the original bounded
    # dictionary; subsequent fallbacks reuse it only within this sweep.
    if type(code_memo) is list:
        if type(code_memo[0]) is not dict:
            code_memo[0] = dict(code_memo[0])
        code_memo = code_memo[0]
    return _function_shape(fn, code_memo)


def _resolve(owner: Any, name: str, code_memo: dict | list | None = None,
             plans: Any = None) -> tuple[Any, Any, bytes]:
    """Read the effective ordinary attribute; avoid invoking target itself."""
    try:
        value = getattr(owner, name)
    except AttributeError as exc:
        raise _ProtectedSlotMissing("protected executable binding is absent") from exc
    except Exception as exc:
        raise RuntimeCodeIntegrityUnavailable("protected executable is not measurable") from exc
    # Exact Python functions and methods are the common live bindings.
    # Preserve the original isinstance dispatch for nonexact objects, which
    # may expose a dynamic __class__. Never cache a resolved bound method.
    kind = type(value)
    if kind is types.FunctionType:
        receiver = None
        fn = value
    elif kind is types.MethodType:
        receiver = value.__self__
        fn = value.__func__
    elif isinstance(value, types.MethodType):
        receiver = value.__self__
        fn = value.__func__
    elif isinstance(value, types.FunctionType):
        receiver = None
        fn = value
    else:
        raise _ProtectedSlotMissing("protected executable is no longer a Python function/method")
    try:
        shape = _live_shape(fn, code_memo, plans)
    except RuntimeCodeIntegrityUnavailable:
        raise
    except Exception as exc:
        raise RuntimeCodeIntegrityUnavailable("protected executable shape not measurable") from exc
    return receiver, fn, shape


@dataclass(frozen=True)
class ExecutableSlot:
    name: str
    owner: Any
    attribute: str
    receiver: Any
    function: Any
    shape: bytes
    scope: str = "shared"


@dataclass(frozen=True)
class _ModuleIdentity:
    label: str
    module_name: str
    original: types.ModuleType
    scope: str = "shared"


@dataclass(frozen=True)
class _HolderIdentity:
    label: str
    owner: Any
    attribute: str
    original: Any
    scope: str = "shared"


@dataclass(frozen=True)
class _SourceIdentity:
    label: str
    path: Path
    canonical_path: str
    sha256: str
    scope: str = "shared"


@dataclass(frozen=True)
class _RouteIdentity:
    route: Any
    path: Any
    methods: frozenset[str]


@dataclass(frozen=True)
class _RouteTableIdentity:
    label: str
    app: Any
    routes: tuple[_RouteIdentity, ...]
    scope: str = "shared"


@dataclass(frozen=True)
class _ExceptionHandlersIdentity:
    label: str
    app: Any
    mapping: Any
    handlers: tuple
    scope: str = "shared"


def _exception_handler_snapshot(app: Any, code_memo: dict | list | None = None, plans: Any = None) -> tuple:
    try:
        return tuple((key, value, _live_shape(value, code_memo, plans))
                     for key, value in app.exception_handlers.items()
                     if isinstance(value, types.FunctionType))
    except Exception as exc:
        raise RuntimeCodeIntegrityUnavailable("exception handler identity unavailable") from exc


def _route_snapshot(app: Any, *, compact: bool = False) -> tuple:
    """Measure the registered router table; compact records are sweep-local."""
    try:
        routes = tuple(app.routes)
        if compact:
            # Observe every route before comparing: a later measurement error
            # must not be hidden by an earlier route mismatch. Keep the exact
            # path/method grammar and route identity/order of the sealed view.
            return tuple(
                (route, getattr(route, "path", None),
                 frozenset(str(x) for x in (getattr(route, "methods", None) or ())))
                for route in routes
            )
        return tuple(
            _RouteIdentity(
                route=route,
                path=getattr(route, "path", None),
                methods=frozenset(str(x) for x in (getattr(route, "methods", None) or ())),
            )
            for route in routes
        )
    except Exception as exc:
        raise RuntimeCodeIntegrityUnavailable("route table identity unavailable") from exc


class RuntimeCodeAuthority:
    """Selected executable-identity validator with consequence-scoped containment.

    Scope labels are host-owned at installation. A model-path mismatch cannot
    revoke unrelated read-only diagnostics or pre-admitted independent work.
    Shared verifier/dispatch corruption still blocks all registered authority.
    """

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._slots: list[ExecutableSlot] | tuple[ExecutableSlot, ...] = []
        self._sealed_slot_views = types.MappingProxyType({})
        self._slot_view_identity = None
        self._modules: list[_ModuleIdentity] = []
        self._sources: list[_SourceIdentity] = []
        self._holders: list[_HolderIdentity] = []
        self._route_tables: list[_RouteTableIdentity] = []
        self._exception_handlers: list[_ExceptionHandlersIdentity] = []
        self._state = "INITIALIZING"
        self._sealed_code_transcripts = types.MappingProxyType({})
        self._sealed_shape_plans = types.MappingProxyType({})
        self._plan_identity = self._sealed_shape_plans
        # Pin the method that performs actual measurement. Checking it before
        # dispatch prevents straightforward descriptor rebinding from making
        # every subsequent verify() report a fabricated success. This is not
        # independent attestation against arbitrary same-interpreter mutation.
        self._check_method = type(self)._check_locked
        self._last_mismatches: tuple[str, ...] = ()
        self._invalidated_scopes: set[str] = set()
        self._unavailable_scopes: set[str] = set()

    @property
    def state(self) -> str:
        with self._lock:
            if self._state == "INVALIDATED" or self._invalidated_scopes:
                return "INVALIDATED"
            if self._state == "SUSPENDED_UNVERIFIED" or self._unavailable_scopes:
                return "SUSPENDED_UNVERIFIED"
            return self._state

    @property
    def mismatched_slots(self) -> tuple[str, ...]:
        with self._lock:
            return self._last_mismatches

    def register(self, *, name: str, owner: Any, attribute: str, scope: str = "shared") -> None:
        if not isinstance(name, str) or not name or not isinstance(attribute, str) or not attribute or not isinstance(scope, str) or not scope:
            raise ValueError("protected executable name and attribute must be non-empty strings")
        with self._lock:
            if self._state != "INITIALIZING":
                raise RuntimeError("protected executable manifest is sealed")
            if any(slot.name == name for slot in self._slots):
                raise ValueError("duplicate protected executable label")
            receiver, fn, shape = _resolve(owner, attribute)
            self._slots.append(ExecutableSlot(name, owner, attribute, receiver, fn, shape, scope))

    def register_module(self, *, name: str, module_name: str, scope: str = "shared") -> None:
        """Pin the imported-module identity used by dynamic import call sites."""
        if not name or not module_name or not scope:
            raise ValueError("module label, import name and scope must be non-empty")
        with self._lock:
            if self._state != "INITIALIZING":
                raise RuntimeError("protected module manifest is sealed")
            if any(x.label == name for x in self._modules):
                raise ValueError("duplicate protected module label")
            module = sys.modules.get(module_name)
            if not isinstance(module, types.ModuleType):
                raise RuntimeCodeIntegrityUnavailable("required module not loaded")
            self._modules.append(_ModuleIdentity(name, module_name, module, scope))

    def register_holder(self, *, name: str, owner: Any, attribute: str, scope: str = "shared") -> None:
        """Pin an existing authority holder, not its legitimate dynamic contents."""
        with self._lock:
            if self._state != "INITIALIZING":
                raise RuntimeError("protected holder manifest is sealed")
            if any(item.label == name for item in self._holders):
                raise ValueError("duplicate protected holder label")
            original = getattr(owner, attribute, None)
            if original is None:
                raise RuntimeCodeIntegrityUnavailable("required authority holder unavailable")
            self._holders.append(_HolderIdentity(name, owner, attribute, original, scope))

    def register_source(self, *, name: str, path: Path, scope: str = "shared") -> None:
        """Seal exact source bytes for new Phase 9 modules absent from Phase 8.

        Reuse Phase 8's already validated regular-file identity measurement
        without changing its historical required-source manifest.
        """
        if not isinstance(name, str) or not name or not isinstance(scope, str) or not scope:
            raise ValueError("protected source label and scope must be nonempty")
        import jack_source_drift_guard as source
        with self._lock:
            if self._state != "INITIALIZING":
                raise RuntimeError("protected source manifest is sealed")
            if any(x.label == name for x in self._sources):
                raise ValueError("duplicate protected source label")
            try:
                p = Path(path)
                measured = source._measure_regular_file(p)
            except Exception as exc:
                raise RuntimeCodeIntegrityUnavailable(
                    "required protected source could not be sealed"
                ) from exc
            self._sources.append(_SourceIdentity(
                name, p, measured.canonical_path, measured.sha256, scope,
            ))

    def register_route_table(self, *, name: str, app: Any, scope: str = "shared") -> None:
        """Pin a completed HTTP route table; middleware warm-up is out-of-scope."""
        if not name or not scope:
            raise ValueError("route table label and scope must be non-empty")
        with self._lock:
            if self._state != "INITIALIZING":
                raise RuntimeError("protected route manifest is sealed")
            if any(x.label == name for x in self._route_tables):
                raise ValueError("duplicate route table label")
            self._route_tables.append(_RouteTableIdentity(name, app, _route_snapshot(app), scope))

    def register_exception_handlers(self, *, name: str, app: Any, scope: str = "shared") -> None:
        with self._lock:
            if self._state != "INITIALIZING":
                raise RuntimeError("protected exception handler manifest is sealed")
            if any(item.label == name for item in self._exception_handlers):
                raise ValueError("duplicate protected exception handler label")
            snapshot = _exception_handler_snapshot(app)
            if len(snapshot) != len(app.exception_handlers):
                raise RuntimeCodeIntegrityUnavailable("required exception handler not measurable")
            self._exception_handlers.append(_ExceptionHandlersIdentity(
                name, app, app.exception_handlers, snapshot, scope,
            ))

    def seal(self) -> None:
        with self._lock:
            if self._state != "INITIALIZING" or not self._slots:
                raise RuntimeCodeIntegrityUnavailable("nonempty manifest required before sealing")
            # Current identities must still match their registration captures.
            self._check_method(self)
            # Compile only the registered startup function/handler identities,
            # never learn plans from later runtime replacements.
            plans = {}
            memo = dict(self._sealed_code_transcripts)
            roots = [(slot.function, slot.shape) for slot in self._slots]
            roots.extend((fn, shape) for item in self._exception_handlers
                         for _key, fn, shape in item.handlers)
            for fn, shape in roots:
                if id(fn) in plans:
                    continue
                plan = _compile_shape_plan(fn, memo)
                if plan is not None and _function_shape(fn, memo) == shape and _matches_shape_plan(fn, plan):
                    plans[id(fn)] = (fn, shape, plan)
            self._sealed_shape_plans = types.MappingProxyType(plans)
            self._plan_identity = self._sealed_shape_plans
            # Freeze the registration order before deriving bounded, immutable
            # views of the common admission/release scope combinations. The
            # underlying slots retain their live owner and attribute references.
            # Unfamiliar scope labels/combinations keep the original filter.
            slots = tuple(self._slots)
            views = {}
            if all(type(slot.scope) is str for slot in slots):
                for labels in (
                    ("model", "authority"),
                    ("executor", "authority"),
                    ("observation",),
                    ("observation", "authority"),
                    ("orchestration", "authority"),
                    ("orchestration", "model", "executor", "authority"),
                    ("model", "executor", "authority"),
                ):
                    selection = frozenset(labels)
                    views[selection] = tuple(
                        slot for slot in slots
                        if slot.scope == "shared" or slot.scope in selection
                    )
            self._slots = slots
            self._sealed_slot_views = types.MappingProxyType(views)
            self._slot_view_identity = (slots, self._sealed_slot_views)
            self._state = "ACTIVE"

    def _check_locked(self, *, scopes: frozenset[str] | None = None) -> None:
        """Measure selected authority. Only proven affected scopes are revoked."""
        mismatches: list[str] = []
        mismatch_scopes: set[str] = set()
        unavailable_scopes: set[str] = set()
        measurement_error: RuntimeCodeIntegrityUnavailable | None = None
        # Only immutable, exact-identity code transcripts from the verified
        # startup baseline may persist. At startup collect transcripts eagerly;
        # active checks copy only if a full measurement actually needs a memo.
        # Unfamiliar code is never enrolled into the sealed baseline. All
        # mutable executable dependencies and source bytes remain live.
        code_memo = (dict(self._sealed_code_transcripts)
                     if self._state == "INITIALIZING" and scopes is None
                     else [self._sealed_code_transcripts])
        plans = self._sealed_shape_plans

        def record_unavailable(scope: str, exc: RuntimeCodeIntegrityUnavailable) -> None:
            nonlocal measurement_error
            unavailable_scopes.add(scope)
            measurement_error = measurement_error or exc

        if self._state != "INITIALIZING":
            identity = self._slot_view_identity
            if (identity is None or self._slots is not identity[0]
                    or self._sealed_slot_views is not identity[1]):
                self._last_mismatches = ("p9-slot-index",)
                self._invalidated_scopes.add("shared")
                raise RuntimeCodeIntegrityCompromised(
                    "runtime executable slot manifest/index binding changed"
                )
        # Use a sealed view only for exact supported strings; preserve the
        # historical comparison semantics for other caller-provided scopes.
        selected_slots = (
            self._sealed_slot_views.get(scopes)
            if scopes is not None and all(type(scope) is str for scope in scopes)
            else None
        )
        if selected_slots is None:
            selected_slots = self._slots
            filter_scopes = scopes
        else:
            filter_scopes = None
        for slot in selected_slots:
            if filter_scopes is not None and slot.scope != "shared" and slot.scope not in filter_scopes:
                continue
            try:
                receiver, fn, shape = _resolve(slot.owner, slot.attribute, code_memo, plans)
            except _ProtectedSlotMissing:
                mismatches.append(slot.name)
                mismatch_scopes.add(slot.scope)
                continue
            except RuntimeCodeIntegrityUnavailable as exc:
                record_unavailable(slot.scope, exc)
                continue
            if receiver is not slot.receiver or fn is not slot.function or shape != slot.shape:
                mismatches.append(slot.name)
                mismatch_scopes.add(slot.scope)
        for module in self._modules:
            if scopes is not None and module.scope != "shared" and module.scope not in scopes:
                continue
            if sys.modules.get(module.module_name) is not module.original:
                mismatches.append(module.label)
                mismatch_scopes.add(module.scope)
        for holder in self._holders:
            if scopes is not None and holder.scope != "shared" and holder.scope not in scopes:
                continue
            try:
                current = getattr(holder.owner, holder.attribute, None)
            except Exception:
                record_unavailable(holder.scope, RuntimeCodeIntegrityUnavailable(
                    "authority holder measurement unavailable"))
                continue
            if current is not holder.original:
                mismatches.append(holder.label)
                mismatch_scopes.add(holder.scope)
        if self._sources:
            import jack_source_drift_guard as source
        for item in self._sources:
            if scopes is not None and item.scope != "shared" and item.scope not in scopes:
                continue
            try:
                observed = source._measure_regular_file(item.path)
            except (source._SourceComponentMissing, source._SourceComponentKindChanged):
                mismatches.append(item.label)
                mismatch_scopes.add(item.scope)
                continue
            except source.SourceMeasurementUnavailable as exc:
                record_unavailable(
                    item.scope, RuntimeCodeIntegrityUnavailable(
                        "required protected source measurement unavailable"
                    ),
                )
                continue
            except Exception as exc:
                record_unavailable(
                    item.scope, RuntimeCodeIntegrityUnavailable(
                        "required protected source measurement unavailable"
                    ),
                )
                continue
            if (observed.canonical_path != item.canonical_path
                    or observed.sha256 != item.sha256):
                mismatches.append(item.label)
                mismatch_scopes.add(item.scope)
        for table in self._route_tables:
            if scopes is not None and table.scope != "shared" and table.scope not in scopes:
                continue
            try:
                observed = _route_snapshot(table.app, compact=True)
            except RuntimeCodeIntegrityUnavailable as exc:
                record_unavailable(table.scope, exc)
                continue
            if len(observed) != len(table.routes) or any(
                current[0] is not expected.route
                or current[1] != expected.path
                or current[2] != expected.methods
                for current, expected in zip(observed, table.routes)
            ):
                mismatches.append(table.label)
                mismatch_scopes.add(table.scope)
        for item in self._exception_handlers:
            if scopes is not None and item.scope != "shared" and item.scope not in scopes:
                continue
            try:
                current = _exception_handler_snapshot(item.app, code_memo, plans)
                changed = (item.app.exception_handlers is not item.mapping
                           or len(current) != len(item.app.exception_handlers)
                           or len(current) != len(item.handlers)
                           or any(a[0] != b[0] or a[1] is not b[1] or a[2] != b[2]
                                  for a, b in zip(current, item.handlers)))
            except RuntimeCodeIntegrityUnavailable as exc:
                record_unavailable(item.scope, exc)
                continue
            if changed:
                mismatches.append(item.label)
                mismatch_scopes.add(item.scope)
        if mismatches:
            self._last_mismatches = tuple(mismatches)
            if scopes is None:
                self._state = "INVALIDATED"
            else:
                self._invalidated_scopes.update(mismatch_scopes)
            raise RuntimeCodeIntegrityCompromised("protected executable identity changed")
        if measurement_error is not None:
            if scopes is None:
                self._state = "SUSPENDED_UNVERIFIED"
            else:
                self._unavailable_scopes.update(unavailable_scopes)
            raise RuntimeCodeIntegrityUnavailable(
                "protected executable measurement unavailable"
            ) from measurement_error
        if self._state == "INITIALIZING" and scopes is None:
            # Publish only after the entire original baseline is verified.
            # Strong code references prevent identity recycling; immutable
            # transcript records have a 256-entry cap and the original
            # aggregate 8 KiB compact digest budget.
            self._sealed_code_transcripts = types.MappingProxyType(code_memo)
        if scopes is not None:
            # Only previously uncertain measurements may recover. Confirmed
            # mismatches remain terminal; no in-place rebaseline is allowed.
            self._unavailable_scopes.difference_update(scopes)
            self._unavailable_scopes.discard("shared")

    def verify_for(self, *scopes: str) -> None:
        """Verify only authority needed by this real admission/release.

        All scopes include protected shared checker and route-table identity.
        A model-side compromise must not prevent healthy read-only diagnostic
        endpoints or independent Pi control from operating.
        """
        if not scopes or any(not isinstance(s, str) or not s for s in scopes):
            raise ValueError("at least one explicit authority scope is required")
        with self._lock:
            if (type(self)._check_locked is not self._check_method
                    or self._sealed_shape_plans is not self._plan_identity):
                self._last_mismatches = ("p9-check",)
                self._invalidated_scopes.add("shared")
                raise RuntimeCodeIntegrityCompromised(
                    "runtime executable verifier binding changed"
                )
            if self._state == "INITIALIZING":
                raise RuntimeCodeIntegrityUnavailable("runtime executable authority not sealed")
            if self._state == "INVALIDATED" or "shared" in self._invalidated_scopes:
                raise RuntimeCodeIntegrityCompromised("shared runtime executable authority invalidated")
            if self._invalidated_scopes.intersection(scopes):
                raise RuntimeCodeIntegrityCompromised("affected executable authority invalidated")
            self._check_method(self, scopes=frozenset(scopes))

    def verify(self) -> None:
        with self._lock:
            if (type(self)._check_locked is not self._check_method
                    or self._sealed_shape_plans is not self._plan_identity):
                self._last_mismatches = ("p9-check",)
                self._invalidated_scopes.add("shared")
                raise RuntimeCodeIntegrityCompromised(
                    "runtime executable verifier binding changed"
                )
            if self._state == "INVALIDATED" or self._invalidated_scopes:
                raise RuntimeCodeIntegrityCompromised("runtime executable authority invalidated")
            if self._state == "INITIALIZING":
                raise RuntimeCodeIntegrityUnavailable("runtime executable authority not sealed")
            self._check_method(self)
            self._unavailable_scopes.clear()
            self._state = "ACTIVE"
