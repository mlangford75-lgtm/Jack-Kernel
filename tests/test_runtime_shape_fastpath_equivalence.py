"""Differential tests for the runtime executable shape-plan fast path.

A plan match is a proof of equality to a registered shape, not a new
baseline. A rejected plan must retain the original fingerprint semantics.
"""
from types import MethodType

import pytest

from jack_runtime_code_guard import (
    RuntimeCodeAuthority,
    RuntimeCodeIntegrityCompromised,
    _compile_shape_plan,
    _function_shape,
    _live_shape,
    _matches_shape_plan,
    _resolve,
)


def _seal_plan(fn):
    memo = {}
    shape = _function_shape(fn, memo)
    plan = _compile_shape_plan(fn, memo)
    assert plan is not None
    assert _matches_shape_plan(fn, plan)
    return memo, shape, plan, {id(fn): (fn, shape, plan)}


def _check(fn, sealed, *, equal, match=None):
    memo, shape, plan, plans = sealed
    measured = _function_shape(fn, dict(memo))
    assert (measured == shape) is equal
    assert _live_shape(fn, dict(memo), plans) == measured
    if match is not None:
        assert _matches_shape_plan(fn, plan) is match


@pytest.mark.parametrize("mutation,equal", [
    ("same_defaults", True),
    ("changed_defaults", False),
    ("same_code", True),
    ("changed_code", False),
    ("kwdefaults", False),
])
def test_leaf_changes_use_original_measurement(mutation, equal):
    def leaf(x=17):
        return x + 1

    def different(x=17):
        return x + 2

    sealed = _seal_plan(leaf)
    _check(leaf, sealed, equal=True, match=True)
    if mutation == "same_defaults":
        leaf.__defaults__ = tuple([17])
    elif mutation == "changed_defaults":
        leaf.__defaults__ = (18,)
    elif mutation == "same_code":
        leaf.__code__ = leaf.__code__.replace()
    elif mutation == "changed_code":
        leaf.__code__ = different.__code__
    elif mutation == "kwdefaults":
        leaf.__kwdefaults__ = {}
    _check(leaf, sealed, equal=equal, match=False)


@pytest.mark.parametrize("mutation,equal,match", [
    ("reorder", True, True),
    ("ordinary_state", True, True),
    ("changed_delegate", False, False),
    ("added_delegate", False, False),
    ("removed_delegate", False, False),
    ("renamed_delegate", False, False),
    ("non_string_key", True, False),
])
def test_delegate_dictionary_is_remeasured_live(mutation, equal, match):
    def a():
        return 1

    def b():
        return 2

    state = {"a": a, "b": b, "ordinary": 0}

    def root():
        return state["a"]()

    sealed = _seal_plan(root)
    if mutation == "reorder":
        state["a"] = state.pop("a")
    elif mutation == "ordinary_state":
        state["ordinary"] = 999
    elif mutation == "changed_delegate":
        state["a"] = b
    elif mutation == "added_delegate":
        state["extra"] = a
    elif mutation == "removed_delegate":
        del state["a"]
    elif mutation == "renamed_delegate":
        state["new"] = state.pop("a")
    elif mutation == "non_string_key":
        state[123] = a
    _check(root, sealed, equal=equal, match=match)


@pytest.mark.parametrize("mutation,equal,match", [
    ("reorder", True, True),
    ("changed_scalar", False, False),
    ("added_key", False, False),
    ("removed_key", False, False),
    ("equivalent_tuple", True, True),
    ("replaced_mapping", False, False),
])
def test_keyword_defaults_and_tuple_edges_remain_live(mutation, equal, match):
    def root(*, a=1, b=(2, 3)):
        return a + b[0]

    sealed = _seal_plan(root)
    values = root.__kwdefaults__
    if mutation == "reorder":
        values["a"] = values.pop("a")
    elif mutation == "changed_scalar":
        values["a"] = 2
    elif mutation == "added_key":
        values["c"] = 3
    elif mutation == "removed_key":
        del values["a"]
    elif mutation == "equivalent_tuple":
        values["b"] = tuple([2, 3])
    elif mutation == "replaced_mapping":
        root.__kwdefaults__ = dict(values)
    _check(root, sealed, equal=equal, match=match)


def test_closure_edges_are_observed_on_every_sweep():
    value = 17

    def root():
        return value

    sealed = _seal_plan(root)
    cell = root.__closure__[0]
    cell.cell_contents = 18
    _check(root, sealed, equal=False, match=False)
    cell.cell_contents = 17
    _check(root, sealed, equal=True, match=True)
    del cell.cell_contents
    _check(root, sealed, equal=False, match=False)


def test_effective_method_receiver_is_not_cached():
    class Holder:
        def action(self):
            return 1

    holder, replacement = Holder(), Holder()
    authority = RuntimeCodeAuthority()
    authority.register(name="action", owner=holder, attribute="action", scope="model")
    authority.seal()
    authority.verify_for("model")
    holder.action = MethodType(Holder.action, replacement)
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        authority.verify_for("model")
    assert authority.mismatched_slots == ("action",)
    del holder.action
    with pytest.raises(RuntimeCodeIntegrityCompromised):
        authority.verify_for("model")


def test_resolution_preserves_nonexact_method_dispatch():
    class Holder:
        def action(self):
            return 1

    receiver = Holder()

    class MethodProxy:
        @property
        def __class__(self):
            return MethodType

        __self__ = receiver
        __func__ = staticmethod(Holder.action)

    class Owner:
        ordinary = staticmethod(Holder.action)
        proxy = MethodProxy()

    resolved_receiver, fn, shape = _resolve(Owner, "ordinary")
    assert resolved_receiver is None and fn is Holder.action
    assert shape == _function_shape(Holder.action)
    assert isinstance(Owner.proxy, MethodType)
    resolved_receiver, fn, shape = _resolve(Owner, "proxy")
    assert resolved_receiver is receiver and fn is Holder.action
    assert shape == _function_shape(Holder.action)
