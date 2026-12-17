"""Focused v1.4 admission and retry policy tests.

The nominal stage matrix lives in test_dynamic_reasoning_v14.py. The former
pooled allowances and standalone Native One-Shot final budget are retired.
"""
import pytest
from jack_dynamic_reasoning import (
    AttemptAccounting, IndependentBudget, independent_remaining,
    independent_request_budget, independent_stage_budget, RequestMeasurement,
    protected_adaptive_reasoning, receiving_capacity, admission_message,
    MAX_CONTEXT, COMPACTION_REQUIRED,
)


@pytest.mark.parametrize("p,q,expected", [
    (60799, 17000, None), (60800, 60799, COMPACTION_REQUIRED),
    (61440, 60800, None), (61440, None, None),
    (64000, None, None), (64000, 60000, COMPACTION_REQUIRED),
    (79000, 17000, COMPACTION_REQUIRED),
    (79000, 65000, MAX_CONTEXT), (64001, 64000, COMPACTION_REQUIRED),
])
def test_message(p, q, expected):
    assert admission_message(64000, p, q) == expected


def test_unknown_not_estimated():
    with pytest.raises(ValueError):
        admission_message(64000, 79000)
    with pytest.raises(ValueError):
        independent_stage_budget(64000, "invented")
    with pytest.raises(ValueError):
        independent_stage_budget(True, "native")


def test_adaptive_already_consumed_and_accumulated():
    assert protected_adaptive_reasoning(40000, 12000, receiving_capacity(64000, 45000)) == 19000
    assert protected_adaptive_reasoning(1000, 2000, 5000) is None


def test_attempt_usage_retries_and_idempotence():
    budget = IndependentBudget(20, 30)
    m = AttemptAccounting()
    m.begin()
    assert independent_remaining(m, budget) == (20, 30)
    usage = {"completion_tokens": 11, "completion_tokens_details": {"reasoning_tokens": 7}}
    m.reconcile(usage)
    m.reconcile(usage)
    assert independent_remaining(m, budget) == (13, 26)
    m.begin()
    m.reconcile({"completion_tokens": 10, "completion_tokens_details": {"reasoning_tokens": 4}})
    assert independent_remaining(m, budget) == (9, 20)
    assert independent_remaining(AttemptAccounting(), budget) == (20, 30)


def test_unmetered_retry_does_not_receive_new_extension():
    budget = IndependentBudget(20, 30)
    m = AttemptAccounting()
    m.begin()
    m.begin()
    assert independent_remaining(m, budget) == (None, None)
    m.reconcile({"completion_tokens": 5, "completion_tokens_details": {"reasoning_tokens": 1}})
    assert independent_remaining(m, budget) == (None, None)


def test_missing_reasoning_split_does_not_invent_reasoning_count():
    m = AttemptAccounting()
    m.begin()
    m.reconcile({"completion_tokens": 5})
    assert independent_remaining(m, IndependentBudget(20, 30)) == (None, None)


@pytest.mark.parametrize("second", [(9, 5), (10, 4), (11, 8)])
def test_conflicting_snapshots_cannot_restore_allowance(second):
    m = AttemptAccounting()
    m.begin()
    m.reconcile({"completion_tokens": 10, "completion_tokens_details": {"reasoning_tokens": 5}})
    m.reconcile({"completion_tokens": second[0],
                 "completion_tokens_details": {"reasoning_tokens": second[1]}})
    assert independent_remaining(m, IndependentBudget(20, 30)) == (None, None)


def test_exact_request_budget_protects_conventional_and_does_not_pool():
    budget = IndependentBudget(63360, 70400, True)
    measure = RequestMeasurement(18000, 36000, 42000, 50000)
    args = dict(reasoning_remaining=63360, output_remaining=70400)
    planned = independent_request_budget(budget, measure, **args)
    assert planned == IndependentBudget(50000, 70400, True)
    assert independent_request_budget(budget, measure, logical_limit=138400, **args) == planned
    assert independent_request_budget(budget, measure, logical_limit=138399, **args) is None
    assert independent_request_budget(budget, measure, reasoning_remaining=35000,
                                      output_remaining=70400) is None
    assert independent_request_budget(budget, measure, reasoning_remaining=63360,
                                      output_remaining=41000) is None
    assert independent_request_budget(budget, RequestMeasurement(18000, 36000, 42000), **args) is None
