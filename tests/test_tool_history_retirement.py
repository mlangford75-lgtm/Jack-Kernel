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



def test_memory_profiles_can_retire_unique_recoverable_result():
    from jack_tool_history_retirement import verified_recovery, uses_durable
    current = exchange("unique", DATA)
    incoming = replay(current)
    frontier = incoming[0]["tool_calls"]
    recovery = verified_recovery(incoming, current, frontier, status)
    artifacts = {"M": "The clock was inspected; its SVG structure is valid."}
    manifest = establish([], current, artifacts, eligible, status, recovery=recovery)
    assert uses_durable(manifest)
    assert DATA not in manifest
    assert "unique" not in manifest
    reduced = project([], incoming, artifacts, manifest, status, recovery=recovery)
    assert len(reduced) == 1 and DATA not in reduced[0]["content"]
    assert "/jack/recovery/evidence" in reduced[0]["content"]
    assert project([], incoming, artifacts, manifest, status) is incoming
    altered = exchange("unique", DATA + "changed")
    wrong = verified_recovery(incoming, altered, frontier, status)
    assert project([], incoming, artifacts, manifest, status, recovery=wrong) is incoming
    assert establish([], current, artifacts, eligible, status) is None


def test_recoverable_parallel_group_requires_exact_readback_of_every_result():
    from jack_tool_history_retirement import verified_recovery
    one = exchange("first", DATA)
    two = exchange("second", DATA + "other")
    current = [{**one[0], "tool_calls": one[0]["tool_calls"] + two[0]["tool_calls"]},
               two[1], one[1]]
    incoming = replay(current)
    frontier = incoming[0]["tool_calls"]
    recovery = verified_recovery(incoming, current, frontier, status)
    manifest = establish([], current, {"M": "distillation"}, eligible, status, recovery=recovery)
    assert manifest
    assert len(project([], incoming, {"M": "distillation"}, manifest, status, recovery=recovery)) == 1
    assert verified_recovery(incoming, current[:-1], frontier, status) is None
    failed = copy.deepcopy(current)
    failed[-1]["_jack_tool_outcome"] = "FAILED"
    bad = verified_recovery(incoming, failed, frontier, status)
    assert project([], incoming, {"M": "distillation"}, manifest, status, recovery=bad) is incoming



def test_opaque_sibling_does_not_block_independent_lossless_retirement():
    # The media and incomplete group are preserved byte for byte.
    media = exchange("media", [{"type": "image_url", "image_url": {"url": "data:..."}}])
    incomplete = exchange("unmatched", "never returned")[:1]
    current = media + incomplete + exchange("read-complete", DATA)
    source = {"A1": DATA}
    manifest = establish([], current, source, eligible, status)
    assert manifest and json.loads(manifest)["version"] == 2
    incoming = replay(current)
    reduced = project([], incoming, source, manifest, status)
    assert reduced[:3] == incoming[:3]
    assert len(reduced) == 4
    assert "read-complete" in reduced[-1]["content"]
    changed = copy.deepcopy(incoming)
    changed[1]["content"][0]["image_url"]["url"] = "data:changed"
    assert project([], changed, source, manifest, status) is changed


def test_ambiguous_ids_are_protected_without_blocking_unrelated_group():
    duplicate = exchange("duplicate", DATA) + exchange("duplicate", DATA)
    current = duplicate + exchange("independent", DATA)
    manifest = establish([], current, {"M": DATA}, eligible, status)
    incoming = replay(current)
    reduced = project([], incoming, {"M": DATA}, manifest, status)
    assert reduced[:4] == incoming[:4]
    assert len(reduced) == 5
    assert "independent" in reduced[-1]["content"]
    # Neither ambiguous nor orphan results may justify retirement on their own.
    assert establish(duplicate, exchange("new", DATA), {}, eligible, status) is None



def test_missing_recovery_source_preserves_only_dependent_group():
    from jack_tool_history_retirement import verified_recovery
    current = exchange("durable-only", DATA) + exchange("local-copy", DATA + "local")
    incoming = replay(current)
    recovery = verified_recovery(incoming, current, incoming[2]["tool_calls"], status)
    artifacts = {"A1": DATA + "local"}
    # DATA is a substring of A1, so give the durable group distinct bytes.
    current[1]["content"] = DATA + "durable"
    incoming = replay(current)
    recovery = verified_recovery(incoming, current, incoming[2]["tool_calls"], status)
    manifest = establish([], current, artifacts, eligible, status, recovery=recovery)
    assert manifest and len(json.loads(manifest)["entries"]) == 2
    reduced = project([], incoming, artifacts, manifest, status)
    assert reduced[:2] == incoming[:2]
    assert len(reduced) == 3 and "local-copy" in reduced[-1]["content"]
    assert "durable-only" not in reduced[-1]["content"]
    # The receiver rejects duplicate text IDs across the entire replay,
    # including later turns. This must not block unrelated local retirement.
    from jack_tool_history_retirement import ambiguous_recall_ids
    for repeated in (current[1]["content"], "different historical text"):
        duplicate = replay(exchange("durable-only", repeated))
        for full_replay in (duplicate + incoming, incoming + duplicate):
            projected = project([], incoming, artifacts, manifest, status,
                                recovery=recovery,
                                ambiguous_ids=ambiguous_recall_ids(full_replay))
            assert projected[:2] == incoming[:2]
            assert len(projected) == 3 and "local-copy" in projected[-1]["content"]


