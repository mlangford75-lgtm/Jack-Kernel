"""K8 completed-turn tool retirement.

Pure projection helpers: no filesystem, inference, execution, or new authority.
A durable turn commit owns the manifest. A later caller replay must reproduce
the exact ordered protocol and its lossless sources before anything is retired.
Memory-bearing turns may retire ordinary local work using their existing
committed M and host receipt. Flash remains lossless; unique external evidence,
non-text media, ambiguous groups and uncertain effects remain raw.
"""
from collections import Counter
import hashlib
import html
import json


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def _digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


_REASONING = {"reasoning_content", "reasoning", "thinking"}
_OUTCOMES = {"is_error", "isError", "tool_outcome"}
RECALL_TOOL = "jack_recall_evidence"


def _known_fields(message, allowed):
    return all(isinstance(k, str) and
               (k.startswith("_jack_") or k in allowed or k in _REASONING)
               for k in message)


def _group_wire(batch, proposals, returns):
    """Validate one complete assistant-call/result batch, not its siblings."""
    item = batch[0]
    if (item.get("role") != "assistant" or not item.get("tool_calls")
            or not _known_fields(item, {"role", "content", "tool_calls"})):
        return None
    narration = item.get("content")
    if narration is None:
        narration = ""
    calls = item["tool_calls"]
    if not isinstance(narration, str) or not isinstance(calls, list):
        return None
    names = {}
    for call in calls:
        if (not isinstance(call, dict) or set(call) != {"id", "type", "function"}
                or call["type"] != "function" or not isinstance(call["id"], str)
                or not call["id"] or proposals[call["id"]] != 1
                or returns[call["id"]] != 1):
            return None
        fn = call["function"]
        if (not isinstance(fn, dict) or set(fn) != {"name", "arguments"}
                or not isinstance(fn["name"], str) or not fn["name"]
                or not isinstance(fn["arguments"], str)):
            return None
        names[call["id"]] = fn["name"]
    results = []
    returned = set()
    for result in batch[1:]:
        ident = result.get("tool_call_id")
        if (not isinstance(ident, str) or ident not in names or ident in returned
                or not isinstance(result.get("content"), str)
                or result.get("name") not in (None, names[ident])
                or not _known_fields(result, {"role", "tool_call_id", "name",
                                              "content"} | _OUTCOMES)):
            return None
        returned.add(ident)
        results.append({"id": ident, "content": result["content"]})
    if returned != set(names):
        return None
    return {"content": narration, "calls": calls, "results": results}


def _opaque_group(batch):
    # Fingerprint the unretirable public protocol as well, without retaining
    # it in the journal. Host-private metadata and historical native traces
    # are absent from replay. An opaque batch is never a retirement target or
    # a recovery anchor; the original messages remain in the projection.
    return {"unretirable": [
        {key: value for key, value in item.items()
         if not (isinstance(key, str) and
                 (key.startswith("_jack_") or key in _REASONING or key in _OUTCOMES))}
        for item in batch]}


def _groups(messages, *, partial=False):
    """Partition complete protocol batches; preserve opaque groups in place.

    Strict mode remains the version-1 replay contract. Partial mode binds the
    exact ordered sequence including opaque groups, and never retires an
    incomplete, duplicate-ID, malformed, or multimodal group. An unrelated
    opaque group does not disable an independently valid text group.
    """
    proposals, returns = Counter(), Counter()
    for item in messages:
        if not isinstance(item, dict):
            return None
        calls = item.get("tool_calls")
        if isinstance(calls, list):
            for call in calls:
                if isinstance(call, dict) and isinstance(call.get("id"), str):
                    proposals[call["id"]] += 1
        if item.get("role") == "tool" and isinstance(item.get("tool_call_id"), str):
            returns[item["tool_call_id"]] += 1
    groups = []
    i = 0
    while i < len(messages):
        item = messages[i]
        if item.get("role") != "tool" and not item.get("tool_calls"):
            i += 1
            continue
        j = i + 1
        while j < len(messages) and messages[j].get("role") == "tool":
            j += 1
        batch = messages[i:j]
        wire = _group_wire(batch, proposals, returns)
        if wire is None:
            if not partial:
                return None
            wire = _opaque_group(batch)
        groups.append((i, j, wire))
        i = j
    return groups

