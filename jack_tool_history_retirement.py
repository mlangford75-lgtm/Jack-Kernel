"""K8 lossless completed-turn tool retirement.

Pure projection helpers: no filesystem, inference, execution, or new authority.
A durable turn commit owns the manifest. A later caller replay must reproduce
the exact ordered protocol and its lossless sources before anything is retired.
Unique results without an authorized durable source, non-text media, ambiguous
groups and uncertain effects remain raw.
"""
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


def _known_fields(message, allowed):
    return all(isinstance(k, str) and
               (k.startswith("_jack_") or k in allowed or k in _REASONING)
               for k in message)


def _groups(messages):
    """Return all complete, ordered text protocol groups, or no safe projection.

    Normalize only absent/empty assistant narration and an optional redundant
    result name. Preserve exact argument strings, call IDs, result text and
    return order. No fuzzy matching or name-based recoverability assumptions.
    """
    groups = []
    seen = set()
    i = 0
    while i < len(messages):
        item = messages[i]
        if not isinstance(item, dict):
            return None
        if item.get("role") != "tool" and not item.get("tool_calls"):
            i += 1
            continue
        if (item.get("role") != "assistant" or not item.get("tool_calls")
                or not _known_fields(item, {"role", "content", "tool_calls"})):
            return None
        narration = item.get("content")
        if narration is None:
            narration = ""
        if not isinstance(narration, str):
            return None
        calls = item["tool_calls"]
        if not isinstance(calls, list):
            return None
        names = {}
        for call in calls:
            if (not isinstance(call, dict) or set(call) != {"id", "type", "function"}
                    or call["type"] != "function" or not isinstance(call["id"], str)
                    or not call["id"] or call["id"] in seen):
                return None
            fn = call["function"]
            if (not isinstance(fn, dict) or set(fn) != {"name", "arguments"}
                    or not isinstance(fn["name"], str) or not fn["name"]
                    or not isinstance(fn["arguments"], str)):
                return None
            names[call["id"]] = fn["name"]
            seen.add(call["id"])
        j = i + 1
        results = []
        returned = set()
        while j < len(messages):
            result = messages[j]
            if not isinstance(result, dict) or result.get("role") != "tool":
                break
            ident = result.get("tool_call_id")
            if (not isinstance(ident, str) or ident not in names or ident in returned
                    or not isinstance(result.get("content"), str)
                    or result.get("name") not in (None, names[ident])
                    or not _known_fields(result, {"role", "tool_call_id", "name",
                                                  "content"} | _OUTCOMES)):
                return None
            returned.add(ident)
            results.append({"id": ident, "content": result["content"]})
            j += 1
        if returned != set(names):
            return None
        wire = {"content": narration, "calls": calls, "results": results}
        groups.append((i, j, wire))
        i = j
    return groups


def _sequence(groups):
    return _digest(_json([_digest(_json(wire)) for _, _, wire in groups]))


def _add_sources(index, messages):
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


def _source(content, artifacts, index, by_content):
    if not content:
        return None
    for kind, value in artifacts.items():
        if isinstance(value, str):
            offset = value.find(content)
            if offset >= 0:
                return [kind, offset]
    for key in by_content.get(_digest(content), ()):
        anchor = index.get(key)
        if anchor is not None and anchor[1] == content:
            return ["tool", key]
    return None


def _index_content(index):
    result = {}
    for key, anchor in index.items():
        if anchor is not None:
            result.setdefault(_digest(anchor[1]), []).append(key)
    return result


def recovery_frontier(messages):
    groups = _groups(messages)
    return groups[-1][2]["calls"] if groups else None


def verified_recovery(current, accepted, frontier_calls, status):
    """Construct an ephemeral exact-group index from verified host-owned readback.

    The caller must separately authenticate the durable owner, U and frontier.
    Only text groups whose whole original protocol and reported successful
    results match can be recovered. Never store this index in the manifest.
    """
    incoming = _groups(current)
    stored = _groups(accepted)
    if not incoming or not stored or not frontier_calls:
        return None
    if incoming[-1][2]["calls"] != frontier_calls or stored[-1][2]["calls"] != frontier_calls:
        return None
    by_hash = {}
    for i, j, wire in stored:
        if all(item.get("_jack_internal_tool_exchange") is True
               and status(item) == "SUCCESS" for item in accepted[i + 1:j]):
            by_hash[_digest(_json(wire))] = wire
    return {"groups": by_hash, "frontier_ids": [call["id"] for call in frontier_calls]}


