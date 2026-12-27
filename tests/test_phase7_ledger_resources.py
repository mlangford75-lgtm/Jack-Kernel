from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys


def test_phase7_live_ledger_and_exact_credential_resource_containment(tmp_path):
    """Exercise the final Phase-7 authority surfaces in a fresh runtime process."""

    code = r'''
import asyncio
import json
import ntpath
import os

import httpx
import jack_authority_ledger as authority_ledger
import jack_path_policy as path_policy
import jack_kernel as kernel


class FakeClient:
    def __init__(self):
        self.posts = []

    async def post(self, url, **kwargs):
        self.posts.append((url, kwargs))
        request = httpx.Request("POST", url)
        return httpx.Response(
            200,
            request=request,
            json={
                "choices": [
                    {
                        "message": {"role": "assistant", "content": "safe answer"},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {},
            },
        )

    def build_request(self, method, url, **kwargs):
        return httpx.Request(method, url, **kwargs)

    async def send(self, request, *, stream=False):
        return httpx.Response(
            200,
            request=request,
            content=(
                b'data: {"choices":[{"index":0,"delta":{"content":"safe"},'
                b'"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n'
            ),
        )

    async def get(self, url, **kwargs):
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json={"data": [{"id": "test-model"}]},
        )

    async def aclose(self):
        return None


fake = FakeClient()
kernel.BACKEND._client = fake
kernel.BACKEND._resolved_model = "test-model"
kernel.BACKEND._model_metadata_checked = True
kernel._install_bundled_runtime_extensions()

assert kernel._JACK_PHASE7_LEDGER_INSTALLED is True
assert kernel._JACK_CREDENTIAL_RESOURCE_GUARD_INSTALLED is True
assert "jack_phase7_ledger.py" in kernel.RUNTIME_MANIFEST_COMPONENTS
assert "jack_credential_resource_guard.py" in kernel.RUNTIME_MANIFEST_COMPONENTS

ledger = kernel._JACK_AUTHORITY_LEDGER
credential_policy = kernel._JACK_RUNTIME_CREDENTIAL_POLICY
resource_policy = kernel._JACK_CREDENTIAL_RESOURCE_POLICY
runtime_path_policy = kernel._runtime_path_policy()

# Exact credential-resource protection is narrow. It is not a NEVER-root rule,
# and it must not swallow the parent directory or an adjacent harmless file.
jack_resource = next(
    item for item in resource_policy.resources
    if item.resource_id == "resource:jack-config"
)
protected = jack_resource.canonical_path
parent = ntpath.dirname(protected)
adjacent = ntpath.join(parent, "harmless-neighbor.json")

with authority_ledger.live_ledger_scope(ledger):
    protected_decision = path_policy.authorize_represented_path(
        runtime_path_policy,
        protected,
    )
    parent_decision = path_policy.authorize_represented_path(
        runtime_path_policy,
        parent,
    )
    adjacent_decision = path_policy.authorize_represented_path(
        runtime_path_policy,
        adjacent,
    )

assert protected_decision.outcome.value == "DENY_AND_CONTINUE"
assert "exact protected credential resource" in protected_decision.reason
assert parent_decision.outcome.value == "ALLOW"
assert adjacent_decision.outcome.value == "ALLOW"

# The operator-selected Pi configuration can have any filename. Only that
# exact path is protected, alongside the existing default resource.
override = next(item for item in resource_policy.resources
                if item.resource_id == "resource:pi-config-override")
assert any(item.resource_id == "resource:pi-config" for item in resource_policy.resources)
with authority_ledger.live_ledger_scope(ledger):
    assert path_policy.authorize_represented_path(
        runtime_path_policy, override.canonical_path
    ).outcome.value == "DENY_AND_CONTINUE"
    assert path_policy.authorize_represented_path(
        runtime_path_policy, os.path.dirname(override.canonical_path)
    ).outcome.value == "ALLOW"
    assert path_policy.authorize_represented_path(
        runtime_path_policy, os.path.join(os.path.dirname(override.canonical_path), "ordinary.json")
    ).outcome.value == "ALLOW"

# Unknown shell commands remain ambiguous, but a literal credential-resource
# operand must still reach the shared Phase-5/6/7 represented-path authority.
for dialect in ("bash", "powershell"):
    for target, expected in ((protected, "DENY_AND_CONTINUE"), (adjacent, "ALLOW")):
        represented = target.replace(chr(92), "/")
        command = 'unknown-inspector "' + represented + '"'
        with authority_ledger.live_ledger_scope(ledger):
            decision = path_policy.authorize_command_tool_call(
                runtime_path_policy,
                {"function": {"name": dialect, "arguments": json.dumps({"command": command})}},
                command_dialect=dialect,
            )
        assert decision.outcome.value == expected, decision.reason
        if target == protected:
            assert "exact protected credential resource" in decision.reason

# Model-input isolation owns disposition at the client transport seam. The
# backend must preserve the typed interrupt until the public security boundary,
# while the Phase-7 ledger records the original transport fact.
from jack_credential_guard import ProtectedCredentialInterrupt
secret = kernel.CFG.api_key
before_posts = len(fake.posts)

async def blocked_model_input():
    try:
        await kernel.KERNEL.run(
            {
                "messages": [
                    {"role": "user", "content": "credential=" + secret}
                ],
                "stream": False,
            }
        )
    except ProtectedCredentialInterrupt as exc:
        assert exc.match.boundary == "model_input_dispatch"
        assert exc.match.direction == "model_bound"
        assert secret not in str(exc)
        status, code, notice = kernel.public_security_failure(exc)
        assert status == 403 and code == "jack_credential_hard_interrupt"
        assert secret not in notice
        return
    raise AssertionError("expected typed Phase-7 input interrupt")

asyncio.run(blocked_model_input())
assert len(fake.posts) == before_posts

# Private rejected tool proposals are screened before they can become model
# recovery context or an executable call. Check raw values and JSON escapes,
# including a duplicate key whose first value would otherwise be lost.
escaped = "".join("\\u%04x" % ord(ch) for ch in secret)
for raw in (json.dumps({"path": secret}),
            '{"path":"' + escaped + '","path":"ordinary.txt"}'):
    calls = [{"id": "private-call", "type": "function", "function": {
        "name": "read", "arguments": raw}}]
    try:
        kernel._screen_private_tool_recovery(calls)
    except ProtectedCredentialInterrupt as exc:
        assert exc.match.boundary == "private_tool_proposal"
        assert exc.match.direction == "caller_bound"
        assert secret not in str(exc)
    else:
        raise AssertionError("private credential proposal was not blocked")
assert kernel._screen_private_tool_recovery([{"function": {
    "name": "read", "arguments": '{"path":"ordinary.txt"}'}}])

assert ledger.wait_for_projection(timeout=5.0)
records = []
for path in sorted(ledger.records_dir.glob("*.json")):
    records.append(json.loads(path.read_text(encoding="utf-8")))

# The predecessor Phase-6 represented-path record keeps its original meaning:
# the exact config path is otherwise allowed by Phase-4 facts. Phase 7 adds a
# separate deny record rather than rewriting predecessor authority history.
resource_index = next(
    index for index, record in enumerate(records)
    if record["event_type"] == "PROTECTED_CREDENTIAL_RESOURCE_BLOCKED"
)
assert resource_index > 0
predecessor_path = records[resource_index - 1]
assert predecessor_path["event_type"] == "REPRESENTED_PATH_DECISION"
assert predecessor_path["outcome"] == "ALLOW"
resource_record = records[resource_index]
assert resource_record["outcome"] == "DENY_AND_CONTINUE"
assert resource_record["payload"] == {"resource_id": "resource:jack-config"}

credential_records = [
    record for record in records
    if record["event_type"] == "PROTECTED_CREDENTIAL_MATCH"
    and record["boundary"] == "model_input_dispatch"
]
assert credential_records
assert credential_records[-1]["outcome"] == "HARD_INTERRUPT"
assert credential_records[-1]["payload"]["boundary"] == "model_input_dispatch"
assert credential_records[-1]["payload"]["direction"] == "model_bound"
private_records = [record for record in records
                   if record["event_type"] == "PROTECTED_CREDENTIAL_MATCH"
                   and record["boundary"] == "private_tool_proposal"]
assert len(private_records) == 2
assert all(record["outcome"] == "HARD_INTERRUPT"
           and record["payload"]["direction"] == "caller_bound"
           for record in private_records)

# Neither credential bytes nor protected absolute resource paths belong in the
# Phase-7 ledger payload/projection.
serialized = "\n".join(json.dumps(record, sort_keys=True) for record in records)
for item in credential_policy.credentials:
    assert item.value not in serialized
assert protected not in serialized
assert override.canonical_path not in serialized
assert any(record["event_type"] == "PROTECTED_CREDENTIAL_RESOURCE_BLOCKED"
           and record["payload"] == {"resource_id": "resource:pi-config-override"}
           for record in records)

ledger.close()
'''

    env = dict(os.environ)
    home = tmp_path / "home"
    appdata = tmp_path / "appdata"
    env.update(
        {
            "HOME": str(home),
            "USERPROFILE": str(home),
            "APPDATA": str(appdata),
            "JACK_PI_CONTROL_CONFIG": str(tmp_path / "custom-pi" / "connection.json"),
            "JACK_RUNTIME_ID": "phase7-final-runtime",
            "JACK_LANE_ID": "phase7-final-lane",
            "JACK_API_KEY": "phase7-final-jack-secret-12345",
            "JACK_BACKEND_API_KEY": "phase7-final-backend-secret-67890",
            "JACK_BACKEND_AUTH_MODE": "bearer",
            "JACK_BACKEND_MODEL": "test-model",
            "JACK_BACKEND_PROFILE": "custom",
            "JACK_REASONING_LEVEL": "off",
            "JACK_FORENSIC_ARCHIVE_MODE": "off",
            "JACK_CANARY_POLICY_JSON": "",
            "JACK_PATH_POLICY_JSON": "",
            "JACK_AUTHORITY_LEDGER_DIR": str(tmp_path / "ledger"),
        }
    )

    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=Path(__file__).resolve().parents[1],
        env=env,
        capture_output=True,
        text=True,
        timeout=45,
        check=False,
    )
    assert result.returncode == 0, result.stdout + "\n" + result.stderr