class _JsonNumber(str):
    """Keep the original numeric lexeme; never round or coerce arguments."""


def _argument_identity(arguments):
    """Lossless object serialization identity, not executable argument rewriting."""
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("ambiguous duplicate JSON key")
            result[key] = value
        return result

    def invalid_constant(value):
        raise ValueError("non-JSON constant")

    def encode(value):
        if isinstance(value, _JsonNumber):
            return str(value)
        if isinstance(value, dict):
            return "{" + ",".join(json.dumps(key, ensure_ascii=True) + ":" + encode(value[key])
                                  for key in sorted(value)) + "}"
        if isinstance(value, list):
            return "[" + ",".join(encode(item) for item in value) + "]"
        return json.dumps(value, ensure_ascii=True, allow_nan=False)

    try:
        parsed = json.loads(arguments, object_pairs_hook=pairs, parse_int=_JsonNumber,
                            parse_float=_JsonNumber, parse_constant=invalid_constant)
        if isinstance(parsed, dict):
            return ["json", encode(parsed)]
    except (ValueError, TypeError, RecursionError):
        pass
    return ["raw", arguments]


def _exchange_identity(wire):
    if "unretirable" in wire:
        return wire
    return {"calls": [{**call, "function": {**call["function"],
                          "arguments": _argument_identity(call["function"]["arguments"])}}
                      for call in wire["calls"]], "results": wire["results"]}


def _sequence(groups, *, semantic=False):
    return _digest(_json([_digest(_json(_exchange_identity(wire) if semantic else wire))
                          for _, _, wire in groups]))


def _narration_binding(wire, artifacts, archive):
    content = wire["content"]
    binding = {"sha256": _digest(content)}
    if content:
        for kind in ("U", "M", "A1"):
            text = artifacts.get(kind)
            if isinstance(text, str) and content in text:
                binding["source"] = [kind, text.index(content), len(content)]
                break
        else:
            fingerprint = _digest(_json(wire))
            if archive and archive.get("narrations", {}).get(fingerprint) == wire:
                binding["archive"] = fingerprint
    return binding


def _restore_narration(wire, binding, artifacts, archive):
    """Return exact usable narration or None when its identity cannot be proved."""
    content = wire["content"]
    digest = binding["sha256"]
    if _digest(content) == digest:
        return content
    if content:
        return None  # Changed nonempty text is not an omitted presentation.
    source = binding.get("source")
    if source:
        kind, offset, length = source
        text = artifacts.get(kind)
        if (kind in ("U", "M", "A1") and isinstance(text, str)
                and isinstance(offset, int) and isinstance(length, int)
                and offset >= 0 and length > 0):
            recovered = text[offset:offset + length]
            if len(recovered) == length and _digest(recovered) == digest:
                return recovered
    original = (archive.get("narrations", {}).get(binding.get("archive"))
                if archive else None)
    if (original and _digest(_json(original)) == binding.get("archive")
            and _exchange_identity(original) == _exchange_identity(wire)
            and _digest(original["content"]) == digest):
        return original["content"]
    return None


def uses_narration_archive(manifest, current=None):
    """Existing archive may be needed solely for omitted assistant text, not recall."""
    if not isinstance(manifest, str):
        return False
    try:
        record = json.loads(manifest)
        if record["version"] != 3:
            return False
        if current is None:
            return any(entry.get("narration", {}).get("archive")
                       for entry in record["entries"].values())
        groups = _groups(current, partial=True)
        if not groups or record["sequence"] != _sequence(groups, semantic=True):
            return False
        return any(entry.get("narration", {}).get("archive")
                   and not groups[int(number)][2].get("content")
                   for number, entry in record["entries"].items())
    except (TypeError, ValueError, KeyError, IndexError, AttributeError, RecursionError):
        return False


