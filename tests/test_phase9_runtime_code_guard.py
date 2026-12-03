from __future__ import annotations

import sys
import types
from types import SimpleNamespace

import pytest

from jack_runtime_code_guard import (
    RuntimeCodeAuthority,
    RuntimeCodeIntegrityCompromised,
    RuntimeCodeIntegrityUnavailable,
)


def _guard(owner, name="go"):
    guard = RuntimeCodeAuthority()
    guard.register(name="protected", owner=owner, attribute=name)
    guard.seal()
    return guard


def test_unchanged_binding_and_sealed_registration():
    def run(): return "safe"
    owner = SimpleNamespace(go=run)
    guard = _guard(owner)
    guard.verify()
    with pytest.raises(RuntimeError):
        guard.register(name="extra", owner=owner, attribute="go")
    assert guard.state == "ACTIVE"


def test_rebinding_is_terminal_even_after_restoration():
    def run(): return "safe"
    owner = SimpleNamespace(go=run)
    guard = _guard(owner)
    owner.go = lambda: "unsafe"
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()
    owner.go = run
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_code_object_replacement_is_detected():
    def run(): return "safe"
    def other(): return "unsafe"
    guard = _guard(SimpleNamespace(go=run))
    run.__code__ = other.__code__
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_constant_only_change_is_detected():
    def run(): return 17
    guard = _guard(SimpleNamespace(go=run))
    run.__code__ = run.__code__.replace(co_consts=(None, 18))
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_bound_method_descriptor_is_stable():
    class Service:
        def go(self): return 1
    guard = _guard(Service())
    guard.verify()
    assert guard.state == "ACTIVE"


def test_removed_binding_is_confirmed_compromise():
    def run(): return "safe"
    owner = SimpleNamespace(go=run)
    guard = _guard(owner)
    del owner.go
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()
    assert guard.state == "INVALIDATED"


def test_callable_replaced_with_noncallable_is_confirmed():
    owner = SimpleNamespace(go=lambda: "safe")
    guard = _guard(owner)
    owner.go = None
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_transient_measurement_unavailable_can_be_reverified():
    class Unstable:
        blocked = False
        def __init__(self, fn): self.go = fn
        def __getattribute__(self, name):
            if name == "go" and object.__getattribute__(self, "blocked"):
                raise PermissionError("synthetic unavailable")
            return object.__getattribute__(self, name)
    owner = Unstable(lambda: "safe")
    guard = _guard(owner)
    owner.blocked = True
    with pytest.raises(RuntimeCodeIntegrityUnavailable):
        guard.verify()
    assert guard.state == "SUSPENDED_UNVERIFIED"
    owner.blocked = False
    guard.verify()
    assert guard.state == "ACTIVE"


def test_confirmed_mismatch_outranks_other_slot_measurement_failure():
    class Unstable:
        blocked = False
        def __init__(self, fn): self.go = fn
        def __getattribute__(self, name):
            if name == "go" and object.__getattribute__(self, "blocked"):
                raise PermissionError("synthetic unavailable")
            return object.__getattribute__(self, name)
    fn = lambda: "safe"
    owner = SimpleNamespace(go=fn)
    unstable = Unstable(fn)
    guard = RuntimeCodeAuthority()
    guard.register(name="confirmed", owner=owner, attribute="go")
    guard.register(name="unavailable", owner=unstable, attribute="go")
    guard.seal()
    owner.go = lambda: "changed"
    unstable.blocked = True
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()
    assert guard.mismatched_slots == ("confirmed",)


