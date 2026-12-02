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
        decision = SimpleNamespace(base_url="http://test", primary_base_url="http://test",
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