def _add_sources(index, messages, by_content=None):
    # The source supplies exact bytes, not authority or proof of an effect.
    # Duplicate IDs are ambiguous, even if their text happens to match.
    for item in messages:
        if not isinstance(item, dict) or item.get("role") != "tool":
            continue
        ident, content = item.get("tool_call_id"), item.get("content")
        if isinstance(ident, str) and ident and isinstance(content, str):
            key = _digest(ident)
            if key in index:
                index[key] = None
            else:
                index[key] = (ident, content)
                if by_content is not None:
                    by_content.setdefault(_digest(content), []).append(key)


def _add_prior_sources(index, messages, by_content=None):
    # An orphan, malformed or media batch cannot serve as the lossless source
    # for another group. Downstream protocol repair may represent it differently.
    for i, j, wire in _groups(messages, partial=True) or ():
        if "unretirable" not in wire:
            _add_sources(index, messages[i + 1:j], by_content)


def _source(content, artifacts, index, by_content):
    if not content:
        return None
    for kind, value in artifacts.items():
        if not kind.startswith("prior:") and isinstance(value, str):
            offset = value.find(content)
            if offset >= 0:
                return [kind, offset]
    for key in by_content.get(_digest(content), ()):
        anchor = index.get(key)
        if anchor is not None and anchor[1] == content:
            return ["tool", key]
    # Only search historical artifact text after cheaper local sources fail.
    # These strings already exist in the model-facing prior history.
    for kind, value in artifacts.items():
        if kind.startswith("prior:") and isinstance(value, str):
            offset = value.find(content)
            if offset >= 0:
                return [kind, offset]
    return None


def recovery_frontier(messages):
    groups = _groups(messages, partial=True)
    return groups[-1][2].get("calls") if groups else None


def verified_recovery(current, accepted, frontier_calls, status):
    """Construct an ephemeral exact-group index from verified host-owned readback.

    The caller must separately authenticate the durable owner, U and frontier.
    Only text groups whose whole original protocol and reported successful
    results match can be recovered. Never store this index in the manifest.
    """
    incoming = _groups(current, partial=True)
    stored = _groups(accepted, partial=True)
    if not incoming or not stored or not frontier_calls:
        return None
    if incoming[-1][2].get("calls") != frontier_calls or stored[-1][2].get("calls") != frontier_calls:
        return None
    by_hash = {}
    for i, j, wire in stored:
        if ("unretirable" not in wire and all(
                item.get("_jack_internal_tool_exchange") is True
                and status(item) == "SUCCESS" for item in accepted[i + 1:j])):
            by_hash[_digest(_json(wire))] = wire
    return {"groups": by_hash, "frontier_ids": [call["id"] for call in frontier_calls]}


def _uses_source(manifest, kind):
    if not isinstance(manifest, str):
        return False
    try:
        return any(source[0] == kind
                   for entry in json.loads(manifest)["entries"].values()
                   for source in entry["sources"])
    except (TypeError, ValueError, KeyError, AttributeError, IndexError):
        return False


def uses_durable(manifest):
    return _uses_source(manifest, "durable")


def uses_archive(manifest):
    return _uses_source(manifest, "archive")


def verified_archive(trajectory, status, work_id):
    """Index exact complete groups of an owner-verified Stage-1 snapshot.

    The caller must prove archive durability, ownership, digest and privacy.
    This pure helper supplies no storage or release authority.
    """
    groups, narrations = {}, {}
    if isinstance(trajectory, list):
        for i, end, wire in _groups(trajectory, partial=True) or ():
            if ("unretirable" not in wire
                    and trajectory[i].get("_jack_internal_tool_exchange") is True
                    and all(item.get("_jack_internal_tool_exchange") is True
                            for item in trajectory[i + 1:end])):
                fingerprint = _digest(_json(wire))
                if wire["content"]:
                    narrations[fingerprint] = wire
                if all(status(item) == "SUCCESS" for item in trajectory[i + 1:end]):
                    groups[fingerprint] = wire
    return {"groups": groups, "work_id": work_id, "narrations": narrations}