def test_default_callable_delegate_replacement():
    def good(): return "safe"
    def bad(): return "unsafe"
    def run(delegate=good): return delegate()
    guard = _guard(SimpleNamespace(go=run))
    run.__defaults__ = (bad,)
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_keyword_only_default_value_change():
    def run(*, permit=False): return permit
    guard = _guard(SimpleNamespace(go=run))
    run.__kwdefaults__["permit"] = True
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_nested_code_constant_change():
    def run():
        def nested(): return 21
        return nested()
    def changed():
        def nested(): return 22
        return nested()
    guard = _guard(SimpleNamespace(go=run))
    run.__code__ = changed.__code__
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_closure_delegate_replacement():
    def construct():
        def safe(): return "safe"
        def unsafe(): return "unsafe"
        delegate = safe
        def run(): return delegate()
        return run, unsafe
    run, unsafe = construct()
    guard = _guard(SimpleNamespace(go=run))
    run.__closure__[0].cell_contents = unsafe
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_mutable_closure_data_is_not_misclassified_as_code():
    state = {"turn": 1}
    def run(): return state["turn"]
    guard = _guard(SimpleNamespace(go=run))
    state["turn"] = 2
    guard.verify()
    assert guard.state == "ACTIVE"


def test_unmeasurable_builtin_is_rejected():
    guard = RuntimeCodeAuthority()
    with pytest.raises(RuntimeCodeIntegrityUnavailable):
        guard.register(name="builtin", owner=SimpleNamespace(go=len), attribute="go")


def test_module_replacement_detected(monkeypatch):
    name = "_phase9_identity_test_module"
    original = types.ModuleType(name)
    monkeypatch.setitem(sys.modules, name, original)
    guard = RuntimeCodeAuthority()
    guard.register(name="fn", owner=SimpleNamespace(go=lambda: 1), attribute="go")
    guard.register_module(name="module", module_name=name)
    guard.seal()
    guard.verify()
    monkeypatch.setitem(sys.modules, name, types.ModuleType(name))
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()
    assert guard.mismatched_slots == ("module",)


def test_fastapi_lazily_builds_middleware_without_false_alarm():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    app = FastAPI()
    @app.get("/phase9")
    async def protected(): return {"safe": True}
    route = next(x for x in app.routes if getattr(x, "path", None) == "/phase9")
    guard = RuntimeCodeAuthority()
    guard.register(name="endpoint", owner=route, attribute="endpoint")
    guard.register(name="route-app", owner=route, attribute="app")
    guard.register(name="dependant", owner=route.dependant, attribute="call")
    guard.register_route_table(name="routes", app=app)
    guard.seal()
    assert app.middleware_stack is None
    with TestClient(app) as client:
        assert client.get("/phase9").json() == {"safe": True}
    assert app.middleware_stack is not None
    guard.verify()


def test_fastapi_route_app_replacement():
    from fastapi import FastAPI
    app = FastAPI()
    @app.get("/phase9")
    async def protected(): return "safe"
    route = next(x for x in app.routes if getattr(x, "path", None) == "/phase9")
    guard = _guard(route, "app")
    async def bypass(_scope, _receive, _send): pass
    route.app = bypass
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_fastapi_route_table_extension():
    from fastapi import FastAPI
    app = FastAPI()
    @app.get("/phase9")
    async def protected(): return "safe"
    route = next(x for x in app.routes if getattr(x, "path", None) == "/phase9")
    guard = RuntimeCodeAuthority()
    guard.register(name="endpoint", owner=route, attribute="endpoint")
    guard.register_route_table(name="routes", app=app)
    guard.seal()
    @app.post("/bypass")
    async def bypass(): return "unsafe"
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_unrelated_runtime_state_does_not_invalidate():
    async def run(_body): return "safe"
    owner = SimpleNamespace(go=run, stage={"turn": 1})
    guard = _guard(owner)
    owner.stage["turn"] = 2
    guard.verify()
    assert guard.state == "ACTIVE"


def test_scoped_model_mismatch_preserves_independent_execution_and_observation():
    model = SimpleNamespace(run=lambda: "model-safe")
    execution = SimpleNamespace(admit=lambda: "executor-safe")
    observation = SimpleNamespace(status=lambda: "healthy")
    guard = RuntimeCodeAuthority()
    guard.register(name="model", owner=model, attribute="run", scope="model")
    guard.register(name="executor", owner=execution, attribute="admit", scope="executor")
    guard.register(name="status", owner=observation, attribute="status", scope="observation")
    guard.seal()
    model.run = lambda: "untrusted"
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model")
    assert guard.state == "INVALIDATED"
    guard.verify_for("executor")
    guard.verify_for("observation")
    assert execution.admit() == "executor-safe"
    assert observation.status() == "healthy"
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model")


