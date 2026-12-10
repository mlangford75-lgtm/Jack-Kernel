"""Explicit, bounded, synthetic llama.cpp capability probe.

Diagnostic only: never installs a qualification record, changes the server,
loads a model, or sends task history. Run directly against the selected server,
not Jack. This distinguishes candidate wire support from v1.4 qualification.
"""
import argparse
import json
import os
from urllib.parse import urlsplit, urlunsplit

import httpx


PROMPT = ("Calculate 987 times 654 plus 321 times 789, checking your arithmetic. "
          "Then give the result and list the integers 1 through 200 in order.")


def server_root(endpoint):
    endpoint = endpoint.rstrip("/")
    u = urlsplit(endpoint)
    if u.scheme not in {"http", "https"} or not u.hostname or u.username or u.password or u.query or u.fragment:
        raise ValueError("Supply an explicit HTTP(S) inference endpoint without embedded credentials")
    if not u.path.endswith("/v1"):
        raise ValueError("Supply the server's /v1 OpenAI-compatible base URL")
    return urlunsplit((u.scheme, u.netloc, u.path[:-3], "", ""))


def count(value):
    return value if type(value) is int and value >= 0 else None


def summarize_completion(data, cap):
    """Use reported usage, never decoded text lengths as token counts."""
    choices = data.get("choices")
    choice = choices[0] if isinstance(choices, list) and choices and isinstance(choices[0], dict) else {}
    msg = choice.get("message") or {}
    usage = data.get("usage") or {}
    details = usage.get("completion_tokens_details") or {}
    total = count(usage.get("completion_tokens"))
    reasoning = count(details.get("reasoning_tokens"))
    valid = total is not None and reasoning is not None and reasoning <= total
    answer = msg.get("content")
    return {
        "requested_reasoning_cap": cap,
        "prompt_tokens": count(usage.get("prompt_tokens")),
        "completion_tokens": total,
        "reported_reasoning_tokens": reasoning if valid else None,
        "reported_nonreasoning_tokens": total - reasoning if valid else None,
        "has_reasoning_text": bool(msg.get("reasoning_content") or msg.get("reasoning")),
        "has_answer": isinstance(answer, str) and bool(answer.strip()),
        "finish_reason": choice.get("finish_reason"),
    }


def assess(rows):
    """Positive observations only; natural early termination is inconclusive."""
    if len(rows) != 2:
        return "inconclusive"
    low, high = rows
    a, b = low["reported_reasoning_tokens"], high["reported_reasoning_tokens"]
    if a is None or b is None:
        return "missing_channel_usage"
    if a > low["requested_reasoning_cap"] or b > high["requested_reasoning_cap"]:
        return "reported_count_exceeds_cap"
    if (a == low["requested_reasoning_cap"] and b > a
            and low["has_reasoning_text"] and high["has_reasoning_text"]
            and low["has_answer"] and high["has_answer"]):
        return "candidate_numerical_cap_and_transition_observed"
    return "inconclusive"


def probe(client, endpoint, model, *, headers=None):
    root = server_root(endpoint)
    endpoint = endpoint.rstrip("/")
    headers = headers or {}

    def get(url):
        r = client.get(url, headers=headers)
        r.raise_for_status()
        return r.json()

    def post(url, body):
        r = client.post(url, headers=headers, json=body)
        r.raise_for_status()
        return r.json()

    before = get(endpoint + "/models")
    items = before.get("data") or []
    matches = [x for x in items if isinstance(x, dict) and x.get("id") == model]
    if len(matches) != 1:
        raise ValueError("Select exactly one served model ID")
    item = matches[0]
    # Refuse a router listing that does not establish a currently served model.
    meta = item.get("meta") or {}
    context = count(meta.get("n_ctx"))
    if not context:
        raise ValueError("Actual loaded n_ctx not established; no inference probe sent")
    if context < 512:
        raise ValueError("Loaded context too small for this bounded probe")

    body = {"model": model, "messages": [{"role": "user", "content": PROMPT}],
            "chat_template_kwargs": {"enable_thinking": True}}
    rendered = post(root + "/apply-template", body).get("prompt")
    if not isinstance(rendered, str):
        raise ValueError("Server did not return a rendered prompt")
    counts = {}
    for special in (False, True):
        ids = post(root + "/tokenize", {"content": rendered,
                                        "add_special": special, "parse_special": True}).get("tokens")
        if not isinstance(ids, list) or not all(type(v) is int and v >= 0 for v in ids):
            raise ValueError("Server did not return token IDs")
        counts[str(special).lower()] = len(ids)
    rows = []
    for cap in (16, 64):
        payload = dict(body, stream=False, max_tokens=256, temperature=0,
                       seed=42, reasoning_budget_tokens=cap)
        result = post(endpoint + "/chat/completions", payload)
        rows.append(summarize_completion(result, cap))
    after = get(endpoint + "/models")
    same = [x for x in after.get("data", []) if isinstance(x, dict) and x.get("id") == model]
    stable = len(same) == 1 and same[0] == item
    return {
        "transport": "llamacpp_http",
        "model": model,
        "reported_loaded_context": context,
        "model_metadata_unchanged": stable,
        "rendered_token_counts_by_add_special": counts,
        "reported_prompt_counts": [row["prompt_tokens"] for row in rows],
        "observations": rows,
        "numerical_budget_observation": assess(rows) if stable else "identity_changed",
        "qualification": False,
        "unestablished": ["exact runtime identity", "physical rolling bound",
                          "independent output stop", "exact channel accounting",
                          "tool stream and receiving admission"],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--endpoint", required=True)
    p.add_argument("--model", required=True)
    args = p.parse_args()
    key = os.environ.get("JACK_PROBE_API_KEY")
    headers = {"Authorization": "Bearer " + key} if key else {}
    try:
        with httpx.Client(timeout=120, follow_redirects=False, trust_env=False) as client:
            result = probe(client, args.endpoint, args.model, headers=headers)
        print(json.dumps(result, indent=2))
    except (ValueError, TypeError, AttributeError, httpx.HTTPError) as exc:
        # No raw response bodies, credentials, or server diagnostics.
        print(json.dumps({"qualification": False, "error_type": type(exc).__name__}))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