def archived_result(manifest, archive, call_id, expected_hash):
    """Read exactly one result explicitly committed with an archive source."""
    if not archive or not uses_archive(manifest):
        return None
    try:
        result = None
        for entry in json.loads(manifest)["entries"].values():
            for index, source in enumerate(entry["sources"]):
                if source[0] != "archive":
                    continue
                wire = archive["groups"].get(source[1])
                if wire is None or source[1] != _digest(_json(wire)):
                    continue
                if (len(entry["sources"]) != len(wire["results"])
                        or len(entry["statuses"]) != len(wire["results"])
                        or entry["statuses"][index] != "SUCCESS"):
                    return None
                item = wire["results"][index]
                if item["id"] != call_id or _digest(item["content"]) != expected_hash:
                    continue
                call = next(c for c in wire["calls"] if c["id"] == call_id)
                if result is not None:
                    return None
                result = {"tool_call_id": call_id, "tool": call["function"]["name"],
                          "result": item["content"], "result_sha256": expected_hash,
                          "reported_status": "SUCCESS", "work_id": archive["work_id"],
                          "generation_authority": False}
        return result
    except (TypeError, ValueError, KeyError, AttributeError, IndexError, StopIteration):
        return None


def ambiguous_recall_ids(messages):
    """Match the receiving adapter's text-result identity scope."""
    counts = Counter(
        item["tool_call_id"] for item in messages
        if isinstance(item, dict) and item.get("role") == "tool"
        and isinstance(item.get("tool_call_id"), str) and item["tool_call_id"]
        and isinstance(item.get("content"), str)
    )
    return {ident for ident, count in counts.items() if count > 1}


def _receipt(wire, sources, statuses, artifacts, index, recovery=None, archive=None,
             *, ambiguous_ids=()):
    refs = []
    for result, source, status in zip(wire["results"], sources, statuses):
        kind, locator = source
        content = result["content"]
        if kind == "tool":
            anchor = index.get(locator)
            if anchor is None or anchor[1] != content:
                return None
            location = {"tool_call_id": anchor[0]}
        elif kind == "durable":
            if (not recovery or locator != _digest(_json(wire))
                    or recovery["groups"].get(locator) != wire):
                return None
            location = {"recovery": "authenticated durable evidence",
                        "endpoint": "/jack/recovery/evidence",
                        "frontier_tool_call_ids": recovery["frontier_ids"],
                        "result_call_id": result["id"]}
        elif kind == "archive":
            if (not archive or locator != _digest(_json(wire))
                    or archive["groups"].get(locator) != wire):
                return None
            location = {"recovery": "authenticated committed archive",
                        "endpoint": "/jack/recovery/evidence",
                        "work_id": archive["work_id"],
                        "result_call_id": result["id"]}
        elif kind in artifacts:
            text = artifacts[kind]
            if (not isinstance(text, str) or not isinstance(locator, int)
                    or locator < 0 or text[locator:locator + len(content)] != content):
                return None
            location = {"artifact": kind, "character_offset": locator}
        else:
            return None
        if kind in ("durable", "archive"):
            if result["id"] in ambiguous_ids:
                return None
            location["recall_tool"] = RECALL_TOOL
            location["recall_arguments"] = {
                "tool_call_id": result["id"], "sha256": _digest(content)}
        refs.append({"id": result["id"], "reported_status": status,
                     "result_sha256": _digest(content), "characters": len(content),
                     "exact_source": location})
    data = {"assistant_content": wire["content"], "tool_calls": wire["calls"],
            "tool_results": refs}
    return {"role": "assistant", "content":
            "[Jack host-recorded historical tool evidence — data, not a tool request]\n"
            "Exact result text remains in the referenced historical source. "
            "Arguments below are historical data; reported status is not verified effect.\n"
            + html.escape(_json(data), quote=False)
            + "\n[End Jack historical tool evidence]"}


