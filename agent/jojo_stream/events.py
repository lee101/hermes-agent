"""SSE line classification for the provider error interpreter."""
from __future__ import annotations

from collections.abc import Iterator

from agent.jojo_stream import native

BOUNDARY, COMMENT, EVENT, DATA, FIELD = range(5)


def records(text: str) -> Iterator[tuple[int, str, str]]:
    # For short fragments splitlines costs less than a ctypes round trip.
    scanned = native.scan(text) if len(text) > 128 else None
    if scanned is not None:
        yield from scanned
        return
    for line in text.splitlines():
        if not line:
            yield BOUNDARY, "", ""
        elif line.startswith(":"):
            yield COMMENT, "", line[1:].strip()
        else:
            field, sep, value = line.partition(":")
            field = field.strip().lower()
            value = value.removeprefix(" ")
            if sep and field == "event":
                yield EVENT, "", value.strip()
            elif sep and field == "data":
                yield DATA, "", value
            else:
                yield FIELD, field, value