def uses_durable(manifest):
    if not isinstance(manifest, str):
        return False
    try:
        return any(source[0] == "durable"
                   for entry in json.loads(manifest)["entries"].values()
                   for source in entry["sources"])
    except (TypeError, ValueError, KeyError, AttributeError, IndexError):
        return False


def _receipt(wire, sources, statuses, artifacts, index, recovery=None):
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
        elif kind in artifacts:
            text = artifacts[kind]
            if (not isinstance(text, str) or not isinstance(locator, int)
                    or locator < 0 or text[locator:locator + len(content)] != content):
                return None
            location = {"artifact": kind, "character_offset": locator}
        else:
            return None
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


def establish(prior, current, artifacts, eligible, status, *, recovery=None):
    """Commit-time eligibility: retain only hashes/locators, never payloads.

    eligible() receives a host-owned call and result. status() is the host's
    reported-outcome contract, not a claim that an external effect occurred.
    """
    groups = _groups(current)
    if not groups:
        return None
    index = {}
    _add_sources(index, prior)
    by_content = _index_content(index)
    entries = {}
    for number, (i, j, wire) in enumerate(groups):
        raw = current[i:j]
        calls = {call["id"]: call for call in wire["calls"]}
        statuses = [status(result) for result in raw[1:]]
        allowed = all(eligible(calls[result["tool_call_id"]], result)
                      for result in raw[1:]) and raw[0].get("_jack_internal_tool_exchange") is True
        sources = ([_source(result["content"], artifacts, index, by_content)
                    for result in wire["results"]] if allowed else [])
        if allowed and recovery:
            fingerprint = _digest(_json(wire))
            if recovery["groups"].get(fingerprint) == wire:
                sources = [source or ["durable", fingerprint] for source in sources]
        if allowed and all(s == "SUCCESS" for s in statuses) and sources and all(sources):
            receipt = _receipt(wire, sources, statuses, artifacts, index, recovery)
            if receipt is not None and _smaller(wire, receipt):
                entries[str(number)] = {"sources": sources, "statuses": statuses}
                continue
        # Only raw groups that survive the planned projection can anchor later groups.
        _add_sources(index, raw[1:])
        by_content = _index_content(index)
    if not entries:
        return None
    return _json({"version": 1, "sequence": _sequence(groups), "entries": entries})


def project(prior, current, artifacts, manifest, status, *, recovery=None):
    """Next-turn only: authenticate exact replay; return original on uncertainty.

    No recovery I/O, tool execution, or data from another conversation.
    Missing sources or protocol mismatches abandon the whole turn's retirement.
    """
    if not isinstance(manifest, str):
        return current
    try:
        record = json.loads(manifest)
        groups = _groups(current)
        if (not groups or record["version"] != 1
                or record["sequence"] != _sequence(groups)
                or not isinstance(record["entries"], dict)):
            return current
        entries = record["entries"]
        index = {}
        _add_sources(index, prior)
        output = []
        cursor = 0
        retired = 0
        for number, (i, j, wire) in enumerate(groups):
            output.extend(current[cursor:i])
            raw = current[i:j]
            entry = entries.get(str(number))
            if entry is None:
                output.extend(raw)
                _add_sources(index, raw[1:])
            else:
                sources, statuses = entry["sources"], entry["statuses"]
                if (len(sources) != len(wire["results"])
                        or len(statuses) != len(sources)
                        or any(s != "SUCCESS" for s in statuses)
                        or any(status(result) not in ("UNKNOWN", expected)
                               for result, expected in zip(raw[1:], statuses))):
                    return current
                receipt = _receipt(wire, sources, statuses, artifacts, index, recovery)
                if receipt is None or not _smaller(wire, receipt):
                    return current
                output.append(receipt)
                retired += 1
            cursor = j
        if retired != len(entries):
            return current
        output.extend(current[cursor:])
        return output
    except (TypeError, ValueError, KeyError, IndexError, UnicodeError, RecursionError):
        return current
