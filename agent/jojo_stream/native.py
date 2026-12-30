"""Bounded native scanner; None always means retry with the Python implementation."""
from __future__ import annotations

import ctypes
import functools
import struct
from pathlib import Path
from typing import Iterator

_MAX_BYTES = 1 << 20
_MAX_ROWS = 8192
_INLINE_ROWS = 8
_ROW = struct.Struct("=5i")
_SmallBuffer = ctypes.c_int32 * (5 * _INLINE_ROWS)


@functools.lru_cache(maxsize=1)
def _kernel():
    try:
        kernel = ctypes.CDLL(str(Path(__file__).resolve().with_name("sse_v1.so"))).jojo_sse_v1
    except (OSError, AttributeError):
        return None
    kernel.argtypes = [ctypes.c_char_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t]
    kernel.restype = ctypes.c_ssize_t
    return kernel


def probe(text: str) -> bool | None:
    if not text or len(text) > _MAX_BYTES or not text.isascii():
        return None
    kernel = _kernel()
    if kernel is None:
        return None
    result = kernel(text.encode("ascii"), len(text), None, 0)
    return bool(result) if result in (0, 1) else None


def scan(text: str) -> Iterator[tuple[int, str, str]] | None:
    if not text or len(text) > _MAX_BYTES or not text.isascii():
        return None
    kernel = _kernel()
    if kernel is None:
        return None
    # Payload size is a poor predictor of record count (one large JSON
    # delta may span a megabyte). Keep only a small per-iterator buffer;
    # borrowing a shared scratch array would corrupt interleaved streams.
    payload = text.encode("ascii")
    capacity = _INLINE_ROWS
    rows = _SmallBuffer()
    count = kernel(payload, len(text), rows, capacity)
    if count < 0 and len(text) > capacity:
        capacity = min(len(text), _MAX_ROWS)
        rows = (ctypes.c_int32 * (5 * capacity))()
        count = kernel(payload, len(text), rows, capacity)
    if not 0 <= count <= capacity:
        return None
    records = _ROW.iter_unpack(memoryview(rows)[:5 * count])
    return ((kind, text[a:b].lower() if kind == 4 else "", text[c:d])
            for kind, a, b, c, d in records)