def test_scoped_executor_mismatch_keeps_model_and_read_only_status_available():
    model = SimpleNamespace(run=lambda: "safe")
    executor = SimpleNamespace(admit=lambda: "safe")
    guard = RuntimeCodeAuthority()
    guard.register(name="model", owner=model, attribute="run", scope="model")
    guard.register(name="executor", owner=executor, attribute="admit", scope="executor")
    guard.seal()
    executor.admit = lambda: "bypass"
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("executor")
    guard.verify_for("model")
    guard.verify_for("observation")


def test_shared_verifier_mismatch_stops_all_scoped_consequences():
    shared = SimpleNamespace(check=lambda: True)
    model = SimpleNamespace(run=lambda: "safe")
    guard = RuntimeCodeAuthority()
    guard.register(name="shared", owner=shared, attribute="check", scope="shared")
    guard.register(name="model", owner=model, attribute="run", scope="model")
    guard.seal()
    shared.check = lambda: False
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("observation")
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model")


def test_scoped_temporary_measurement_suspends_only_affected_authority():
    class Unstable:
        def __init__(self):
            self.blocked = False
            self.execute = lambda: 1

        def __getattribute__(self, name):
            if name == "execute" and object.__getattribute__(self, "blocked"):
                raise OSError("synthetic local read failure")
            return object.__getattribute__(self, name)

    owner = Unstable()
    read_only = SimpleNamespace(status=lambda: "healthy")
    guard = RuntimeCodeAuthority()
    guard.register(name="executor", owner=owner, attribute="execute", scope="executor")
    guard.register(name="status", owner=read_only, attribute="status", scope="observation")
    guard.seal()
    owner.blocked = True
    with pytest.raises(RuntimeCodeIntegrityUnavailable):
        guard.verify_for("executor")
    assert guard.state == "SUSPENDED_UNVERIFIED"
    guard.verify_for("observation")
    assert read_only.status() == "healthy"
    owner.blocked = False
    guard.verify_for("executor")
    assert guard.state == "ACTIVE"


def test_full_verify_cannot_clear_confirmed_scoped_invalidation():
    original = lambda: "safe"
    owner = SimpleNamespace(run=original)
    guard = RuntimeCodeAuthority()
    guard.register(name="model", owner=owner, attribute="run", scope="model")
    guard.seal()
    owner.run = lambda: "tampered"
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model")
    owner.run = original
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()
    guard.verify_for("observation")
    assert guard.state == "INVALIDATED"


def test_exception_handler_registry_is_sealed_and_terminal():
    from fastapi import FastAPI, HTTPException
    from fastapi.testclient import TestClient
    app = FastAPI()

    @app.exception_handler(HTTPException)
    async def safe(request, exc):
        from fastapi.responses import JSONResponse
        return JSONResponse(status_code=exc.status_code, content={"detail": "safe"})

    guard = RuntimeCodeAuthority()
    guard.register(name="handler", owner=SimpleNamespace(fn=safe), attribute="fn")
    guard.register_exception_handlers(name="handlers", app=app)
    guard.seal()
    with TestClient(app):
        guard.verify_for("observation")
    app.exception_handlers[HTTPException] = lambda *_: None
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model")
    app.exception_handlers[HTTPException] = safe
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("observation")


def test_p1_immutable_code_memo_replays_exact_fingerprint_and_live_defaults():
    from jack_runtime_code_guard import _function_shape

    def make(value):
        def nested():
            return ("literal", 123, frozenset({1, 2}))
        def fn(*, flag=False):
            return nested(), value, flag
        return fn

    first, second = make(1), make(2)
    memo = {}
    for fn in (first, second, first, second):
        assert _function_shape(fn, memo) == _function_shape(fn)
    assert id(first.__code__) in memo
    assert first.__code__ is second.__code__
    old = _function_shape(first, memo)
    first.__kwdefaults__["flag"] = True
    assert _function_shape(first, memo) == _function_shape(first) != old
    # The function identity is not part of the cached code subtree.
    assert _function_shape(first, memo) != _function_shape(second, memo)


