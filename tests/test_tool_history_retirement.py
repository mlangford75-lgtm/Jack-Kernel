"""K8 exact retirement: source preservation, replay integrity and commit boundary."""
import copy
import json

import pytest

from jack_tool_history_retirement import establish, project


def exchange(ident, text, *, args='{"path":"clock.svg"}', status="SUCCESS",
             effect="READ"):
    return [
        {"role": "assistant", "content": "", "_jack_internal_tool_exchange": True,
         "tool_calls": [{"id": ident, "type": "function",
                         "function": {"name": "read", "arguments": args}}]},
        {"role": "tool", "tool_call_id": ident, "content": text,
         "_jack_internal_tool_exchange": True, "_jack_recovery_effect": effect,
         "_jack_tool_outcome": status},
    ]


def status(item):
    return item.get("_jack_tool_outcome", item.get("tool_outcome", "UNKNOWN"))


def eligible(call, result):
    return result.get("_jack_recovery_effect") == "READ"


def replay(history):
    return [{k: v for k, v in item.items() if not k.startswith("_jack_")}
            for item in history]


DATA = "Original exact SVG evidence: " + ("<path d='M1 2 L3 4'/>\n" * 150)


@pytest.mark.parametrize("artifact", ["U", "M", "A1"])
def test_exact_committed_artifact_replaces_redundant_group(artifact):
    current = exchange("read-a", DATA)
    source = {artifact: "Prefix\n" + DATA + "\nSuffix"}
    manifest = establish([], current, source, eligible, status)
    assert manifest and DATA not in manifest
    incoming = replay(current)
    original = copy.deepcopy(incoming)
    reduced = project([], incoming, source, manifest, status)
    assert incoming == original
    assert len(reduced) == 1 and reduced[0]["role"] == "assistant"
    assert "read-a" in reduced[0]["content"]
    assert "clock.svg" in reduced[0]["content"]
    assert "SUCCESS" in reduced[0]["content"]
    assert DATA not in reduced[0]["content"]
    assert project([], incoming, source, manifest, status) == reduced


def test_same_turn_duplicate_retains_first_raw_source():
    current = exchange("first", DATA) + exchange("second", DATA)
    manifest = establish([], current, {}, eligible, status)
    incoming = replay(current)
    reduced = project([], incoming, {}, manifest, status)
    assert reduced[:2] == incoming[:2]
    assert len(reduced) == 3
    assert "first" in reduced[-1]["content"] and "second" in reduced[-1]["content"]


def test_prior_turn_anchor_and_changed_source_fallback():
    prior = replay(exchange("old", DATA))
    current = exchange("new", DATA)
    manifest = establish(prior, current, {}, eligible, status)
    incoming = replay(current)
    assert len(project(prior, incoming, {}, manifest, status)) == 1
    changed = copy.deepcopy(prior)
    changed[1]["content"] += " altered"
    assert project(changed, incoming, {}, manifest, status) is incoming
    assert project([], incoming, {}, manifest, status) is incoming


def test_changed_reordered_or_unmatched_replay_is_unchanged():
    current = exchange("a", DATA) + exchange("b", DATA)
    source = {"M": DATA}
    manifest = establish([], current, source, eligible, status)
    incoming = replay(current)
    changed = copy.deepcopy(incoming)
    changed[0]["tool_calls"][0]["function"]["arguments"] = "{}"
    for candidate in (changed, incoming[2:] + incoming[:2], incoming[:-1]):
        assert project([], candidate, source, manifest, status) is candidate
    incoming[1]["tool_outcome"] = "FAILED"
    assert project([], incoming, source, manifest, status) is incoming


@pytest.mark.parametrize("status_value,effect", [("FAILED", "READ"), ("UNKNOWN", "READ"),
                                                  ("SUCCESS", "MUTATION"), ("SUCCESS", "UNKNOWN")])
def test_uncertain_or_consequential_groups_not_eligible(status_value, effect):
    current = exchange("x", DATA, status=status_value, effect=effect)
    assert establish([], current, {"M": DATA}, eligible, status) is None


def test_unique_media_and_small_results_are_retained():
    unique = exchange("x", DATA)
    assert establish([], unique, {"M": "summary only"}, eligible, status) is None
    media = exchange("x", [{"type": "image_url", "image_url": {"url": "data:..."}}])
    assert establish([], media, {}, eligible, status) is None
    short = exchange("x", "ok")
    assert establish([], short, {"M": "ok"}, eligible, status) is None


def test_parallel_group_is_all_or_nothing():
    one = exchange("a", DATA)
    two = exchange("b", DATA + "unique")
    current = [{**one[0], "tool_calls": one[0]["tool_calls"] + two[0]["tool_calls"]},
               two[1], one[1]]
    assert establish([], current, {"A1": DATA}, eligible, status) is None
    manifest = establish([], current, {"A1": DATA + "unique"}, eligible, status)
    incoming = replay(current)
    reduced = project([], incoming, {"A1": DATA + "unique"}, manifest, status)
    assert len(reduced) == 1
    assert reduced[0]["content"].index('"id":"b","reported_status"') < reduced[0]["content"].index('"id":"a","reported_status"')
