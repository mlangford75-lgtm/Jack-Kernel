import asyncio
import importlib.util
import json
import os
import sys
import uuid
from pathlib import Path

os.environ["JACK_REASONING_LEVEL"] = "agentic"
os.environ["JACK_BACKEND_MODEL"] = "test-model"
os.environ["JACK_FORENSIC_ARCHIVE_MODE"] = "off"
SRC = Path(__file__).resolve().parents[1] / "jack_kernel.py"
name = "jack_retry_" + uuid.uuid4().hex
spec = importlib.util.spec_from_file_location(name, SRC)
m = importlib.util.module_from_spec(spec)
sys.modules[name] = m
spec.loader.exec_module(m)


class Response:
    def __init__(self, status, text="", lines=None, data=None):
        self.status_code = status
        self.text = text
        self.lines = lines or []
        self.data = data

    def json(self):
        return self.data

    async def aread(self):
        return self.text.encode()

    async def aclose(self):
        return None

    async def aiter_lines(self):
        for line in self.lines:
            yield line


class Client:
    def __init__(self):
        self.posts = 0
        self.sends = 0

    async def post(self, *args, **kwargs):
        self.posts += 1
        if self.posts == 1:
            return Response(500, "synthetic 500")
        return Response(200, data={"choices": [{"message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}], "usage": {}})

    def build_request(self, *args, **kwargs):
        return object()

    async def send(self, request, stream=False):
        self.sends += 1
        if self.sends == 1:
            return Response(500, "synthetic 500")
        payload = {"choices": [{"delta": {"content": "ok"}, "finish_reason": "stop"}]}
        return Response(200, lines=["data: " + json.dumps(payload), "data: [DONE]"])

    async def aclose(self):
        return None


async def main():
    backend = m.OpenAICompatibleBackend(m.CFG)
    client = Client()
    backend._client = client
    backend._resolved_model = "test-model"
    backend._model_metadata_checked = True

    data = await backend.chat(messages=[{"role": "user", "content": "x"}], secondary_system="", profile=m.STAGES["extended_initial"])
    assert data["choices"][0]["message"]["content"] == "ok"
    assert client.posts == 2

    chunks = [chunk async for chunk in backend.chat_stream(messages=[{"role": "user", "content": "x"}], secondary_system="", profile=m.STAGES["extended_initial"])]
    assert chunks
    assert client.sends == 2
    print("Jack Kernel initial HTTP 5xx retry tests: PASS")


if __name__ == "__main__":
    asyncio.run(main())


def test_backend_errors_are_explicit_in_both_transports():
    import httpx
    import pytest

    class Disconnected(Client):
        async def post(self, *args, **kwargs):
            raise httpx.ConnectError("synthetic connection failure")
        async def send(self, request, stream=False):
            raise httpx.ConnectError("synthetic connection failure")

    class ErrorEnvelope(Client):
        async def post(self, *args, **kwargs):
            return Response(200, data={"error": {"message": "synthetic error"}})
        async def send(self, request, stream=False):
            return Response(200, lines=['data: {"error":{"message":"synthetic error"}}', ''])

    async def run():
        backend = m.OpenAICompatibleBackend(m.CFG)
        backend._resolved_model = "test-model"
        backend._model_metadata_checked = True
        args = dict(messages=[{"role": "user", "content": "x"}],
                    secondary_system="", profile=m.STAGES["extended_initial"])
        for client, expected in ((Disconnected(), "connection failed"), (ErrorEnvelope(), "reported")):
            backend._client = client
            with pytest.raises(m.HTTPException, match=expected) as ordinary:
                await backend.chat(**args)
            assert ordinary.value.status_code == 502
            with pytest.raises(m.HTTPException, match=expected) as streamed:
                async for _ in backend.chat_stream(**args):
                    pass
            assert streamed.value.status_code == 502
    asyncio.run(run())


def test_optional_backend_rejection_must_identify_exact_field():
    payload = {"id_slot": 1, "stream_options": {"include_usage": True}, "min_p": 0.0}
    check = m._rejected_optional_backend_fields
    assert check("Unknown model", payload) == ()
    assert check("unsupported tool_choice", payload) == ()
    assert check("unsupported request; id_slot=1", payload) == ()
    assert check("unknown parameter 'id_slot'", payload) == ("id_slot",)
    assert check("stream_options is not supported", payload) == ("stream_options",)
    assert check('{"error":{"param":"min_p","code":"unknown_parameter"}}', payload) == ("min_p",)
    assert check("min_p is unsupported", {**payload, "min_p": 0.05}) == ()
    assert check("unknown parameter min_p_override", payload) == ()
    assert check("unsupported min_p and stream_options", payload) == ("min_p", "stream_options")
    assert check("Unknown parameters: 'id_slot', 'min_p', and 'stream_options'.", payload) == (
        "id_slot", "min_p", "stream_options")
    assert check("id_slot and stream_options are not supported", payload) == ("id_slot", "stream_options")
    assert check("unsupported min_p and stream_options", {**payload, "min_p": 0.05}) == ("stream_options",)
    assert check("unsupported id_slot and stream_options=1", payload) == ("id_slot",)
    assert check("unsupported request; id_slot and stream_options", payload) == ()


def test_optional_retries_preserve_other_fields_in_both_transports(monkeypatch):
    import copy
    from types import SimpleNamespace
    import pytest

    class SelectiveClient(Client):
        def __init__(self, responses):
            super().__init__()
            self.responses = list(responses)
            self.requests = []

        def reply(self, payload, streamed):
            self.requests.append(copy.deepcopy(payload))
            if self.responses:
                return Response(400, self.responses.pop(0))
            if streamed:
                return Response(200, lines=['data: {"choices":[{"delta":{"content":"ok"},"finish_reason":"stop"}]}',
                                            "", "data: [DONE]", ""])
            return Response(200, data={"choices":[{"message":{"content":"ok"},"finish_reason":"stop"}]})

        async def post(self, *args, **kwargs):
            return self.reply(kwargs["json"], False)

        def build_request(self, *args, **kwargs):
            return kwargs["json"]

        async def send(self, request, stream=False):
            return self.reply(request, True)

    async def run():
        backend = m.OpenAICompatibleBackend(m.CFG)
        backend._resolved_model = "test-model"
        backend._model_metadata_checked = True
        payload = {"id_slot": 1, "min_p": 0.0, "stream_options": {"include_usage": True},
                   "messages": [{"role":"user","content":"unchanged"}], "temperature": 0.7}
        primary = backend.cfg.backend_base_url.rstrip("/")
        decision = SimpleNamespace(base_url=primary, primary_base_url=primary,
                                   alternate_endpoint=False)
        monkeypatch.setattr(backend, "_build_stage_request", lambda **_: (copy.deepcopy(payload), decision))
        disabled = []
        monkeypatch.setattr(backend._cache_router, "disable_unsupported_hint", lambda: disabled.append(True))
        args = dict(messages=[], secondary_system="", profile=m.STAGES["extended_initial"])
        async def invoke(streamed):
            if streamed:
                return [chunk async for chunk in backend.chat_stream(**args)]
            return await backend.chat(**args)
        for streamed in (False, True):
            disabled.clear()
            client = SelectiveClient(["unsupported parameter id_slot", "unknown field min_p"])
            backend._client = client
            await invoke(streamed)
            assert client.requests == [payload,
                {k:v for k,v in payload.items() if k != "id_slot"},
                {k:v for k,v in payload.items() if k not in {"id_slot", "min_p"}}]
            assert disabled == [True]
            disabled.clear()
            backend._client = client = SelectiveClient(["unsupported id_slot and stream_options"])
            await invoke(streamed)
            assert client.requests == [payload, {k:v for k,v in payload.items()
                                               if k not in {"id_slot", "stream_options"}}]
            assert disabled == [True]
            disabled.clear()
            backend._client = client = SelectiveClient(["unknown model"])
            with pytest.raises(m.HTTPException):
                await invoke(streamed)
            assert client.requests == [payload]
            assert disabled == []
            payload["min_p"] = 0.05
            backend._client = client = SelectiveClient(["unsupported parameter min_p"])
            with pytest.raises(m.HTTPException):
                await invoke(streamed)
            assert client.requests == [payload]
            payload["min_p"] = 0.0
    asyncio.run(run())


def test_audit_auxiliary_auth_rejection_falls_back_without_leaking_credentials(monkeypatch):
    import httpx
    from types import SimpleNamespace

    async def run():
        for streamed in (False, True):
            backend = m.OpenAICompatibleBackend(m.CFG)
            await backend._client.aclose()
            primary = backend.cfg.backend_base_url.rstrip("/")
            aux = "http://aux.invalid/v1"
            seen = []
            def reply(request):
                seen.append(request)
                if request.url.host == "aux.invalid":
                    return httpx.Response(401, text="authentication required")
                if streamed:
                    return httpx.Response(200, text='data: {"choices":[{"delta":{"content":"ok"},"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n')
                return httpx.Response(200, json={"choices":[{"message":{"content":"ok"},"finish_reason":"stop"}]})
            backend._client = httpx.AsyncClient(
                transport=httpx.MockTransport(reply),
                headers={"X-Default-Secret": "synthetic-default"},
            )
            backend._headers = lambda: {"Content-Type": "application/json",
                                        "Authorization": "Bearer synthetic",
                                        "X-Secret": "synthetic"}
            backend._resolved_model = "test-model"
            backend._model_metadata_checked = True
            payload = {"messages": [{"role": "user", "content": "preserve"}], "stream": streamed}
            decision = SimpleNamespace(base_url=aux, primary_base_url=primary, alternate_endpoint=True)
            monkeypatch.setattr(backend, "_build_stage_request", lambda **_: (dict(payload), decision))
            args = dict(messages=payload["messages"], secondary_system="", profile=m.STAGES["extended_initial"])
            meter = m.GenerationBudgetMonitor()
            meter.begin("extended_initial", True)
            # No qualified controls: ordinary auxiliary fallback is allowed.
            token = m._DYNAMIC_REASONING_TURN.set(meter)
            preparations = []
            prepare = meter.prepare_request

            async def tracked_prepare(wire, history):
                preparations.append((json.loads(json.dumps(wire)), history))
                return await prepare(wire, history)

            monkeypatch.setattr(meter, "prepare_request", tracked_prepare)
            try:
                if streamed:
                    assert [chunk async for chunk in backend.chat_stream(**args)]
                else:
                    assert (await backend.chat(**args))["choices"][0]["message"]["content"] == "ok"
                assert len(seen) == 2
                assert seen[0].url.host == "aux.invalid"
                for name in ("authorization", "x-secret", "x-default-secret", "cookie"):
                    assert name not in seen[0].headers
                assert seen[1].headers["authorization"] == "Bearer synthetic"
                assert seen[1].headers["x-secret"] == "synthetic"
                assert json.loads(seen[0].content) == json.loads(seen[1].content) == payload
                assert preparations == [(payload, args["messages"])]
                # First dispatch with qualified primary controls must not use
                # an auxiliary endpoint whose accounting is unqualified.
                seen.clear()
                preparations.clear()
                meter.context = 8192
                meter.reasoning_limit = 300
                meter.output_limit = 400
                async def measure(wire, stage, history, nominal):
                    assert wire == payload
                    assert history is args["messages"]
                    return m.RequestMeasurement(100, 1, 1)
                def encode(wire, budget):
                    return dict(wire, test_reasoning=budget.reasoning, test_output=budget.output)
                meter._controls = SimpleNamespace(measure=measure, encode=encode)
                ledger = meter.accounting
                if streamed:
                    assert [chunk async for chunk in backend.chat_stream(**args)]
                else:
                    assert (await backend.chat(**args))["choices"][0]["message"]["content"] == "ok"
                assert len(seen) == 1 and seen[0].url.host != "aux.invalid"
                wire = json.loads(seen[0].content)
                assert wire["test_reasoning"] == 300 and wire["test_output"] == 400
                assert wire["messages"] == payload["messages"]
                assert preparations == [(payload, args["messages"])]
                assert meter.accounting is ledger
            finally:
                m._DYNAMIC_REASONING_TURN.reset(token)
                await backend.close()
    asyncio.run(run())


def test_omni_vision_projection_preserves_canonical_tool_evidence():
    import copy
    image = {"type": "image_url", "image_url": {"url": "data:image/png;base64,AAAA"}}
    history = [
        {"role": "user", "content": "inspect"},
        {"role": "assistant", "content": "", "tool_calls": [
            {"id": "c1", "type": "function", "function": {"name": "view", "arguments": "{}"}}]},
        {"role": "tool", "tool_call_id": "c1", "content": [
            {"type": "text", "text": "image metadata"}, image]},
    ]
    original = copy.deepcopy(history)
    projected = m._without_unsupported_vision(history)
    assert history == original
    assert projected[1] == original[1]
    assert projected[2]["role"] == "tool"
    assert projected[2]["tool_call_id"] == "c1"
    assert "image metadata" in projected[2]["content"]
    assert "do not claim visual inspection" in projected[2]["content"]
    assert "base64" not in projected[2]["content"]
    assert m._without_unsupported_vision(projected) is projected
    assert m._project_tool_images_for_chat_completions(history)[-1]["content"][-1] == image


def test_omni_vision_retry_is_bounded_and_only_for_explicit_capability_rejection(monkeypatch):
    import copy
    from types import SimpleNamespace
    import pytest

    class VisionClient(Client):
        def __init__(self, rejection):
            self.rejection = rejection
            self.requests = []

        def reply(self, payload, streamed):
            self.requests.append(copy.deepcopy(payload))
            if len(self.requests) == 1:
                return Response(400, self.rejection)
            if streamed:
                return Response(200, lines=[
                    'data: {"choices":[{"delta":{"content":"ok"},"finish_reason":"stop"}]}',
                    "", "data: [DONE]", ""])
            return Response(200, data={"choices": [
                {"message": {"content": "ok"}, "finish_reason": "stop"}]})

        async def post(self, *args, **kwargs):
            return self.reply(kwargs["json"], False)

        def build_request(self, *args, **kwargs):
            return kwargs["json"]

        async def send(self, request, stream=False):
            return self.reply(request, True)

    async def run():
        backend = m.OpenAICompatibleBackend(m.CFG)
        backend._resolved_model = "test-model"
        backend._model_metadata_checked = True
        primary = backend.cfg.backend_base_url.rstrip("/")
        decision = SimpleNamespace(base_url=primary, primary_base_url=primary,
                                   alternate_endpoint=False)
        payload = {"model": "test-model", "messages": [{"role": "user", "content": [
            {"type": "text", "text": "inspect this"},
            {"type": "image_url", "image_url": {"url": "data:image/png;base64,AAAA"}}]}],
            "temperature": 0.7}
        monkeypatch.setattr(backend, "_build_stage_request", lambda **_: (copy.deepcopy(payload), decision))
        args = dict(messages=[], secondary_system="", profile=m.STAGES["extended_initial"])
        async def invoke(streamed):
            if streamed:
                return [chunk async for chunk in backend.chat_stream(**args)]
            return await backend.chat(**args)

        for streamed in (False, True):
            client = VisionClient('{"error":{"code":"unsupported_image_input"}}')
            backend._client = client
            await invoke(streamed)
            assert len(client.requests) == 2
            assert client.requests[0] == payload
            expected = {**payload, "messages": m._without_unsupported_vision(payload["messages"])}
            assert client.requests[1] == expected
            for error in ("Invalid image encoding", "Unknown model", "Authentication required"):
                client = VisionClient(error)
                backend._client = client
                with pytest.raises(m.HTTPException):
                    await invoke(streamed)
                assert client.requests == [payload]

    asyncio.run(run())


def test_omni_finish_reason_aliases_do_not_invent_success_or_tool_calls():
    normalize = m._normalize_backend_finish_reason
    for reason in ("stop", "STOP", "end_turn", "end_of_turn", "eos", "stop_sequence"):
        assert normalize(reason) == "stop"
    for reason in ("length", "max_tokens", "content_filter", "timeout", "unknown", None):
        assert normalize(reason) == reason
    for reason in ("function_call", "tool_use"):
        assert normalize(reason) == reason
        assert normalize(reason, [{"id": "c"}]) == "tool_calls"


def test_omni_vision_retry_remeasures_qualified_wire_without_renewing_budget(monkeypatch):
    import copy
    from types import SimpleNamespace
    import pytest

    class VisionClient(Client):
        def __init__(self, rejection):
            self.rejection = rejection
            self.requests = []

        def reply(self, payload, streamed):
            self.requests.append(copy.deepcopy(payload))
            if len(self.requests) == 1:
                return Response(400, self.rejection)
            if streamed:
                return Response(200, lines=[
                    'data: {"choices":[{"delta":{"content":"ok"},"finish_reason":"stop"}]}',
                    "", "data: [DONE]", ""])
            return Response(200, data={"choices": [
                {"message": {"content": "ok"}, "finish_reason": "stop"}]})

        async def post(self, *args, **kwargs):
            return self.reply(kwargs["json"], False)

        def build_request(self, *args, **kwargs):
            return kwargs["json"]

        async def send(self, request, stream=False):
            return self.reply(request, True)

    async def run():
        backend = m.OpenAICompatibleBackend(m.CFG)
        backend._resolved_model = "test-model"
        backend._model_metadata_checked = True
        primary = backend.cfg.backend_base_url.rstrip("/")
        decision = SimpleNamespace(base_url=primary, primary_base_url=primary,
                                   alternate_endpoint=False)
        payload = {"model": "test-model", "messages": [{"role": "user", "content": [
            {"type": "text", "text": "inspect"},
            {"type": "image_url", "image_url": {"url": "data:image/png;base64,AAAA"}}]}],
            "temperature": 0.7}
        monkeypatch.setattr(backend, "_build_stage_request", lambda **_: (copy.deepcopy(payload), decision))
        history = copy.deepcopy(payload["messages"])
        args = dict(messages=history, secondary_system="", profile=m.STAGES["extended_initial"])

        async def invoke(streamed):
            if streamed:
                return [chunk async for chunk in backend.chat_stream(**args)]
            return await backend.chat(**args)

        for streamed in (False, True):
            for scenario in ("success", "measurement_unavailable", "unrelated_error"):
                measurements = []

                async def measure(wire, stage, source, nominal):
                    assert source is history
                    assert "test_output" not in wire
                    measurements.append(copy.deepcopy(wire))
                    if len(measurements) == 2 and scenario == "measurement_unavailable":
                        return None
                    return m.RequestMeasurement(100, 1, 1)

                def encode(wire, budget):
                    return dict(wire, test_reasoning=budget.reasoning, test_output=budget.output)

                meter = m.GenerationBudgetMonitor()
                meter.begin("extended_initial", True)
                meter.context = 8192
                meter.reasoning_limit = 300
                meter.output_limit = 400
                meter._controls = SimpleNamespace(measure=measure, encode=encode)
                meter.accounting.reconcile({"completion_tokens": 70,
                    "completion_tokens_details": {"reasoning_tokens": 30}})
                meter.begin("extended_initial", True)
                original_accounting = meter.accounting
                before = (meter.remaining_reasoning(), meter.remaining_output())
                token = m._DYNAMIC_REASONING_TURN.set(meter)
                try:
                    rejection = ('{"error":{"code":"unsupported_image_input"}}'
                                 if scenario != "unrelated_error" else "Unknown model")
                    client = VisionClient(rejection)
                    backend._client = client
                    if scenario == "success":
                        await invoke(streamed)
                        assert len(client.requests) == len(measurements) == 2
                        assert client.requests[1]["messages"] == m._without_unsupported_vision(payload["messages"])
                        assert client.requests[1]["test_reasoning"] == before[0]
                        assert client.requests[1]["test_output"] == before[1]
                    else:
                        with pytest.raises(m.HTTPException):
                            await invoke(streamed)
                        assert len(client.requests) == 1
                        assert len(measurements) == (2 if scenario == "measurement_unavailable" else 1)
                    assert client.requests[0]["test_reasoning"] == before[0]
                    assert client.requests[0]["test_output"] == before[1]
                    assert meter.accounting is original_accounting
                    assert (meter.remaining_reasoning(), meter.remaining_output()) == before
                    assert history == payload["messages"]
                finally:
                    m._DYNAMIC_REASONING_TURN.reset(token)

    asyncio.run(run())


def test_omni_native_json_object_contract_is_request_local_and_verified(monkeypatch, tmp_path):
    import copy
    import pytest

    # Use a real native-profile module rather than changing Agentic's stage
    # flags or replacing its stage prompt with a synthetic native prompt.
    monkeypatch.setenv("JACK_REASONING_LEVEL", "off")
    monkeypatch.setenv("JACK_BACKEND_PROFILE", "custom")
    monkeypatch.setenv("JACK_BACKEND_MODEL", "test-model")
    module_name = "jack_native_json_" + uuid.uuid4().hex
    native_spec = importlib.util.spec_from_file_location(module_name, SRC)
    native = importlib.util.module_from_spec(native_spec)
    monkeypatch.setitem(sys.modules, module_name, native)
    native_spec.loader.exec_module(native)

    class JSONClient(Client):
        def __init__(self, content, reason="stop"):
            self.content = content
            self.reason = reason
            self.requests = []

        def reply(self, payload, streamed):
            self.requests.append(copy.deepcopy(payload))
            if streamed:
                return Response(200, lines=[
                    "data: " + json.dumps({"choices": [{"delta": {
                        "content": self.content}, "finish_reason": self.reason}]}),
                    "", "data: [DONE]", ""])
            return Response(200, data={"choices": [{"message": {
                "role": "assistant", "content": self.content},
                "finish_reason": self.reason}], "usage": {}})

        async def post(self, *args, **kwargs):
            return self.reply(kwargs["json"], False)

        def build_request(self, *args, **kwargs):
            return kwargs["json"]

        async def send(self, request, stream=False):
            return self.reply(request, True)

    async def run():
        kernel = native.KERNEL
        backend = kernel.backend
        backend._resolved_model = "test-model"
        backend._model_metadata_checked = True

        async def refresh():
            return "test-model"

        monkeypatch.setattr(backend, "refresh_loaded_model", refresh)
        body = {"messages": [{"role": "user", "content": "Return a JSON object."}],
                "response_format": {"type": "json_object"}}

        backend._client = JSONClient('{"value":42}')
        result = await kernel.run(body)
        assert result.content == '{"value":42}' and result.finish_reason == "stop"
        assert backend._client.requests[-1]["response_format"] == body["response_format"]
        assert not native._JSON_OBJECT_OUTPUT.get()

        backend._client = JSONClient('{"value":42}')
        wire = b"".join([part async for part in kernel.stream({**body, "stream": True})])
        assert b'"finish_reason": "stop"' in wire
        assert backend._client.requests[-1]["response_format"] == body["response_format"]
        assert not native._JSON_OBJECT_OUTPUT.get()

        for content, reason in (("not JSON", "stop"), ("[42]", "stop"),
                                ('{"value":NaN}', "stop"), ('{"value":42}', "unknown")):
            backend._client = JSONClient(content, reason)
            with pytest.raises(native.HTTPException):
                await kernel.run(body)
            assert not native._JSON_OBJECT_OUTPUT.get()

        backend._client = JSONClient("not JSON")
        chunks = []
        with pytest.raises(native.HTTPException):
            async for part in kernel.stream({**body, "stream": True}):
                chunks.append(part)
        assert b'"finish_reason": "stop"' not in b"".join(chunks)
        assert not native._JSON_OBJECT_OUTPUT.get()

        backend._client = JSONClient("ordinary answer")
        result = await kernel.run({"messages": body["messages"]})
        assert result.content == "ordinary answer"
        assert "response_format" not in backend._client.requests[-1]
        for reason in ("unknown", "content_filter"):
            backend._client = JSONClient("useful partial output", reason)
            incomplete = await kernel.run({"messages": body["messages"]})
            assert incomplete.finish_reason in ("operational_incomplete", "content_filter")
            assert incomplete.content.startswith("useful partial output")
            backend._client = JSONClient("useful partial output", reason)
            wire = b"".join([part async for part in kernel.stream(
                {"messages": body["messages"], "stream": True})])
            assert wire.count(b"useful partial output") == 1
            assert b'"finish_reason": "stop"' not in wire
            assert len(backend._client.requests) == 1
        backend._client = JSONClient('{"value":', "content_filter")
        incomplete = await kernel.run(body)
        assert incomplete.finish_reason == "content_filter" and incomplete.content == '{"value":'

        schema = {"type": "json_schema", "json_schema": {
            "name": "verified_result", "strict": True, "schema": {
                "type": "object", "properties": {
                    "value": {"type": "integer", "minimum": 0, "exclusiveMaximum": 100},
                    "tags": {"type": "array", "maxItems": 2, "items": {"anyOf": [
                        {"$ref": "#/$defs/Tag"}, {"type": "null"}]}}},
                "$defs": {"Tag": {"allOf": [{"type": "string", "minLength": 2, "maxLength": 5},
                    {"oneOf": [{"const": "ok"}, {"const": "other"}]}]}},
                "required": ["value", "tags"], "additionalProperties": False}}}
        structured = {**body, "response_format": schema}
        for streamed in (False, True):
            backend._client = JSONClient('{"value":42,"tags":["ok",null]}')
            if streamed:
                wire = b"".join([part async for part in kernel.stream({**structured, "stream": True})])
                assert b'"finish_reason": "stop"' in wire
            else:
                assert (await kernel.run(structured)).finish_reason == "stop"
            assert backend._client.requests[-1]["response_format"] == schema
            for invalid in ('{"value":true,"tags":[]}', '{"value":42,"tags":[1]}', '{"value":42,"tags":["bad"]}',
                            '{"value":42}', '{"value":42,"tags":[],"extra":1}',
                            '{"value":42,"value":43,"tags":[]}',
                            '{"value":-1,"tags":[]}', '{"value":100,"tags":[]}',
                            '{"value":42,"tags":["ok","ok","ok"]}'):
                backend._client = JSONClient(invalid)
                with pytest.raises(native.HTTPException):
                    if streamed:
                        async for _ in kernel.stream({**structured, "stream": True}):
                            pass
                    else:
                        await kernel.run(structured)
                assert not native._JSON_OBJECT_OUTPUT.get()
        # A native terminal artifact remains evidence-only after the owned
        # tool frontier is retired, on both actual kernel transports.
        from cryptography.fernet import Fernet
        store_path = tmp_path / "native-terminal.sqlite3"
        key = Fernet.generate_key().decode("ascii")
        scope = b"native-terminal-owner"
        kernel._pending_authority._durable = native.DurablePendingStore(
            store_path, key, scope, lambda state: state.get("results") is None
            or not any(item.get("content") == "privacy-ineligible source" for item in state["results"]))
        for streamed, eligible in ((False, True), (True, True), (False, False), (True, False)):
            call = {"id": f"native-terminal-{streamed}-{eligible}", "type": "function",
                    "function": {"name": "read", "arguments": '{"path":"result.json"}'}}
            token = native._JSON_OBJECT_OUTPUT.set(body["response_format"])
            try:
                await kernel._register_stage_tool_resume(
                    stage_key="thesis", history=copy.deepcopy(body["messages"]), secondary_system="",
                    usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
                    tools=None, tool_choice="auto", data={"choices": [{
                        "finish_reason": "tool_calls", "message": {
                            "role": "assistant", "content": "", "tool_calls": [call]}}]})
            finally:
                native._JSON_OBJECT_OUTPUT.reset(token)
            messages = [*body["messages"], {"role": "assistant", "content": "", "tool_calls": [call]},
                        {"role": "tool", "tool_call_id": call["id"],
                         "content": "returned source" if eligible else "privacy-ineligible source"}]
            backend._client = JSONClient('{"value":42}')
            resume = {**body, "messages": messages}
            if streamed:
                wire = b"".join([part async for part in kernel.stream({**resume, "stream": True})])
                assert b'"finish_reason": "stop"' in wire
            else:
                assert (await kernel.run(resume)).content == '{"value":42}'
            observer = native.JackQwenKernel(backend, native.CFG)
            observer._pending_authority._durable = native.DurablePendingStore(
                store_path, key, scope, lambda _: True)
            if eligible:
                recovered = await observer._recover_interrupted_task_evidence(messages[:-1])
                assert recovered["disposition"] == "retired_native_terminal"
                assert recovered["terminal_answer"] == '{"value":42}'
                assert recovered["terminal_finish_reason"] == "stop"
                assert recovered["client_delivery"] == "unknown"
                assert recovered["generation_authority"] is False
                assert recovered["evidence"][-1]["content"] == "returned source"
            else:
                with pytest.raises(native.TaskContinuationUnavailable):
                    await observer._recover_interrupted_task_evidence(messages[:-1])
            with pytest.raises(native.TaskContinuationUnavailable):
                await observer._consume_pending_tool_resume(messages)
            assert not observer._pending_tool_resumes
            assert len(backend._client.requests) == 1
        assert b'{"value":42}' not in store_path.read_bytes()
        for unsupported in ({"$ref": "https://example.invalid/schema"},
                            {"type": "string", "pattern": ".*"},
                            {"$ref": "#/$defs/Missing"}, {"type": "object", "patternProperties": {}}):
            invalid_schema = copy.deepcopy(schema)
            invalid_schema["json_schema"]["schema"]["properties"]["value"] = unsupported
            with pytest.raises(native.HTTPException):
                native.sanitize_agent_request({**body, "response_format": invalid_schema})
        recursive = copy.deepcopy(schema)
        recursive["json_schema"]["schema"]["$defs"]["Tag"] = {"$ref": "#/$defs/Tag"}
        with pytest.raises(native.HTTPException):
            native.sanitize_agent_request({**body, "response_format": recursive})
        # Agentic retains its explicit incompatibility and cannot be
        # silently converted to a native JSON-only response.
        with pytest.raises(m.HTTPException):
            m.sanitize_agent_request(body)

        # The legacy staged research pipeline owns an unwrapped Synthesis
        # answer. Its earlier reasoning stages must never inherit the JSON
        # response format. Exercise actual stage payloads for both transports.
        monkeypatch.setenv("JACK_REASONING_LEVEL", "deep-research")
        research_name = "jack_research_json_" + uuid.uuid4().hex
        research_spec = importlib.util.spec_from_file_location(research_name, SRC)
        research = importlib.util.module_from_spec(research_spec)
        monkeypatch.setitem(sys.modules, research_name, research)
        research_spec.loader.exec_module(research)
        assert research.ULTRA_MODE
        contract = research.sanitize_agent_request(body)["response_format"]
        research_backend = research.KERNEL.backend
        research_backend._resolved_model = "test-model"
        research_backend._model_metadata_checked = True
        monkeypatch.setattr(research_backend, "refresh_loaded_model", refresh)
        token = research._JSON_OBJECT_OUTPUT.set(contract)
        try:
            for stage in ("extended_initial", "extended_reflection", "extended_synthesis"):
                for streamed in (False, True):
                    client = JSONClient('{"value":42}' if stage == "extended_synthesis" else "advisory")
                    research_backend._client = client
                    args = dict(messages=body["messages"], secondary_system="",
                                profile=research.STAGES[stage])
                    if streamed:
                        async for _ in research_backend.chat_stream(**args):
                            pass
                    else:
                        await research_backend.chat(**args)
                    assert client.requests
                    if stage == "extended_synthesis":
                        assert client.requests[-1]["response_format"] == contract
                    else:
                        assert "response_format" not in client.requests[-1]
        finally:
            research._JSON_OBJECT_OUTPUT.reset(token)

    asyncio.run(run())


def test_backend_chat_preserves_owned_security_and_durable_failure():
    from jack_policy_integrity import PolicyIntegrityCompromised, PolicyIntegrityUnavailable
    from jack_credential_guard import ProtectedCredentialInterrupt, CredentialMatch, CredentialClass

    async def run():
        backend = m.OpenAICompatibleBackend(m.CFG)
        backend._resolved_model = "test-model"
        backend._model_metadata_checked = True
        await backend._client.aclose()

        credential = ProtectedCredentialInterrupt(CredentialMatch(
            "synthetic", CredentialClass.JACK_API, "synthetic", "release"))
        for failure in (PolicyIntegrityCompromised(), PolicyIntegrityUnavailable(), credential):
            class Client:
                async def post(self, *args, **kwargs):
                    raise failure
            backend._client = Client()
            try:
                await backend.chat(messages=[{"role": "user", "content": "x"}],
                                   secondary_system="", profile=m.STAGES["extended_initial"])
            except Exception as caught:
                assert caught is failure
            else:
                raise AssertionError("owned failure was suppressed")

        fence = m.DurableContinuationFenceUnavailable()
        def fail_dispatch(*args, **kwargs):
            raise fence
        backend._note_durable_backend_dispatch = fail_dispatch
        try:
            await backend.chat(messages=[{"role": "user", "content": "x"}],
                               secondary_system="", profile=m.STAGES["extended_initial"])
        except m.DurableContinuationFenceUnavailable as caught:
            assert caught is fence
        else:
            raise AssertionError("durable fence was suppressed")

    asyncio.run(run())


def test_llamacpp_live_telemetry_is_optional_and_route_scoped(monkeypatch):
    from dataclasses import replace
    from types import SimpleNamespace
    import pytest

    fields = {"return_progress", "timings_per_token"}
    original = {"messages": [{"role": "user", "content": "unchanged"}],
                "temperature": 0.7, "stream": True}
    packets = [
        {"choices": [], "prompt_progress": {"total": 28, "cache": 0, "processed": 8}},
        *[{"choices": [{"delta": {"content": "x"}, "finish_reason": None}],
           "timings": {"prompt_n": 28, "cache_n": 0, "predicted_n": n}}
          for n in range(1, 151)],
        {"choices": [{"delta": {}, "finish_reason": "stop"}],
         "usage": {"prompt_tokens": 28, "completion_tokens": 150, "total_tokens": 178}},
    ]

    class Wire(Client):
        def __init__(self, errors=()):
            super().__init__()
            self.errors = list(errors)
            self.requests = []

        def build_request(self, method, url, **kwargs):
            return (url, kwargs["json"])

        async def send(self, request, **kwargs):
            self.requests.append(request)
            if self.errors:
                status, message = self.errors.pop(0)
                return Response(status, message)
            return Response(200, lines=[line for packet in packets
                                        for line in ("data: " + json.dumps(packet), "")]
                            + ["data: [DONE]", ""])

    async def exercise(profile, enabled, errors=(), auxiliary=False, qualified=False):
        backend = m.OpenAICompatibleBackend(replace(
            m.CFG, backend_profile=profile, context_monitor_enabled=enabled))
        await backend._client.aclose()
        backend._resolved_model = "test-model"
        backend._model_metadata_checked = True
        primary = backend.cfg.backend_base_url.rstrip("/")
        decision = SimpleNamespace(base_url=primary + "/aux" if auxiliary else primary,
                                   primary_base_url=primary, alternate_endpoint=auxiliary)
        monkeypatch.setattr(backend, "_build_stage_request", lambda **_: (dict(original), decision))
        backend._client = client = Wire(errors)
        samples = []

        async def sink(**kwargs):
            if kwargs.get("backend_context_sample"):
                samples.append(kwargs["backend_context_sample"])

        async def prepare(payload, messages):
            return payload

        meter = SimpleNamespace(applied_output=1, require_receiving_accounting=lambda: None,
                                requires_primary_route=lambda: True, prepare_request=prepare)
        token = m._BACKEND_CONTEXT_SINK.set(sink)
        meter_token = m._DYNAMIC_REASONING_TURN.set(meter if qualified else None)
        try:
            args = dict(messages=original["messages"], secondary_system="",
                        profile=m.STAGES["extended_initial"])
            if errors and errors[0][1] == "unknown model":
                with pytest.raises(m.HTTPException):
                    [chunk async for chunk in backend.chat_stream(**args)]
                assert len(client.requests) == 1
                return client.requests, samples
            result = [chunk async for chunk in backend.chat_stream(**args)]
            assert result == packets  # No change to stream or cognitive output.
            if errors and not auxiliary:
                assert backend._unsupported_stream_telemetry == fields
                [chunk async for chunk in backend.chat_stream(**args)]
                assert not fields.intersection(client.requests[-1][1])
            for _, payload in client.requests:
                assert {k: v for k, v in payload.items() if k not in fields} == original
            return client.requests, samples
        finally:
            m._DYNAMIC_REASONING_TURN.reset(meter_token)
            m._BACKEND_CONTEXT_SINK.reset(token)

    async def run():
        requests, samples = await exercise("llamacpp", True)
        assert requests[0][1] == {**original, "return_progress": True, "timings_per_token": True}
        assert samples[0]["prefill_processed"] == (8, "backend_prompt_progress")
        assert samples[-1]["total"] == (178, "backend_usage")
        assert len(samples) < len(packets)
        requests, _ = await exercise("llamacpp", True, [
            (400, "unknown parameter return_progress"), (400, "unsupported timings_per_token")])
        assert [fields.intersection(payload) for _, payload in requests] == [
            fields, {"timings_per_token"}, set(), set()]
        for profile, enabled, qualified in (("lmstudio", True, False),
                                            ("llamacpp", False, False),
                                            ("llamacpp", True, True)):
            requests, _ = await exercise(profile, enabled, qualified=qualified)
            assert not fields.intersection(requests[0][1])
        requests, _ = await exercise("llamacpp", True, auxiliary=True)
        assert not fields.intersection(requests[0][1])
        requests, _ = await exercise("llamacpp", True, [(404, "")], auxiliary=True)
        assert not fields.intersection(requests[0][1]) and fields <= requests[1][1].keys()
        await exercise("llamacpp", True, [(400, "unknown model")])

    asyncio.run(run())
