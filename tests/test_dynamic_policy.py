import pytest
from jack_dynamic_reasoning import (
    Budget, InferenceLedger, stage_budget, adaptive_reasoning, receiving_capacity,
    admission_message, MAX_OUTPUT, MAX_CONTEXT, COMPACTION_REQUIRED,
)

@pytest.mark.parametrize('x', [4092, 32000, 64000, 128000, 256000, 1000000])
@pytest.mark.parametrize('role', ['native', 'architect', 'agentic_execute',
    'inspector_execute', 'coder_execute', 'debug_report', 'one_shot_intermediate'])
def test_standard_budget_scales_without_absolute_cap(x, role):
    b = stage_budget(x, role)
    assert b.reasoning == x and b.combined == 150*x//100
    assert b.adaptive == (role in {'agentic_execute', 'inspector_execute', 'coder_execute'})
    off = stage_budget(x, role, thinking=False)
    assert off.reasoning == 0 and off.combined == b.combined and not off.adaptive

@pytest.mark.parametrize('role', ['memory', 'deterministic_memory', 'debug_intake', 'retired'])
def test_unchanged_roles(role):
    assert stage_budget(64000, role) is None

@pytest.mark.parametrize('x', [4092, 64000, 256000, 1000000])
def test_debugger_and_one_shot(x):
    b = stage_budget(x, 'debug_investigation')
    assert (b.reasoning, b.combined) == (115*x//100, 165*x//100)
    final = stage_budget(x, 'one_shot_final')
    assert (final.reasoning, final.final_answer, final.combined) == (x, 190*x//100, x+190*x//100)

@pytest.mark.parametrize('t, expected', [(50000,50000),(60000,60000),(36000,36000),(24000,36000),(0,36000),(100000,64000)])
def test_adaptive_floor(t, expected):
    assert adaptive_reasoning(64000,36000,t) == expected

def test_adaptive_already_consumed_and_accumulated():
    assert adaptive_reasoning(40000,12000,receiving_capacity(64000,45000)) == 19000
    with pytest.raises(ValueError):
        adaptive_reasoning(1000,2000,5000)

@pytest.mark.parametrize('p,q,expected', [(64000,None,None),(79000,17000,COMPACTION_REQUIRED),
    (79000,65000,MAX_CONTEXT),(64001,64000,COMPACTION_REQUIRED)])
def test_message(p,q,expected):
    assert admission_message(64000,p,q) == expected

def test_unknown_not_estimated():
    with pytest.raises(ValueError):
        admission_message(64000,79000)
    with pytest.raises(ValueError):
        stage_budget(64000,'invented')
    with pytest.raises(ValueError):
        stage_budget(True,'native')

def test_exact_ledger_idempotent_retry_and_new_operation():
    b = stage_budget(20,'native')
    m = InferenceLedger(b)
    m.observe_exact(reasoning=10,nonreasoning=5)
    m.observe_exact(reasoning=10,nonreasoning=5)
    assert m.remaining_combined() == 15
    with pytest.raises(ValueError):
        m.observe_exact(reasoning=0,nonreasoning=0)
    fresh = InferenceLedger(b)
    assert fresh.remaining_combined() == 30
    m.observe_exact(reasoning=20,nonreasoning=5)
    assert m.remaining_reasoning() == 0
    assert m.terminal_message(natural_completion=False,budget_prevented_completion=False) is None
    assert m.terminal_message(natural_completion=True,budget_prevented_completion=True) is None
    assert m.terminal_message(natural_completion=False,budget_prevented_completion=True) == MAX_OUTPUT

def test_final_answer_budget_is_independent():
    intermediate = InferenceLedger(stage_budget(64000,'one_shot_intermediate'))
    intermediate.observe_exact(reasoning=50000,nonreasoning=40000)
    final = InferenceLedger(stage_budget(64000,'one_shot_final'))
    final.observe_exact(reasoning=64000,nonreasoning=1000,final_answer=1000)
    assert final.remaining_final_answer() == 120600
    final.observe_exact(reasoning=64000,nonreasoning=121600,final_answer=121600)
    assert final.remaining_combined() == final.remaining_final_answer() == 0
    with pytest.raises(ValueError):
        intermediate.observe_exact(reasoning=50000,nonreasoning=40000,final_answer=1)

from jack_dynamic_reasoning import AttemptAccounting, request_extension_limit


def test_attempt_usage_retries_and_idempotence():
    m = AttemptAccounting()
    m.begin()
    assert m.remaining_combined(30) == 30
    usage = {'completion_tokens': 11, 'completion_tokens_details': {'reasoning_tokens': 7}}
    m.reconcile(usage)
    m.reconcile(usage)
    assert m.remaining_combined(30) == 19
    assert m.remaining_reasoning(20) == 13
    m.begin()
    m.reconcile({'completion_tokens': 10, 'completion_tokens_details': {'reasoning_tokens': 4}})
    assert m.remaining_combined(30) == 9
    assert m.remaining_reasoning(20) == 9
    assert AttemptAccounting().remaining_combined(30) == 30


def test_unmetered_retry_does_not_receive_new_extension():
    m = AttemptAccounting()
    m.begin()
    m.begin()
    assert m.remaining_combined(30) is None
    m.reconcile({'completion_tokens': 5, 'completion_tokens_details': {'reasoning_tokens': 1}})
    assert m.remaining_combined(30) is None
    assert m.remaining_reasoning(20) is None


def test_missing_reasoning_split_does_not_invent_reasoning_count():
    m = AttemptAccounting()
    m.begin()
    m.reconcile({'completion_tokens': 5})
    assert m.remaining_combined(30) == 25
    assert m.remaining_reasoning(20) is None


@pytest.mark.parametrize('remaining,x,logical,expected', [
    (96000,64000,0,96000), (96000,64000,176000,96000),
    (96000,64000,128000,64000), (96000,64000,80000,None),
    (None,64000,0,None), (0,64000,0,0),
])
def test_logical_reservation_protects_conventional_generation(remaining,x,logical,expected):
    assert request_extension_limit(remaining,x,logical) == expected