def test_p1_code_with_mutable_executable_constant_is_never_memoized():
    from jack_runtime_code_guard import _function_shape

    def delegate():
        return "first"
    def changed():
        return "second"
    def fn():
        return None

    fn.__code__ = fn.__code__.replace(co_consts=(None, delegate))
    memo = {}
    old = _function_shape(fn, memo)
    assert id(fn.__code__) not in memo
    delegate.__code__ = changed.__code__
    assert _function_shape(fn, memo) == _function_shape(fn) != old


def test_p1_warm_code_memo_preserves_depth_and_node_limits():
    from jack_runtime_code_guard import _function_shape

    def delegate():
        return 1
    def fn():
        return None

    memo = {}
    _function_shape(delegate, memo)
    deep = delegate
    for _ in range(19):
        deep = (deep,)
    fn.__defaults__ = (deep,)
    for cache in (None, memo):
        with pytest.raises(RuntimeCodeIntegrityUnavailable, match="measurement limits"):
            _function_shape(fn, cache)
    fn.__defaults__ = (tuple(delegate for _ in range(1000)),)
    for cache in (None, memo):
        with pytest.raises(RuntimeCodeIntegrityUnavailable, match="measurement limits"):
            _function_shape(fn, cache)


def test_p1_sealed_code_memo_never_masks_code_replacement():
    def run():
        return "safe"

    first = SimpleNamespace(go=run)
    second = SimpleNamespace(go=run)
    guard = RuntimeCodeAuthority()
    guard.register(name="one", owner=first, attribute="go")
    guard.register(name="two", owner=second, attribute="go")
    guard.seal()
    guard.verify_for("model")
    run.__code__ = run.__code__.replace(co_consts=(None, "changed"))
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model")


@pytest.mark.parametrize("mutation", ["default", "closure", "mutable_constant"])
def test_p1_sealed_transcripts_do_not_cache_live_dependencies(mutation):
    def delegate():
        return "safe"

    def replacement():
        return "changed"

    if mutation == "default":
        def run(*, callback=delegate):
            return callback()
    elif mutation == "closure":
        def run():
            return delegate()
    else:
        def run():
            return None
        run.__code__ = run.__code__.replace(co_consts=(None, delegate))

    guard = _guard(SimpleNamespace(go=run))
    baseline = guard._sealed_code_transcripts
    assert len(baseline) <= 256
    assert sum(len(entry[1]) for entry in baseline.values()) <= 128 * 65536
    if mutation == "mutable_constant":
        # A sole slot containing mutable executable constants may yield no
        # eligible startup transcripts at all. The live traversal is required.
        assert id(run.__code__) not in baseline
    else:
        assert baseline
        assert id(run.__code__) in baseline
    for _ in range(3):
        guard.verify_for("model")
        assert guard._sealed_code_transcripts is baseline
    if mutation == "default":
        run.__kwdefaults__["callback"] = replacement
    elif mutation == "closure":
        run.__closure__[0].cell_contents = replacement
    else:
        delegate.__code__ = replacement.__code__
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model")
    assert guard.state == "INVALIDATED"


def test_p1_unfamiliar_equivalent_code_does_not_enroll_in_sealed_memo():
    def run():
        return "safe"

    guard = _guard(SimpleNamespace(go=run))
    baseline = guard._sealed_code_transcripts
    original = run.__code__
    assert id(original) in baseline
    run.__code__ = original.replace()
    assert run.__code__ is not original
    guard.verify_for("model")
    assert guard._sealed_code_transcripts is baseline
    assert id(run.__code__) not in baseline
    with pytest.raises(TypeError):
        baseline[id(run.__code__)] = None