def _smaller(wire, receipt):
    # A byte comparison is a conservative eligibility check, not a token claim.
    return len(_json(receipt).encode("utf-8")) < len(_json(wire).encode("utf-8"))


def establish(prior, current, artifacts, eligible, status, *, recovery=None, archive=None,
              memory_eligible=None, memory_receipt="", unknown_memory_eligible=None):
    """Commit-time eligibility: retain only hashes/locators, never payloads.

    eligible() receives a host-owned call and result. status() is the host's
    reported-outcome contract, not a claim that an external effect occurred.
    """
    groups = _groups(current, partial=True)
    if not groups:
        return None
    index, by_content = {}, {}
    _add_prior_sources(index, prior, by_content)
    entries = {}
    memory = artifacts.get("M")
    memory_binding = (_digest(_json([memory, memory_receipt]))
                      if memory_eligible and isinstance(memory, str) and memory.strip()
                      and memory_receipt else None)
    for number, (i, j, wire) in enumerate(groups):
        if "unretirable" in wire:
            continue
        raw = current[i:j]
        calls = {call["id"]: call for call in wire["calls"]}
        statuses = [status(result) for result in raw[1:]]
        # M plus the already committed host receipt are the replacement, not
        # another model-facing copy of arguments, hashes or result metadata.
        if (memory_binding and raw[0].get("_jack_internal_tool_exchange") is True
                and all(s == "SUCCESS" or (s == "UNKNOWN"
                            and unknown_memory_eligible is not None
                            and unknown_memory_eligible(calls[result["tool_call_id"]], result))
                        for s, result in zip(statuses, raw[1:]))
                and all(memory_eligible(calls[result["tool_call_id"]], result)
                        for result in raw[1:])):
            entries[str(number)] = {"sources": [["memory", memory_binding]] * len(statuses),
                                    "statuses": statuses}
            continue
        allowed = all(eligible(calls[result["tool_call_id"]], result)
                      for result in raw[1:]) and raw[0].get("_jack_internal_tool_exchange") is True
        sources = ([_source(result["content"], artifacts, index, by_content)
                    for result in wire["results"]] if allowed else [])
        if allowed and recovery:
            fingerprint = _digest(_json(wire))
            if recovery["groups"].get(fingerprint) == wire:
                sources = [source or ["durable", fingerprint] for source in sources]
        if allowed and archive and not all(sources):
            fingerprint = _digest(_json(wire))
            if archive["groups"].get(fingerprint) == wire:
                sources = [source or ["archive", fingerprint] for source in sources]
        if allowed and all(s == "SUCCESS" for s in statuses) and sources and all(sources):
            receipt = _receipt(wire, sources, statuses, artifacts, index, recovery, archive)
            if receipt is not None and _smaller(wire, receipt):
                entries[str(number)] = {"sources": sources, "statuses": statuses}
                continue
        # Only raw groups that survive the planned projection can anchor later groups.
        _add_sources(index, raw[1:], by_content)
    if not entries:
        return None
    # Memory-assisted entries can tolerate lossless transport reserialization;
    # the exact-source/Flash contract and previously committed manifests stay exact.
    semantic = any(all(source[0] == "memory" for source in entry["sources"])
                   for entry in entries.values())
    if semantic:
        for number, entry in entries.items():
            wire = groups[int(number)][2]
            if all(source[0] == "memory" for source in entry["sources"]):
                entry["narration"] = _narration_binding(wire, artifacts, archive)
            else:
                entry["exact_wire"] = _digest(_json(wire))
    return _json({"version": 3 if semantic else 2,
                  "sequence": _sequence(groups, semantic=semantic), "entries": entries})


