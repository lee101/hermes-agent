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
    for text in ("é" * ((1 << 18) + 1), "a" * ((1 << 20) + 1)):
        assert native.scan(text) is None and native.probe(text) is None
    overflow = "\n" * 8192 + "data: last"
    assert native.scan(overflow) is None
    assert chat._parse_provider_sse_events(overflow)[0]["data"] == "last"


def test_unicode_sse_differential(monkeypatch):
    kernel = native._kernel()
    if kernel is None or kernel.wide is None:
        pytest.skip("build the wide SSE scanner on a platform with 32-bit wchar")
    lines = ["data: café", "data: \ud800\x00🌲中文", ": 雪", "ΔΣ: é", "δata: 0",
             "\u2005EvENT\u2003: 例\u3000", "id: ２", "da\u2009", "İD: 3", ""]
    ends = ["\n", "\r\n", "\x85", "\u2028", "\u2029"]
    rng = random.Random(317)
    samples = ["".join(rng.choice(lines) + rng.choice(ends) for _ in range(rng.randrange(1, 12)))
               + rng.choice(lines) for _ in range(1000)]
    for size in range(1, 66):
        ending = ends[size % len(ends)]
        samples.extend(["data: " + "漢" * size + ending + "event: 終",
                        "🐈" * size + ending + "data: x"])
    for code in (0x85, 0xa0, 0x1680, *range(0x2000, 0x200c), 0x2028, 0x2029,
                 0x202f, 0x205f, 0x3000, 0xfeff):
        space = chr(code)
        samples.append(f"{space}event{space}:{space}error{space}\n: {space}x{space}\ndata:  {space}")
    with monkeypatch.context() as patch:
        patch.setattr(kernel, "wide", None)
        assert native.scan("data: café") is None and native.probe("data: café") is None
        patch.setattr(native, "_kernel", lambda: None)
        expected = [(chat._provider_stream_text_may_be_sse(text), list(events.records(text)),
                     chat._parse_provider_sse_events(text)) for text in samples]
    for text, (probe, records, parsed) in zip(samples, expected):
        assert native.probe(text) == probe, repr(text)
        assert list(native.scan(text)) == records, repr(text)
        assert chat._parse_provider_sse_events(text) == parsed


def test_short_probe_and_density_boundaries(monkeypatch):
    if not native._kernel():
        pytest.skip("build sse_v1.so")
    samples = [
        prefix + tail for prefix in (" ", ":", "retry:", "id:", "event:", "data:", "EVENT:")
        for tail in ("d", "d\n", "ok\r\n\ndata: next", "ok\x1cnot a key", "x\n  \n", "x\r\nevent")
    ]
    for n in (127, 128, 129):
        samples.append("data:" + "x" * (n - 6) + "\n")
    # Long first rows followed by tiny rows require retries beyond the estimate.
    for count in (9, 64, 65, 512, 513, 8192):
        samples.append(("data: " + "a" * 500 + "\n") * 8 + "\n" * (count - 8))
    for text in samples:
        with monkeypatch.context() as patch:
            patch.setattr(native, "_kernel", lambda: None)
            expected = list(events.records(text))
            probe = chat._provider_stream_text_may_be_sse(text)
        assert native.probe(text) == probe
        assert list(native.scan(text)) == expected
        assert list(events.records(text)) == expected


def test_independent_native_record_buffers():
    if native._kernel() is None:
        pytest.skip("compile agent/jojo_stream/sse.mojo first")
    for count in (1, 7, 8, 9, 8192):
        records = native.scan("data: first\n" * count)
        assert list(native.scan("event: second\n" * count)) == [(events.EVENT, "", "second")] * count
        assert list(records) == [(events.DATA, "", "first")] * count