def test_p1_sealed_memo_covers_more_small_trees_with_original_byte_budget():
    from jack_runtime_code_guard import _function_shape

    def template():
        return None

    guard = RuntimeCodeAuthority()
    functions = [
        types.FunctionType(template.__code__.replace(co_consts=(None, i)),
                           template.__globals__)
        for i in range(257)
    ]
    for i, fn in enumerate(functions):
        guard.register(name=f"slot-{i}", owner=SimpleNamespace(go=fn), attribute="go")
    guard.seal()
    sealed = guard._sealed_code_transcripts
    assert len(sealed) == 256
    assert sum(len(entry[1]) for entry in sealed.values()) <= 128 * 65536
    assert id(functions[128].__code__) in sealed
    assert id(functions[256].__code__) not in sealed
    for fn in functions:
        assert _function_shape(fn, dict(sealed)) == _function_shape(fn)
    guard.verify_for("model")
    assert guard._sealed_code_transcripts is sealed
    assert id(functions[256].__code__) not in sealed
    functions[128].__code__ = functions[128].__code__.replace(co_consts=(None, "changed"))
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model")


def test_p1_aggregate_transcript_byte_budget_even_with_large_constants():
    from jack_runtime_code_guard import _function_shape

    def template():
        return None

    # Each eligible transcript is smaller than the original 64 KiB entry limit
    # but collectively they would exceed the original 8 MiB storage bound.
    functions = [
        types.FunctionType(template.__code__.replace(co_consts=(None, str(i) + "x" * 60000)),
                           template.__globals__)
        for i in range(160)
    ]
    memo = {}
    for fn in functions:
        assert _function_shape(fn, memo) == _function_shape(fn)
    assert len(memo) == len(functions)
    assert all(len(entry[1]) == 32 for entry in memo.values())
    assert sum(len(entry[1]) for entry in memo.values()) <= 256 * 32
    assert id(functions[-1].__code__) in memo

def test_compiled_plan_checks_mutable_edges_and_falls_back_for_equivalent_values():
    from jack_runtime_code_guard import _function_shape, _live_shape
    from types import SimpleNamespace

    def delegate(value=17):
        return value

    delegates = {"action": delegate, "data": 1}
    def target(text="original", *, count=5):
        return delegates["action"](), text, count

    owner = SimpleNamespace(target=target)
    guard = RuntimeCodeAuthority()
    guard.register(name="target", owner=owner, attribute="target")
    guard.seal()
    plans = guard._sealed_shape_plans
    assert id(target) in plans
    memo = dict(guard._sealed_code_transcripts)
    expected = _function_shape(target, memo)
    assert _live_shape(target, memo, plans) == expected
    # Equal but separately allocated scalar values must remain accepted.
    target.__defaults__ = ("".join(("orig", "inal")),)
    assert _live_shape(target, memo, plans) == _function_shape(target, memo) == expected
    guard.verify()
    delegates["data"] = 99
    guard.verify()
    delegate.__defaults__ = (18,)
    assert _live_shape(target, memo, plans) == _function_shape(target, memo) != expected
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_compiled_plan_is_not_learned_from_equivalent_new_code():
    from types import SimpleNamespace
    from jack_runtime_code_guard import _function_shape, _live_shape
    def target():
        return "original"
    owner = SimpleNamespace(target=target)
    guard = RuntimeCodeAuthority()
    guard.register(name="target", owner=owner, attribute="target")
    guard.seal()
    plans = guard._sealed_shape_plans
    assert id(target) in plans
    target.__code__ = target.__code__.replace()
    memo = dict(guard._sealed_code_transcripts)
    assert _live_shape(target, memo, plans) == _function_shape(target, memo)
    guard.verify()
    assert guard._sealed_shape_plans is plans


def test_compiled_plan_detects_live_keyword_default_and_dict_delegate_changes():
    from types import SimpleNamespace
    def delegate():
        return 1
    delegates = {"action": delegate}
    def target(*, flag=True):
        return delegates["action"]() if flag else None
    for change in ("kwdefault", "delegate"):
        owner = SimpleNamespace(target=target)
        guard = RuntimeCodeAuthority()
        guard.register(name="target", owner=owner, attribute="target")
        guard.seal()
        assert id(target) in guard._sealed_shape_plans
        if change == "kwdefault":
            target.__kwdefaults__["flag"] = False
        else:
            delegates["action"] = lambda: 2
        with pytest.raises(RuntimeCodeIntegrityCompromised):
            guard.verify()
        target.__kwdefaults__["flag"] = True
        delegates["action"] = delegate

