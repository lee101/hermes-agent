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
_OverflowBuffers = tuple((n, ctypes.c_int32 * (5 * n)) for n in (64, 512, _MAX_ROWS))
_FIELD_PREFIXES = ("data:", "event:", "id:", "retry:", ":")
_PENDING_KEYS = frozenset(key[:i] for key in _FIELD_PREFIXES for i in range(1, len(key)))


@functools.lru_cache(maxsize=1)
def _kernel():
    try:
        lib = ctypes.CDLL(str(Path(__file__).resolve().with_name("sse_v1.so")))
        kernel = lib.jojo_sse_v1
    except (OSError, AttributeError):
        return None
    kernel.argtypes = [ctypes.c_char_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t]
    kernel.restype = ctypes.c_ssize_t
    # Older overlays expose only the byte scanner. A wide lane must map to
    # one Python code point (including supplementary characters).
    kernel.wide = getattr(lib, "jojo_sse_wide_v1", None) if ctypes.sizeof(ctypes.c_wchar) == 4 else None
    if kernel.wide is not None:
        kernel.wide.argtypes = [ctypes.c_wchar_p, *kernel.argtypes[1:]]
        kernel.wide.restype = kernel.restype
    return kernel


def probe(text: str) -> bool | None:
    if not text or len(text) > _MAX_BYTES:
        return None
    kernel = _kernel()
    if kernel is None:
        return None
    ascii_only = text.isascii()
    if not ascii_only and (kernel.wide is None or len(text) > _MAX_BYTES // 4):
        return None
    # Ordinary token deltas cannot be even a partial event/data/id/retry key.
    # Keep full framing in Mojo, without encoding an obviously unrelated delta.
    if len(text) <= 128:
        head = text.lstrip()
        if not head or head[0] not in ":eEdDiIrR":
            return False
        if len(head) <= 5 and head in _PENDING_KEYS:
            return True
        if head.startswith(_FIELD_PREFIXES):
            for line in head.splitlines():
                if line and not line.startswith(_FIELD_PREFIXES):
                    break
            else:
                return True
    elif text[0] not in ":eEdDiIrR" and not text[0].isspace():
        return False
    if ascii_only:
        result = kernel(text.encode("ascii"), len(text), None, 0)
    else:
        result = kernel.wide(text, len(text), None, 0)
    return bool(result) if result in (0, 1) else None


def scan(text: str) -> Iterator[tuple[int, str, str]] | None:
    if not text or len(text) > _MAX_BYTES:
        return None
    kernel = _kernel()
    if kernel is None:
        return None
    # Payload size is a poor predictor of record count (one large JSON
    # delta may span a megabyte). Keep only a small per-iterator buffer;
    # borrowing a shared scratch array would corrupt interleaved streams.
    if text.isascii():
        payload = text.encode("ascii")
    elif kernel.wide is not None and len(text) <= _MAX_BYTES // 4:
        payload = text
        kernel = kernel.wide
    else:
        return None
    capacity = _INLINE_ROWS
    rows = _SmallBuffer()
    count = kernel(payload, len(text), rows, capacity)
    if count < 0:
        # The last emitted slice estimates record density. It is only a hint:
        # skewed line lengths can require another try with a larger buffer.
        consumed = max(_INLINE_ROWS, rows[-1])
        estimate = len(text) * _INLINE_ROWS // consumed
        for capacity, buffer in _OverflowBuffers:
            if capacity < estimate and capacity != _MAX_ROWS:
                continue
            rows = buffer()
            count = kernel(payload, len(text), rows, capacity)
            if count >= 0:
                break
    if not 0 <= count <= capacity:
        return None
    records = _ROW.iter_unpack(memoryview(rows)[:5 * count])
    return ((kind, text[a:b].lower() if kind == 4 else "", text[c:d])
            for kind, a, b, c, d in records)