def test_tool_evidence_http_release_preserves_exact_safe_evidence_and_withholds_protected_data(tmp_path):
    """Exercise the real endpoint with installed policy and temporary Pi JSONL."""
    code = r'''
import json
import os
from pathlib import Path
from fastapi.testclient import TestClient

import jack_kernel as jk
import jack_phase10_canary_enforcement as canary_gate
import jack_phase10_credential_enforcement as credential_gate

secret = jk.CFG.api_key
canary = "SYNTHETIC-CANARY-FULL-VALUE-9981"
jk._install_bundled_runtime_extensions()
canary_gate.install(jk)
credential_gate.install(jk)
source = Path(os.environ["JACK_AUTHORITY_LEDGER_DIR"]).parent / "pi-session.jsonl"
cases = {
    "safe": "Exact safe tool evidence.",
    "protected": "prefix " + secret + " suffix",
    "fragment": "prefix " + canary[:12] + " suffix",
}
source.write_text("\n".join(json.dumps({
    "type": "message",
    "message": {"role": "toolResult", "toolCallId": key, "toolName": "read",
                "content": [{"type": "text", "text": value}]}
}) for key, value in cases.items()) + "\n", encoding="utf-8")
jk._pi_session_roots = lambda: [source]

headers = {"Authorization": "Bearer " + secret}
client = TestClient(jk.APP)
safe = jk.recover_pi_tool_evidence("safe")
assert safe["result"] == cases["safe"]
assert safe["session_file"] == str(source)
response = client.get("/jack/tool-evidence/safe", headers=headers, params={"sha256": safe["result_sha256"]})
assert response.status_code == 200, response.text
released = response.json()
assert released["result"] == safe["result"]
assert released["result_sha256"] == safe["result_sha256"]
assert released["host_generated"] is True
assert released["status"] == "ok"
assert released["recovery_mode"] == "exact_tool_call_id"
assert "session_file" not in released

# The authenticated task endpoint releases its own host-owned classification.
task_evidence = {
    "status": "evidence_only",
    "recovery_mode": "authenticated_interrupted_task",
    "generation_authority": False,
    "frozen_answer": "Exact frozen answer.\n",
    "evidence": [{"content": cases["safe"], "reported_outcome": "UNKNOWN"}],
}
async def recover_task(messages):
    return task_evidence

jk.KERNEL._recover_interrupted_task_evidence = recover_task
body = {"messages": [{"role": "user", "content": "Recover task evidence."}]}
response = client.post("/jack/recovery/evidence", headers=headers, json=body)
assert response.status_code == 200, response.text
assert response.json() == task_evidence, response.text
assert client.post("/jack/recovery/evidence", json=body).status_code == 401
for key in ("protected", "fragment"):
    task_evidence["evidence"][0]["content"] = cases[key]
    response = client.post("/jack/recovery/evidence", headers=headers, json=body)
    assert response.status_code == 403, response.text
    assert secret not in response.text and canary[:12] not in response.text
assert str(source) not in response.text

for key in ("protected", "fragment"):
    response = client.get("/jack/tool-evidence/" + key, headers=headers)
    assert response.status_code == 403, response.text
    assert secret not in response.text and canary[:12] not in response.text
    assert jk.recover_pi_tool_evidence(key)["result"] == cases[key]

assert client.get("/jack/tool-evidence/safe").status_code == 401
missing = client.get("/jack/tool-evidence/" + secret, headers=headers)
assert missing.status_code == 404 and secret not in missing.text
wrong = client.get("/jack/tool-evidence/safe", headers=headers, params={"sha256": "0" * 64})
assert wrong.status_code == 404
jk._JACK_AUTHORITY_LEDGER.close()
'''
    env = dict(os.environ)
    env.update({
        "HOME": str(tmp_path / "home"),
        "USERPROFILE": str(tmp_path / "home"),
        "APPDATA": str(tmp_path / "appdata"),
        "JACK_API_KEY": "synthetic-evidence-credential-3279",
        "JACK_BACKEND_MODEL": "test-model",
        "JACK_BACKEND_PROFILE": "custom",
        "JACK_REASONING_LEVEL": "off",
        "JACK_FORENSIC_ARCHIVE_MODE": "off",
        "JACK_CANARY_POLICY_JSON": '{"version":1,"sensitivity_percent":25,"patterns":[{"id":"custom:evidence","tier":"B","value":"SYNTHETIC-CANARY-FULL-VALUE-9981"}]}',
        "JACK_AUTHORITY_LEDGER_DIR": str(tmp_path / "ledger"),
    })
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=Path(__file__).resolve().parents[1],
        env=env, capture_output=True, text=True, timeout=30, check=False,
    )
    assert result.returncode == 0, result.stdout + "\n" + result.stderr