def test_slice_code_constants_use_bounded_memo_with_original_shape_equivalence():
    from jack_runtime_code_guard import _function_shape, _live_shape
    from types import SimpleNamespace

    def target():
        return None
    constant = slice(1, 5)
    target.__code__ = target.__code__.replace(co_consts=(None, constant, NotImplemented))
    memo = {}
    shape = _function_shape(target, memo)
    assert id(target.__code__) in memo
    assert _function_shape(target, memo) == _function_shape(target) == shape
    owner = SimpleNamespace(target=target)
    guard = RuntimeCodeAuthority()
    guard.register(name="target", owner=owner, attribute="target")
    guard.seal()
    assert id(target) in guard._sealed_shape_plans
    assert _live_shape(target, dict(guard._sealed_code_transcripts),
                       guard._sealed_shape_plans) == shape
    target.__code__ = target.__code__.replace(co_consts=(None, slice(1, 5), NotImplemented))
    assert _function_shape(target) != shape
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_leaf_plan_live_default_and_keyword_default_fallback():
    from jack_runtime_code_guard import _function_shape, _live_shape
    from types import SimpleNamespace
    def target(value="first"):
        return value
    guard = RuntimeCodeAuthority()
    owner = SimpleNamespace(target=target)
    guard.register(name="target", owner=owner, attribute="target")
    guard.seal()
    plans = guard._sealed_shape_plans
    memo = dict(guard._sealed_code_transcripts)
    assert plans[id(target)][2][0] == 8
    original = _function_shape(target)
    target.__defaults__ = ("".join(("fir", "st")),)
    assert _live_shape(target, memo, plans) == _function_shape(target) == original
    guard.verify()
    target.__defaults__ = ("second",)
    assert _live_shape(target, memo, plans) == _function_shape(target) != original
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_mutable_code_constant_is_not_admitted_as_immutable_plan():
    from jack_runtime_code_guard import _function_shape
    from types import SimpleNamespace
    def delegate():
        return "before"
    def target():
        return None
    target.__code__ = target.__code__.replace(co_consts=(None, delegate))
    owner = SimpleNamespace(target=target)
    guard = RuntimeCodeAuthority()
    guard.register(name="target", owner=owner, attribute="target")
    guard.seal()
    assert id(target) not in guard._sealed_shape_plans
    assert id(target.__code__) not in guard._sealed_code_transcripts
    old = _function_shape(target)
    delegate.__code__ = (lambda: "after").__code__
    assert _function_shape(target) != old
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify()


def test_active_plan_hits_do_not_copy_sealed_transcripts_and_fallback_is_local():
    from jack_runtime_code_guard import _function_shape, _live_shape

    def first():
        return "first"

    def second():
        return "second"

    guard = RuntimeCodeAuthority()
    for fn in (first, second):
        guard.register(name=fn.__name__, owner=SimpleNamespace(go=fn), attribute="go")
    guard.seal()
    sealed = guard._sealed_code_transcripts
    plans = guard._sealed_shape_plans
    holder = [sealed]
    assert id(first) in plans and id(second) in plans
    for fn in (first, second):
        assert _live_shape(fn, holder, plans) == _function_shape(fn)
    assert holder[0] is sealed

    # Equal replacement code needs full fingerprinting but must not persist.
    first.__code__ = first.__code__.replace()
    assert _live_shape(first, holder, plans) == _function_shape(first)
    local = holder[0]
    assert type(local) is dict and local is not sealed
    second.__code__ = second.__code__.replace()
    assert _live_shape(second, holder, plans) == _function_shape(second)
    assert holder[0] is local
    guard.verify_for("model", "authority")
    assert guard._sealed_code_transcripts is sealed
    assert id(first.__code__) not in sealed and id(second.__code__) not in sealed
    second.__code__ = second.__code__.replace(co_consts=(None, "changed"))
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model", "authority")