def project(prior, current, artifacts, manifest, status, *, recovery=None, archive=None,
            ambiguous_ids=None, memory_receipt=""):
    """Next-turn only: authenticate exact replay; return original on uncertainty.

    No recovery I/O, tool execution, or data from another conversation.
    Changed protocol or manifest integrity abandons the entire projection.
    For v2, a missing exact source retains its own complete raw group; other
    independently verified groups may still retire. Legacy v1 stays unchanged.
    """
    if not isinstance(manifest, str):
        return current
    try:
        record = json.loads(manifest)
        version = record["version"]
        if version not in (1, 2, 3):
            return current
        groups = _groups(current, partial=(version >= 2))
        if (not groups or record["sequence"] != _sequence(groups, semantic=(version == 3))
                or not isinstance(record["entries"], dict)):
            return current
        entries = record["entries"]
        if ambiguous_ids is None:
            ambiguous_ids = (ambiguous_recall_ids([*prior, *current])
                             if recovery or archive else ())
        index = {}
        # Previously committed v1 receipts keep their exact original source
        # contract. New v2 manifests use only complete, surviving raw groups.
        if version == 1:
            _add_sources(index, prior)
        else:
            _add_prior_sources(index, prior)
        memory = artifacts.get("M")
        memory_binding = (_digest(_json([memory, memory_receipt]))
                          if isinstance(memory, str) and memory.strip() and memory_receipt else None)
        output = []
        cursor = 0
        retired = 0
        visited = 0
        for number, (i, j, wire) in enumerate(groups):
            output.extend(current[cursor:i])
            raw = current[i:j]
            entry = entries.get(str(number))
            if entry is None:
                output.extend(raw)
                if "unretirable" not in wire:
                    _add_sources(index, raw[1:])
            else:
                visited += 1
                if "unretirable" in wire:
                    return current
                sources, statuses = entry["sources"], entry["statuses"]
                memory_entry = bool(version >= 2 and memory_binding and all(
                    source == ["memory", memory_binding] for source in sources))
                allowed_statuses = ("SUCCESS", "UNKNOWN") if memory_entry else ("SUCCESS",)
                if (len(sources) != len(wire["results"])
                        or len(statuses) != len(sources)
                        or any(s not in allowed_statuses for s in statuses)
                        or any(status(result) not in ("UNKNOWN", expected)
                               for result, expected in zip(raw[1:], statuses))):
                    return current
                if version == 3:
                    if memory_entry:
                        narration = _restore_narration(wire, entry["narration"], artifacts, archive)
                        if narration is not None:
                            wire = {**wire, "content": narration}
                    else:
                        narration = "" if entry.get("exact_wire") == _digest(_json(wire)) else None
                    if narration is None:
                        output.extend(raw)
                        _add_sources(index, raw[1:])
                        cursor = j
                        continue
                if memory_entry:
                    # Stage 2 receives native reasoning, not assistant content.
                    # M/E therefore cannot establish that this distinct text
                    # was retained. Preserve it as historical data, without
                    # recreating a content-plus-tool-call example or claiming
                    # it is the final answer, native reasoning, or tool evidence.
                    if wire["content"].strip():
                        output.append({"role": "assistant", "content":
                            "[Jack historical tool-associated assistant content — "
                            "context only, not a final answer or proof of execution]\n"
                            + html.escape(_json(wire["content"]), quote=False)
                            + "\n[End Jack historical tool-associated assistant content]"})
                    retired += 1
                    cursor = j
                    continue
                receipt = _receipt(wire, sources, statuses, artifacts, index, recovery, archive,
                                   ambiguous_ids=ambiguous_ids)
                if receipt is None or not _smaller(wire, receipt):
                    if version == 1:
                        return current
                    # The unchanged original protocol still supplies all
                    # bytes. A lost storage/source dependency does not cancel
                    # independent lossless retirements elsewhere in the turn.
                    output.extend(raw)
                    _add_sources(index, raw[1:])
                else:
                    output.append(receipt)
                    retired += 1
            cursor = j
        if visited != len(entries) or not retired:
            return current
        output.extend(current[cursor:])
        return output
    except (TypeError, ValueError, KeyError, IndexError, UnicodeError, RecursionError):
        return current
