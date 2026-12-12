# Focused v1.4 contract cases; no live backend qualification is implied.
from dataclasses import replace
import pytest
from jack_dynamic_reasoning import (
    AttemptAccounting, BackendQualification, QualificationIdentity,
    independent_stage_budget, independent_remaining, protected_adaptive_reasoning,
    startup_dynamic_reasoning_choice,
)


@pytest.mark.parametrize("stage,thinking,r,o,adaptive", [
    ("native", True, 99, 110, False),
    ("native", False, 0, 110, False),
    ("agentic_execute", False, 0, 110, False),
    ("agentic_execute", True, 99, 110, True),
    ("inspector_execute", True, 99, 110, True),
    ("coder_execute", True, 99, 110, True),
    ("architect", False, 0, 75, False),
    ("architect", True, 99, 75, False),
    ("one_shot_execute", True, 99, 110, False),
    ("memory", False, 0, 50, False),
    ("memory", True, 99, 50, False),
    ("debug_investigation", True, 115, 50, False),
    ("debug_report", True, 99, 110, False),
])
def test_independent_matrix(stage, thinking, r, o, adaptive):
    for x in (4092, 32000, 64000, 256001, 1000000):
        b = independent_stage_budget(x, stage, thinking=thinking)
        assert (b.reasoning, b.output, b.adaptive) == (x*r//100, x*o//100, adaptive)
        assert b.transport_envelope == b.reasoning + b.output
    for unchanged in ("deterministic_memory", "debug_intake", "retired"):
        assert independent_stage_budget(64000, unchanged) is None


def test_adaptive_preserves_conventional_allowance():
    assert protected_adaptive_reasoning(63360, 36000, 50000) == 50000
    assert protected_adaptive_reasoning(63360, 36000, 24000) == 36000
    assert protected_adaptive_reasoning(1000, 2000, 5000) is None
    assert protected_adaptive_reasoning(63360, 36000, None) is None


def test_independent_output_and_retry_accounting():
    budget = independent_stage_budget(100, "native")
    meter = AttemptAccounting()
    meter.begin()
    usage = {"completion_tokens": 99, "completion_tokens_details": {"reasoning_tokens": 99}}
    meter.reconcile(usage)
    meter.reconcile(usage)
    assert independent_remaining(meter, budget) == (0, 110)
    meter.begin()
    meter.reconcile({"completion_tokens": 30, "completion_tokens_details": {"reasoning_tokens": 0}})
    assert independent_remaining(meter, budget) == (0, 80)
    meter.begin()
    meter.reconcile({"completion_tokens": 3})
    assert independent_remaining(meter, budget) == (None, None)


def test_startup_consent_requires_every_capability_and_exact_identity():
    identity = QualificationIdentity("http://127.0.0.1:1234", "sdk", "build", "runtime",
                                     "model", "template", "configuration", 64000)
    q = BackendQualification(identity, True, True, True, True, True, True)
    prompts = []
    def ask(prompt):
        prompts.append(prompt)
        return ""
    assert startup_dynamic_reasoning_choice(identity, q, ask)
    assert prompts == ["Enable Dynamic Reasoning? [Y/n]: "]
    assert not startup_dynamic_reasoning_choice(identity, q, lambda _: "n")
    for field in ("native_rolling", "per_request_reasoning", "reasoning_transition",
                  "independent_output", "exact_token_accounting", "receiving_admission"):
        assert not startup_dynamic_reasoning_choice(identity, replace(q, **{field: False}), ask)
    assert not startup_dynamic_reasoning_choice(replace(identity, context=32000), q, ask)
    assert not startup_dynamic_reasoning_choice(replace(identity, transport="http"), q, ask)
    assert not startup_dynamic_reasoning_choice(identity, None, ask)
    assert len(prompts) == 1



def test_native_probe_distinguishes_channel_usage_from_acceptance():
    from scripts.qualify_dynamic_reasoning import summarize_completion, assess
    def result(r, total, answer="result"):
        return {"choices": [{"message": {"reasoning_content": "work", "content": answer},
                              "finish_reason": "length"}],
                "usage": {"completion_tokens": total,
                          "completion_tokens_details": {"reasoning_tokens": r}}}
    small = summarize_completion(result(16, 100), 16)
    large = summarize_completion(result(64, 100), 64)
    assert small["reported_nonreasoning_tokens"] == 84
    assert assess([small, large]) == "candidate_numerical_cap_and_transition_observed"
    assert assess([small, summarize_completion(result(65, 100), 64)]) == "reported_count_exceeds_cap"
    assert assess([small, summarize_completion(result(None, 100), 64)]) == "missing_channel_usage"
    assert assess([summarize_completion(result(16, 16, ""), 16), large]) == "inconclusive"
    assert assess([small, summarize_completion(result(16, 100), 64)]) == "inconclusive"



def test_llamacpp_native_renderer_preserves_actual_chat_payload():
    import asyncio
    import copy
    import json
    import httpx
    from jack_dynamic_reasoning import measure_llamacpp_rendered_tokens
    payload = {
        "model": "loaded-model", "stream": True,
        "messages": [{"role": "user", "content": "inspect"},
                     {"role": "assistant", "content": None, "tool_calls": [
                         {"id": "call", "type": "function",
                          "function": {"name": "read", "arguments": '{"path":"report"}'}}
                     ]}, {"role": "tool", "tool_call_id": "call", "content": "evidence"}],
        "tools": [{"type": "function", "function": {"name": "read"}}],
        "chat_template_kwargs": {"enable_thinking": True, "preserve_thinking": True},
    }
    original = copy.deepcopy(payload)
    calls = []
    def handler(request):
        calls.append(request.url.path)
        assert request.url.host == "127.0.0.1"
        assert request.headers.get("authorization") == "Bearer synthetic-test"
        body = json.loads(request.content)
        if request.url.path == "/apply-template":
            assert body == original
            return httpx.Response(200, json={"prompt": "rendered text"})
        assert request.url.path == "/tokenize"
        assert body == {"content": "rendered text", "add_special": True,
                        "parse_special": True, "with_pieces": False}
        return httpx.Response(200, json={"tokens": [10, 11, 12]})
    async def exercise():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            args = {"headers": {"Authorization": "Bearer synthetic-test"}, "add_special": True}
            assert await measure_llamacpp_rendered_tokens(
                client, "http://127.0.0.1:8080/v1", payload, **args) == 3
            media = {"messages": [{"role": "user", "content": [{"type": "image_url", "image_url": {"url": "example"}}]}]}
            assert await measure_llamacpp_rendered_tokens(
                client, "http://127.0.0.1:8080/v1", media, **args) is None
        assert payload == original
        assert calls == ["/apply-template", "/tokenize"]
    asyncio.run(exercise())
