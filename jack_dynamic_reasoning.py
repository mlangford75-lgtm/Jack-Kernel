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


def receiving_capacity(context: int, rendered_input: int) -> int:
    """Input count includes the required backend admission overhead."""
    return max(0, _count(context, "context") - _count(rendered_input, "rendered input"))


def admission_message(context: int, rendered_input: int,
                      without_retained_output: Optional[int] = None) -> Optional[str]:
    """Protect receiving headroom using exact rendered input, not generation totals.

    At 95% or higher, require compaction if an exact diagnostic projection
    excluding only eligible retained output restores input below 95%.
    If headroom cannot be restored, an otherwise fitting request is not an
    overflow. Actual overflow still requires exact diagnostic classification.
    """
    x = _count(context, "context")
    p = _count(rendered_input, "rendered input")
    if p * 100 < x * 95:
        return None
    if without_retained_output is None:
        if p > x:
            raise ValueError("overflow requires exact output-excluded measurement")
        return None
    q = _count(without_retained_output, "output-excluded input")
    if p > x:
        return COMPACTION_REQUIRED if q <= x else MAX_CONTEXT
    return COMPACTION_REQUIRED if q * 100 < x * 95 else None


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
        # A usage snapshot is cumulative for the current attempt. Conflicting
        # snapshots cannot restore already consumed allowances.
        current = self._prior_completion + count
        if current < self.completion:
            self.total_known = self.reasoning_known = False
            return
        previous_output = self.completion - self.reasoning
        self.completion = current
        if type(reasoning) is int and 0 <= reasoning <= count:
            current_reasoning = self._prior_reasoning + reasoning
            if (current_reasoning < self.reasoning
                    or (self.reasoning_known and current - current_reasoning < previous_output)):
                self.reasoning_known = False
            else:
                self.reasoning = current_reasoning
        else:
            self.reasoning_known = False
        self.reconciled = True

    def remaining_reasoning(self, limit: Optional[int]) -> Optional[int]:
        return max(0, limit - self.reasoning) if limit is not None and self.reasoning_known else None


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
    elif stage == "coder_execute":
        r, o = 99, 150
    elif stage in {"native", "agentic_execute", "inspector_execute",
                   "one_shot_execute", "debug_report"}:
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
    """Exact remaining conventional and receiving capacities for this request.

    At or above 95% of loaded context, qualified measurement should include
    an exact eligible-output-excluded diagnostic when available. It is required
    to classify actual overflow; absence alone does not justify early denial.
    """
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
