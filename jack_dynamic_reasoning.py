"""Exact-token policy for Dynamic Reasoning and Synthetic Tokens.

Pure policy only: no backend probes, prompt mutation, security authority, or
inference scheduling. Callers must authenticate operation and stage identities,
measure rendered requests with the selected backend's accounting, and qualify
rolling and stream boundaries before activating any extended allowance.
"""
from dataclasses import asdict, dataclass
import hashlib
import json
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


# v1.4 independent policy. Legacy stage_budget/Budget and combined-only
# runtime callers above remain during migration; they are not evidence of
# v1.4 support. The transport envelope is never an output allowance.
@dataclass(frozen=True)
class IndependentBudget:
    reasoning: int
    output: int
    adaptive: bool = False

    def __post_init__(self):
        _count(self.reasoning, "reasoning")
        _count(self.output, "output")
        if type(self.adaptive) is not bool:
            raise ValueError("adaptive must be boolean")

    @property
    def transport_envelope(self) -> int:
        return self.reasoning + self.output


def independent_stage_budget(context: int, stage: str, *,
                             thinking: bool = True) -> Optional[IndependentBudget]:
    """v1.4 nominal allowances for host-owned stage identities.

    The caller must preserve the existing profile's actual thinking switch,
    validate conventional non-regression and qualify each required control.
    No absolute ceiling, future-turn reservation, or shared output pool.
    """
    x = _count(context, "context")
    if not x:
        raise ValueError("context must be positive")
    if type(thinking) is not bool:
        raise ValueError("thinking must be boolean")
    if stage in {"deterministic_memory", "debug_intake", "retired"}:
        return None
    adaptive = stage in {"agentic_execute", "inspector_execute", "coder_execute"}
    if stage == "architect":
        r, o = 99, 75
    elif stage == "memory":
        r, o = 99, 50
    elif stage == "debug_investigation":
        r, o = 115, 50
    elif stage in {"native", "agentic_execute", "inspector_execute",
                   "coder_execute", "one_shot_execute", "debug_report"}:
        r, o = 99, 110
    else:
        raise ValueError(f"Unknown v1.4 stage: {stage}")
    return IndependentBudget(x * r // 100 if thinking else 0,
                             x * o // 100, adaptive and thinking)


def protected_adaptive_reasoning(nominal_remaining: int,
                                 conventional_remaining: int,
                                 transferable_remaining: Optional[int]) -> Optional[int]:
    """None requests the conventional path, never a fabricated exact cap."""
    r = _count(nominal_remaining, "nominal remaining")
    b = _count(conventional_remaining, "conventional remaining")
    if transferable_remaining is None:
        return None
    t = _count(transferable_remaining, "transferable remaining")
    if b > r:
        return None
    return min(r, max(b, t))


def independent_remaining(accounting: AttemptAccounting,
                          budget: IndependentBudget):
    """Remaining R and O across retries, not a pooled token allowance.

    Missing or ambiguous usage leaves the affected limits unknown. This
    is accounting, not live streaming enforcement.
    """
    r = accounting.remaining_reasoning(budget.reasoning)
    if not accounting.total_known or not accounting.reasoning_known:
        return r, None
    if not 0 <= accounting.reasoning <= accounting.completion:
        return None, None
    return r, max(0, budget.output - (accounting.completion - accounting.reasoning))


@dataclass(frozen=True)
class QualificationIdentity:
    """Exact host-observed identity of the loaded inference configuration.

    Do not populate unknown fields from guessed model names or advertised
    context maxima. Transport changes require separate qualification.
    """
    endpoint: str
    transport: str
    server_build: str
    runtime: str
    model: str
    chat_template: str
    loaded_configuration: str
    context: int

    def __post_init__(self):
        for name in ("endpoint", "transport", "server_build", "runtime",
                     "model", "chat_template", "loaded_configuration"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Missing qualification identity: {name}")
        if not _count(self.context, "context"):
            raise ValueError("context must be positive")


@dataclass(frozen=True)
class BackendQualification:
    """Host-owned qualification evidence, not backend self-attestation.

    A true field requires observed qualification of that capability for
    the exact identity. Merely accepting a request field is not a pass.
    """
    identity: QualificationIdentity
    native_rolling: bool = False
    per_request_reasoning: bool = False
    reasoning_transition: bool = False
    independent_output: bool = False
    exact_token_accounting: bool = False
    receiving_admission: bool = False

    def missing(self, current: QualificationIdentity):
        if self.identity != current:
            return ("identity_changed",)
        return tuple(name for name in (
            "native_rolling", "per_request_reasoning", "reasoning_transition",
            "independent_output", "exact_token_accounting", "receiving_admission"
        ) if getattr(self, name) is not True)


def startup_dynamic_reasoning_choice(current: Optional[QualificationIdentity],
                                     qualification: Optional[BackendQualification],
                                     ask) -> bool:
    """Ask once for the current launch only, after full capability evidence.

    Ordinary startup needs no expensive generation probe. Missing, stale or
    partial evidence does not authorize extension. The caller must revalidate
    the identity in the serving child and on configuration changes; this
    choice neither persists defaults nor authorizes tool actions.
    """
    if current is None or qualification is None or qualification.missing(current):
        return False
    try:
        answer = ask("Enable Dynamic Reasoning? [Y/n]: ").strip().lower()
    except EOFError:
        return False
    return answer in {"", "y", "yes"}


def qualification_fingerprint(identity: QualificationIdentity) -> str:
    """Launch consent belongs to the exact qualified configuration."""
    raw = json.dumps(asdict(identity), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class RequestMeasurement:
    """Exact remaining conventional and receiving capacities for this request."""
    rendered_input: int
    conventional_reasoning: int
    conventional_output: int
    transferable_reasoning: Optional[int] = None
    without_retained_output: Optional[int] = None

    def __post_init__(self):
        for name in ("rendered_input", "conventional_reasoning", "conventional_output"):
            _count(getattr(self, name), name)
        for name in ("transferable_reasoning", "without_retained_output"):
            value = getattr(self, name)
            if value is not None:
                _count(value, name)


def independent_request_budget(budget: IndependentBudget, measurement: RequestMeasurement,
                               *, reasoning_remaining: int, output_remaining: int,
                               logical_limit: int = 0) -> Optional[IndependentBudget]:
    """Never pool the channels or reduce protected conventional capacity."""
    r = _count(reasoning_remaining, "remaining reasoning")
    o = _count(output_remaining, "remaining output")
    logical = _count(logical_limit, "logical limit")
    if r > budget.reasoning or o > budget.output:
        raise ValueError("remaining allowances exceed nominal ceilings")
    if o < measurement.conventional_output or r < measurement.conventional_reasoning:
        return None
    if budget.adaptive:
        r = protected_adaptive_reasoning(r, measurement.conventional_reasoning,
                                         measurement.transferable_reasoning)
        if r is None:
            return None
    if logical and measurement.rendered_input + r + o > logical:
        return None
    return IndependentBudget(r, o, budget.adaptive)


@dataclass(frozen=True)
class QualifiedBudgetControls:
    """Host-owned adapter for fully qualified independent native controls.

    Async measure(payload, stage, history, budget) returns RequestMeasurement
    or None; encode(payload, budget) returns independently enforced parameters.
    Adapters must independently qualify actual rendered input, reasoning to
    output transition, output cap, token accounting, rolling and identity.
    The transport envelope alone is not independent enforcement.
    """
    current: QualificationIdentity
    qualification: BackendQualification
    measure: object
    encode: object

    def qualified(self) -> bool:
        return (isinstance(self.current, QualificationIdentity)
                and isinstance(self.qualification, BackendQualification)
                and not self.qualification.missing(self.current)
                and callable(self.measure) and callable(self.encode))


def discover_qualified_budget_controls(cfg, backend=None) -> Optional[QualifiedBudgetControls]:
    """Host adapter discovery point. No current generic HTTP transport is
    live-qualified for independent output enforcement. Do not manufacture
    qualification from advertised fields, a server name or rolling evidence.
    """
    return None



async def measure_llamacpp_rendered_tokens(client, endpoint, payload, *,
                                          headers, add_special: bool,
                                          parse_special: bool = True) -> Optional[int]:
    """Count native token IDs of the actual text-chat wire request.

    The adapter must qualify renderer equivalence, tokenizer switches,
    runtime identity and additional admission overhead. No inference,
    request mutation, approximate counts or redirects.
    """
    from copy import deepcopy
    from urllib.parse import urlsplit, urlunsplit
    import httpx

    if type(add_special) is not bool or type(parse_special) is not bool:
        raise ValueError("Native tokenizer flags must be explicit booleans")
    url = urlsplit(endpoint.rstrip("/"))
    if (url.scheme not in {"http", "https"} or not url.hostname or url.username
            or url.password or url.query or url.fragment or not url.path.endswith("/v1")):
        raise ValueError("Expected an explicit OpenAI-compatible /v1 endpoint")
    root = urlunsplit((url.scheme, url.netloc, url.path[:-3], "", ""))
    if not isinstance(payload, dict):
        return None
    messages = payload.get("messages")
    if not isinstance(messages, list) or not messages:
        return None
    for message in messages:
        if not isinstance(message, dict):
            return None
        content = message.get("content")
        if content is None or isinstance(content, str):
            continue
        if not isinstance(content, list) or not all(
            isinstance(part, dict) and part.get("type") == "text"
            and isinstance(part.get("text"), str) for part in content
        ):
            return None
    try:
        response = await client.post(root + "/apply-template", json=deepcopy(payload),
                                     headers=headers, follow_redirects=False)
        response.raise_for_status()
        rendered = response.json()
        prompt = rendered.get("prompt") if isinstance(rendered, dict) else None
        if not isinstance(prompt, str):
            return None
        response = await client.post(
            root + "/tokenize", headers=headers, follow_redirects=False,
            json={"content": prompt, "add_special": add_special,
                  "parse_special": parse_special, "with_pieces": False},
        )
        response.raise_for_status()
        result = response.json()
        ids = result.get("tokens") if isinstance(result, dict) else None
        if not isinstance(ids, list) or not all(type(token) is int and token >= 0 for token in ids):
            return None
        return len(ids)
    except (httpx.HTTPError, ValueError, TypeError):
        return None
