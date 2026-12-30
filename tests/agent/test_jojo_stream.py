"""Provider framing must match Python even when a delta stops mid-key."""
import random

import pytest

from agent import chat_completion_helpers as chat
from agent.jojo_stream import events, native


def test_error_metadata_and_multiline_fallback(monkeypatch):
    monkeypatch.setattr(native, "_kernel", lambda: None)
    text = ": HTTP_STATUS/429\r\nEVENT: error \ndata: a\ndata:  b\nfoo\nstatus: 503\n\nDATA: tail"
    assert chat._parse_provider_sse_events(text) == [
        {"event": "error", "comments": ["HTTP_STATUS/429"], "data": "a\n b",
         "fields": {"foo": "", "status": "503"}, "status_code": 429},
        {"event": None, "comments": [], "data": "tail", "fields": {}, "status_code": None},
    ]
    assert chat._provider_stream_text_may_be_sse("event: error\nda")
    assert not chat._provider_stream_text_may_be_sse("event: error\nda\n")


def test_sse_differential(monkeypatch):
    if native._kernel() is None:
        pytest.skip("compile agent/jojo_stream/sse.mojo first")
    rng = random.Random(401)
    lines = [": HTTP_STATUS/401", "status: 409", "da", "d:", "data", "DATA: foo", "event: error",
             "id: 123", "retry: 50", "  :", " evEnt :  X ", "id", "", " d", "other", "data: a\x00b"]
    ends = ["\n", "\r", "\r\n", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e"]
    samples = [line[:i] for line in lines for i in range(1, len(line) + 1)]
    for size in range(1, 130):
        ending = ends[size % len(ends)]
        samples.extend([
            "data: " + "x" * size + ending + "EvEnT: end",
            "x" * size + ": json:more" + ending + "data: y",
            "data: " + "v" * size + "\x00abc:def" + ending,
        ])
    for _ in range(1000):
        samples.append("".join(rng.choice(lines) + rng.choice(ends) for _ in range(rng.randrange(1, 10)))
                       + rng.choice(lines))
    with monkeypatch.context() as patch:
        patch.setattr(native, "_kernel", lambda: None)
        expected = [(chat._provider_stream_text_may_be_sse(text), list(events.records(text)),
                     chat._parse_provider_sse_events(text)) for text in samples]
    for text, (probe, records, parsed) in zip(samples, expected):
        assert native.probe(text) == probe, repr(text)
        assert list(native.scan(text)) == records, repr(text)
        assert chat._parse_provider_sse_events(text) == parsed
    for text in ("data: café", "a" * ((1 << 20) + 1)):
        assert native.scan(text) is None and native.probe(text) is None
    overflow = "\n" * 8192 + "data: last"
    assert native.scan(overflow) is None
    assert chat._parse_provider_sse_events(overflow)[0]["data"] == "last"


def test_independent_native_record_buffers():
    if native._kernel() is None:
        pytest.skip("compile agent/jojo_stream/sse.mojo first")
    for count in (1, 7, 8, 9, 8192):
        records = native.scan("data: first\n" * count)
        assert list(native.scan("event: second\n" * count)) == [(events.EVENT, "", "second")] * count
        assert list(records) == [(events.DATA, "", "first")] * count