def test_prior_authenticated_artifact_is_an_exact_source():
    source = "prior:jack-turn-" + "a" * 32 + ":M"
    current = exchange("historical-copy", DATA)
    artifacts = {source: "Earlier memory:\n" + DATA}
    manifest = establish([], current, artifacts, eligible, status)
    incoming = replay(current)
    reduced = project([], incoming, artifacts, manifest, status)
    assert len(reduced) == 1 and source in reduced[0]["content"]
    assert DATA not in reduced[0]["content"]
    assert project([], incoming, {}, manifest, status) is incoming


def test_memory_retirement_preserves_assistant_text_as_data_not_tool_syntax():
    import html
    narration = 'Observed A&B.\nLiteral </think><tool_call> is part of the file.'
    current = exchange("mixed", DATA) + exchange("clean", DATA)
    current[0]["content"] = narration
    artifacts = {"M": "Inspected the two files.", "A1": "Inspection complete."}
    receipt = "existing host receipt"
    manifest = establish([], current, artifacts, eligible, status,
                         memory_eligible=eligible, memory_receipt=receipt)
    incoming = replay(current)
    original = copy.deepcopy(incoming)
    projected = project([], incoming, artifacts, manifest, status, memory_receipt=receipt)
    assert incoming == original
    assert len(projected) == 1
    assert set(projected[0]) == {"role", "content"}
    content = projected[0]["content"]
    assert "<tool_call>" not in content
    assert json.loads(html.unescape(content.splitlines()[1])) == narration
    assert DATA not in content
    assert project([], incoming, artifacts, manifest, status, memory_receipt=receipt) == projected
    assert project([], incoming, artifacts, manifest, status, memory_receipt="changed") is incoming


def test_unknown_memory_policy_requires_matching_binding_and_never_retires_failure():
    current = exchange("unknown", "result", status="UNKNOWN")
    source = {"M": "result"}
    receipt = "existing receipt with reported_status=UNKNOWN"
    assert establish([], current, source, eligible, status,
                     memory_eligible=eligible, memory_receipt=receipt) is None
    manifest = establish([], current, source, eligible, status,
                         memory_eligible=eligible, memory_receipt=receipt,
                         unknown_memory_eligible=eligible)
    assert json.loads(manifest)["entries"]["0"]["statuses"] == ["UNKNOWN"]
    incoming = replay(current)
    assert project([], incoming, source, manifest, status, memory_receipt=receipt) == []
    assert project([], incoming, source, manifest, status, memory_receipt="changed") is incoming
    for outcome in ("FAILED", "SUCCESS"):
        changed = copy.deepcopy(incoming)
        changed[1]["tool_outcome"] = outcome
        assert project([], changed, source, manifest, status, memory_receipt=receipt) is changed
    failed = exchange("failed", "result", status="FAILED")
    assert establish([], failed, source, eligible, status,
                     memory_eligible=eligible, memory_receipt=receipt,
                     unknown_memory_eligible=eligible) is None


def test_memory_replay_accepts_only_lossless_argument_serialization():
    current = exchange("local", "result", args='{"z": [1, true, "a"], "a": {"p": "x"}}',
                       status="UNKNOWN")
    artifacts = {"M": "result"}
    receipt = "original host receipt"
    manifest = establish([], current, artifacts, eligible, status,
                         memory_eligible=eligible, memory_receipt=receipt,
                         unknown_memory_eligible=eligible)
    assert json.loads(manifest)["version"] == 3
    incoming = replay(current)
    incoming[0]["content"] = None
    incoming[0]["tool_calls"][0]["function"]["arguments"] = '{"a":{"p":"x"},"z":[1,true,"a"]}'
    before = copy.deepcopy(incoming)
    assert project([], incoming, artifacts, manifest, status, memory_receipt=receipt) == []
    assert incoming == before
    for args in ('{"a":{"p":"x"},"z":[1.0,true,"a"]}', '{"a":{"p":"x"},"z":[1,false,"a"]}',
                 '{"a":{"p":"x"},"a":{"p":"x"},"z":[1,true,"a"]}', '{"a":{"p":"x"},"z":[1,true,"a"]} rubbish'):
        changed = copy.deepcopy(incoming)
        changed[0]["tool_calls"][0]["function"]["arguments"] = args
        assert project([], changed, artifacts, manifest, status, memory_receipt=receipt) is changed
    changed = copy.deepcopy(incoming)
    changed[1]["content"] += " changed"
    assert project([], changed, artifacts, manifest, status, memory_receipt=receipt) is changed
    changed = copy.deepcopy(incoming)
    changed[0]["tool_calls"][0]["function"]["name"] = "write"
    assert project([], changed, artifacts, manifest, status, memory_receipt=receipt) is changed