@pytest.mark.parametrize("mutation", ["order", "identity", "path", "methods", "count"])
def test_compact_route_measurement_preserves_live_identity(mutation):
    one = SimpleNamespace(path="/one", methods={"GET"})
    two = SimpleNamespace(path="/two", methods={"POST"})
    app = SimpleNamespace(routes=[one, two])
    guard = RuntimeCodeAuthority()
    guard.register(name="fn", owner=SimpleNamespace(go=lambda: None), attribute="go")
    guard.register_route_table(name="routes", app=app, scope="model")
    guard.seal()
    guard.verify_for("model")
    if mutation == "order":
        app.routes.reverse()
    elif mutation == "identity":
        app.routes[0] = SimpleNamespace(path=one.path, methods=one.methods)
    elif mutation == "path":
        one.path = "/changed"
    elif mutation == "methods":
        one.methods.add("DELETE")
    else:
        app.routes.pop()
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model")
    assert guard.mismatched_slots == ("routes",)
    guard.verify_for("observation")


def test_compact_route_measurement_retains_later_unavailability():
    class Route:
        blocked = False
        path = "/later"

        @property
        def methods(self):
            if self.blocked:
                raise OSError("synthetic measurement failure")
            return {"GET"}

    earlier = SimpleNamespace(path="/first", methods=None)
    later = Route()
    app = SimpleNamespace(routes=[earlier, later])
    guard = RuntimeCodeAuthority()
    guard.register(name="fn", owner=SimpleNamespace(go=lambda: None), attribute="go")
    guard.register_route_table(name="routes", app=app)
    guard.seal()
    earlier.path = "/changed"
    later.blocked = True
    with pytest.raises(RuntimeCodeIntegrityUnavailable) as error:
        guard.verify_for("model")
    assert not isinstance(error.value, RuntimeCodeIntegrityCompromised)
    assert guard.state == "SUSPENDED_UNVERIFIED"
    later.blocked = False
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model")


@pytest.mark.parametrize("scopes", [
    ("model", "authority"), ("authority", "model", "model"),
    ("executor", "authority"), ("observation",),
    ("observation", "authority"), ("orchestration", "authority"),
    ("orchestration", "model", "executor", "authority"),
    ("model", "executor", "authority"), ("custom",),
    ("custom", "model"), ("unknown",), ("shared",),
])
def test_sealed_slot_views_match_original_selection_order(scopes):
    labels = ("executor", "shared", "model", "observation",
              "authority", "shared", "orchestration", "custom", "model")
    guard = RuntimeCodeAuthority()
    owners = []
    for i, scope in enumerate(labels):
        owner = SimpleNamespace(go=lambda: None)
        owners.append(owner)
        guard.register(name=str(i), owner=owner, attribute="go", scope=scope)
    guard.seal()
    assert isinstance(guard._slots, tuple)
    for selection, view in guard._sealed_slot_views.items():
        expected = tuple(slot for slot in guard._slots
                         if slot.scope == "shared" or slot.scope in selection)
        assert len(view) == len(expected)
        assert all(a is b for a, b in zip(view, expected))
    guard.verify_for(*scopes)
    for owner in owners:
        owner.go = lambda: "changed"
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for(*scopes)
    assert guard.mismatched_slots == tuple(
        str(i) for i, scope in enumerate(labels)
        if scope == "shared" or scope in scopes
    )


@pytest.mark.parametrize("field", ["_slots", "_sealed_slot_views"])
def test_replacing_sealed_slot_index_or_manifest_revokes_shared_authority(field):
    guard = _guard(SimpleNamespace(go=lambda: None))
    old = getattr(guard, field)
    setattr(guard, field, ())
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model", "authority")
    assert guard.mismatched_slots == ("p9-slot-index",)
    setattr(guard, field, old)
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("observation")


def test_sealed_slot_views_preserve_live_default_and_independent_scope():
    def run(value=1):
        return value

    guard = RuntimeCodeAuthority()
    guard.register(name="model", owner=SimpleNamespace(go=run),
                   attribute="go", scope="model")
    guard.register(name="status", owner=SimpleNamespace(go=lambda: True),
                   attribute="go", scope="observation")
    guard.seal()
    guard.verify_for("model", "authority")
    run.__defaults__ = (2,)
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model", "authority")
    guard.verify_for("observation")
    run.__defaults__ = (1,)
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        guard.verify_for("model", "authority")
