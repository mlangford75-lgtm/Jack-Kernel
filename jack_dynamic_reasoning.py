"""Exact-token policy for Dynamic Reasoning and Synthetic Tokens.

Pure policy only: no backend probes, prompt mutation, security authority, or
inference scheduling. Callers must authenticate operation and stage identities,
measure rendered requests with the selected backend's accounting, and qualify
rolling and stream boundaries before activating any extended allowance.
"""
from dataclasses import dataclass
from typing import Optional

MAX_OUTPUT = "Jack Kernel Message: Max Output Tokens"
COMPACTION_REQUIRED = "Jack Kernel Message: Compaction Required"
MAX_CONTEXT = "Jack Kernel Message: Max Context Tokens"
TASK_COMPLETE = "Jack Kernel Message: Task is complete. Memory is erased. Please provide a new task."


def _count(value: int, name: str) -> int:
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative exact token count")
    return value


@dataclass(frozen=True)
class Budget:
    reasoning: int
    combined: int
    final_answer: Optional[int] = None
    adaptive: bool = False


def stage_budget(context: int, stage: str, *, thinking: bool = True) -> Optional[Budget]:
    """Return nominal extended allowances, or None for unchanged operations.

    These are architecture policy roles, not caller-selectable wire values.
    The kernel must map authenticated internal stage dispatch to these roles.
    One-shot final is allowed only after reliable terminal-channel recognition.
    """
    x = _count(context, "context")
    if not x:
        raise ValueError("context must be the positive loaded context")
    if type(thinking) is not bool:
        raise ValueError("thinking must be boolean")
    if stage in {"memory", "deterministic_memory", "debug_intake", "retired"}:
        return None
    if stage == "debug_investigation":
        return Budget(x * 115 // 100 if thinking else 0, x * 165 // 100)
    if stage == "one_shot_final":
        r = x if thinking else 0
        a = x * 190 // 100
        return Budget(r, r + a, final_answer=a)
    if stage in {"native", "architect", "agentic_execute", "inspector_execute",
                 "coder_execute", "debug_report", "one_shot_intermediate"}:
        return Budget(x if thinking else 0, x * 150 // 100,
                      adaptive=thinking and stage in {"agentic_execute", "inspector_execute", "coder_execute"})
    raise ValueError(f"Unknown dynamic reasoning stage: {stage}")


def adaptive_reasoning(nominal_remaining: int, conventional_remaining: int,
                       transferable_remaining: int) -> int:
    """All arguments are remaining exact-token allowances, not totals.

    Transfer capacity includes previously accumulated reasoning and real
    serialization/admission overhead. Unknown capacity is not a guessed count:
    callers must use conventional allowance until they can measure it.
    """
    r = _count(nominal_remaining, "nominal remaining")
    b = _count(conventional_remaining, "conventional remaining")
    t = _count(transferable_remaining, "transferable remaining")
    if b > r:
        raise ValueError("nominal budget would reduce conventional reasoning")
    return min(r, max(b, t))


def receiving_capacity(context: int, rendered_input: int) -> int:
    """Input count includes the required backend admission overhead."""
    return max(0, _count(context, "context") - _count(rendered_input, "rendered input"))


def admission_message(context: int, rendered_input: int,
                      without_retained_output: Optional[int] = None) -> Optional[str]:
    """Classify actual overflow; never alter the request or infer from bytes.

    On overflow, a second exact diagnostic rendering is required. Exclude only
    eligible retained output, keeping all other input and admission overhead.
    """
    x = _count(context, "context")
    p = _count(rendered_input, "rendered input")
    if p <= x:
        return None
    if without_retained_output is None:
        raise ValueError("overflow requires exact output-excluded measurement")
    q = _count(without_retained_output, "output-excluded input")
    return COMPACTION_REQUIRED if q <= x else MAX_CONTEXT


@dataclass
class InferenceLedger:
    """One authenticated logical operation; exact cumulative counts only.

    Retry or replay retains this object; a legitimate new inference receives
    another object. The lifecycle owner, not the model, authenticates that
    transition. Repeated usage snapshots replace, rather than add, counts.
    Byte estimates are never accepted as authoritative token evidence.
    """
    budget: Budget
    reasoning: int = 0
    nonreasoning: int = 0
    final_answer: int = 0

    def observe_exact(self, *, reasoning: int, nonreasoning: int,
                      final_answer: int = 0) -> None:
        r = _count(reasoning, "reasoning")
        o = _count(nonreasoning, "nonreasoning")
        a = _count(final_answer, "final answer")
        if a > o or (a and self.budget.final_answer is None):
            raise ValueError("invalid final-answer classification")
        if r < self.reasoning or o < self.nonreasoning or a < self.final_answer:
            raise ValueError("exact cumulative counters must not move backwards")
        self.reasoning, self.nonreasoning, self.final_answer = r, o, a

    def remaining_reasoning(self) -> int:
        return max(0, self.budget.reasoning - self.reasoning)

    def remaining_combined(self) -> int:
        return max(0, self.budget.combined - self.reasoning - self.nonreasoning)

    def remaining_final_answer(self) -> Optional[int]:
        a = self.budget.final_answer
        return None if a is None else max(0, a - self.final_answer)

    def terminal_message(self, *, natural_completion: bool,
                         budget_prevented_completion: bool) -> Optional[str]:
        """A reasoning limit alone does not imply task failure."""
        return MAX_OUTPUT if budget_prevented_completion and not natural_completion else None


@dataclass
class AttemptAccounting:
    """Usage within a logical inference, including retries of that inference.

    Bytes are diagnostic only. An attempted request with missing usage prevents
    a reliable remaining extended allowance on retry; it never creates a new
    allowance or a fabricated exhaustion event.
    """
    completion: int = 0
    reasoning: int = 0
    total_known: bool = True
    reasoning_known: bool = True
    started: bool = False
    reconciled: bool = False
    _prior_completion: int = 0
    _prior_reasoning: int = 0

    def begin(self) -> None:
        if self.started and not self.reconciled:
            self.total_known = self.reasoning_known = False
        self.started = True
        self.reconciled = False
        self._prior_completion = self.completion
        self._prior_reasoning = self.reasoning

    def reconcile(self, usage) -> None:
        if not self.started:
            return
        count = usage.get('completion_tokens') if isinstance(usage, dict) else None
        if type(count) is not int or count < 0:
            self.total_known = self.reasoning_known = False
            return
        details = usage.get('completion_tokens_details')
        reasoning = details.get('reasoning_tokens') if isinstance(details, dict) else None
        self.completion = self._prior_completion + count
        if type(reasoning) is int and 0 <= reasoning <= count:
            self.reasoning = self._prior_reasoning + reasoning
        else:
            self.reasoning_known = False
        self.reconciled = True

    def remaining_combined(self, limit: Optional[int]) -> Optional[int]:
        return max(0, limit - self.completion) if limit is not None and self.total_known else None

    def remaining_reasoning(self, limit: Optional[int]) -> Optional[int]:
        return max(0, limit - self.reasoning) if limit is not None and self.reasoning_known else None


def request_extension_limit(remaining: Optional[int], context: int, logical: int = 0) -> Optional[int]:
    """Do not introduce a logical-cap reservation that cuts conventional X.

    Exact rendered prompt admission is a separate backend capability. Until
    available, use the conservative full-X logical reservation only when it
    cannot reduce conventional generation. None means do not add a cap.
    """
    if remaining is None:
        return None
    if logical:
        available = max(0, logical - context)
        if available < context:
            return None
        return min(remaining, available)
    return remaining