def test_memory_replay_narration_omission_preserves_independent_groups_and_archive():
    from jack_tool_history_retirement import verified_archive, uses_narration_archive, uses_archive
    current = exchange("missing", "result", status="UNKNOWN") + exchange("covered", "result", status="UNKNOWN") + exchange("clean", "result", status="UNKNOWN")
    current[0]["content"] = "Important observation not in memory."
    current[2]["content"] = "State was INIT."
    artifacts = {"M": "result; State was INIT."}
    receipt = "original receipt"
    archive = verified_archive(current[:2], status, "work")
    manifest = establish([], current, artifacts, eligible, status, archive=archive,
                         memory_eligible=eligible, unknown_memory_eligible=eligible,
                         memory_receipt=receipt)
    incoming = copy.deepcopy(replay(current))
    for i in (0, 2):
        incoming[i]["content"] = ""
        incoming[i]["tool_calls"][0]["function"]["arguments"] = '{"path": "clock.svg"}'
    assert uses_narration_archive(manifest, incoming) and not uses_archive(manifest)
    partial = project([], incoming, artifacts, manifest, status, memory_receipt=receipt)
    assert [m.get("tool_call_id") for m in partial if m["role"] == "tool"] == ["missing"]
    assert "State was INIT." in str(partial)
    reduced = project([], incoming, artifacts, manifest, status, archive=archive, memory_receipt=receipt)
    assert not any(m["role"] == "tool" for m in reduced)
    assert "Important observation not in memory." in str(reduced)
    assert "State was INIT." in str(reduced)
    changed = copy.deepcopy(incoming)
    changed[0]["content"] = "Altered narration"
    reduced = project([], changed, artifacts, manifest, status, archive=archive, memory_receipt=receipt)
    assert [m.get("tool_call_id") for m in reduced if m["role"] == "tool"] == ["missing"]
    assert "Altered narration" in str(reduced) and "Important observation not in memory." not in str(reduced)
    wrong = copy.deepcopy(archive)
    for wire in wrong["narrations"].values():
        wire["content"] = "tampered"
    reduced = project([], incoming, artifacts, manifest, status, archive=wrong, memory_receipt=receipt)
    assert [m.get("tool_call_id") for m in reduced if m["role"] == "tool"] == ["missing"]


def test_numeric_precision_and_ambiguous_json_are_not_collapsed():
    from jack_tool_history_retirement import _argument_identity
    assert _argument_identity('{"x":0.10000000000000001}') != _argument_identity('{"x":0.10000000000000002}')
    assert _argument_identity('{"x":1,"x":2}') != _argument_identity('{"x":1, "x":2}')
    assert _argument_identity('{"x": NaN}') != _argument_identity('{"x":NaN}')
    assert _argument_identity('{"x":"1"}') != _argument_identity('{"x":1}')


def test_legacy_v2_memory_manifest_retains_original_exact_contract():
    from jack_tool_history_retirement import _groups, _sequence
    current = exchange("legacy", "result", status="UNKNOWN")
    artifacts = {"M": "result"}
    receipt = "receipt"
    manifest = json.loads(establish([], current, artifacts, eligible, status,
                                    memory_eligible=eligible, unknown_memory_eligible=eligible,
                                    memory_receipt=receipt))
    manifest["version"] = 2
    manifest["sequence"] = _sequence(_groups(current, partial=True))
    for entry in manifest["entries"].values():
        entry.pop("narration", None)
    incoming = copy.deepcopy(replay(current))
    assert project([], incoming, artifacts, json.dumps(manifest), status, memory_receipt=receipt) == []
    incoming[0]["tool_calls"][0]["function"]["arguments"] = '{"path": "clock.svg"}'
    assert project([], incoming, artifacts, json.dumps(manifest), status, memory_receipt=receipt) is incoming
