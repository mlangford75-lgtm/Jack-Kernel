"""Regression coverage for the Chat Completions terminal transport boundary."""
import asyncio
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import httpx


class ProviderBody(httpx.AsyncByteStream):
    def __init__(self, frames, *, hold=False):
        self.frames = frames
        self.hold = hold
        self.closed = False

    async def __aiter__(self):
        for delay, frame in self.frames:
            await asyncio.sleep(delay)
            yield frame
        if self.hold == "silent":
            await asyncio.Event().wait()
        elif self.hold:
            while True:
                await asyncio.sleep(0.005)
                yield b": heartbeat\n\ndata: ping\n\n"

    async def aclose(self):
        self.closed = True


def sse(packet):
    return ("data: " + json.dumps(packet) + "\n\n").encode()


def choice(content="", finish=None):
    return sse({"choices": [{"index": 0, "delta": {"content": content},
                             "finish_reason": finish}]})


class BackendTerminalSettlement(unittest.IsolatedAsyncioTestCase):
    async def collect(self, frames, *, hold=False, timeout=1.0, use_default_grace=False):
        import jack_kernel as k

        body = ProviderBody(frames, hold=hold)
        calls = []
        observed = []

        async def handle(request):
            calls.append(request)
            return httpx.Response(200, stream=body)

        async def noop(*args, **kwargs):
            pass

        async def model():
            return "test-model"

        base = "http://provider.test/v1"
        meter_token = k._DYNAMIC_REASONING_TURN.set(None)
        try:
            async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
                backend = SimpleNamespace(
                    cfg=SimpleNamespace(backend_profile="test", context_monitor_enabled=False),
                    resolve_model=model,
                    _build_stage_request=lambda **kw: (
                        {"stream": True}, SimpleNamespace(base_url=base, primary_base_url=base,
                                                           alternate_endpoint=False)),
                    _note_durable_backend_dispatch=lambda *a: None,
                    _observe_context_dispatch=noop,
                    _completion_backend_request=lambda url, payload: client.build_request(
                        "POST", url, json=payload),
                    _same_backend_origin=lambda url: True,
                    _client=client,
                    _agentic_log_optional_backend_cache_usage=lambda *a: False,
                    _observe_context_packet=noop,
                    _observe_native_rolling=lambda m, usage, **kw: observed.append(usage),
                )

                async def run():
                    return [chunk async for chunk in k.OpenAICompatibleBackend.chat_stream(
                        backend, messages=[], secondary_system="",
                        profile=SimpleNamespace(name="test"))]

                grace = k._CHAT_STREAM_TERMINAL_GRACE_SECONDS if use_default_grace else 0.08
                with patch.object(k, "_CHAT_STREAM_TERMINAL_GRACE_SECONDS", grace), \
                        patch.object(k, "_observe_projected_tool_inventory", lambda *a: None):
                    chunks = await asyncio.wait_for(run(), timeout)
                return chunks, observed
        finally:
            k._DYNAMIC_REASONING_TURN.reset(meter_token)
            self.assertTrue(body.closed)
            self.assertEqual(len(calls), 1, "must not retry completed work")

    async def test_terminal_open_with_trailing_usage_and_heartbeats(self):
        usage = {"prompt_tokens": 9, "completion_tokens": 2, "total_tokens": 11}
        chunks, observed = await self.collect([
            (0, choice("answer", "stop")),
            (0.01, sse({"choices": [], "usage": usage})),
        ], hold=True)
        self.assertEqual(chunks[0]["choices"][0]["delta"]["content"], "answer")
        self.assertEqual(chunks[-1]["usage"], usage)
        self.assertEqual(observed, [usage])

    async def test_terminal_open_without_usage(self):
        chunks, observed = await self.collect([(0, choice("answer", "stop"))],
                                              hold="silent", timeout=4.0, use_default_grace=True)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(observed, [None])

    async def test_slow_active_generation_and_normal_done(self):
        chunks, observed = await self.collect([
            (0, choice("still ")),
            (0.17, choice("working", "stop")),
            (0, b"data: [DONE]\n\n"),
        ])
        self.assertEqual("".join(c["choices"][0]["delta"]["content"] for c in chunks),
                         "still working")
        self.assertEqual(observed, [None])

    async def test_missing_terminal_still_fails(self):
        import jack_kernel as k
        with self.assertRaises(k.BackendStreamInterrupted):
            await self.collect([(0, choice("partial")), (0, b"data: [DONE]\n\n")])

    async def test_reported_error_after_terminal_still_fails(self):
        import jack_kernel as k
        with self.assertRaises(k.BackendStreamInterrupted):
            await self.collect([(0, choice("answer", "stop")),
                                (0, sse({"error": {"message": "provider failure"}}))])

    async def test_conflicting_terminal_reaches_existing_stage_validator(self):
        chunks, _ = await self.collect([(0, choice("answer", "stop")),
                                        (0, choice("", "length")),
                                        (0, b"data: [DONE]\n\n")])
        self.assertEqual([c["choices"][0]["finish_reason"] for c in chunks],
                         ["stop", "length"])

    async def test_cancel_during_active_generation(self):
        with self.assertRaises(asyncio.TimeoutError):
            await self.collect([(0, choice("partial"))], hold=True, timeout=0.16)

    async def test_tool_boundary_without_done(self):
        tool_call = {"index": 0, "id": "call_1", "type": "function",
                     "function": {"name": "read", "arguments": '{"path":"a.txt"}'}}
        frame = sse({"choices": [{"index": 0, "delta": {"tool_calls": [tool_call]},
                                  "finish_reason": "tool_calls"}]})
        chunks, _ = await self.collect([(0, frame)], hold=True)
        self.assertEqual(chunks[0]["choices"][0]["delta"]["tool_calls"], [tool_call])
