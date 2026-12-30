"""Optional Jojo native catalog kernels. Only load a trusted, locally built sibling."""
from __future__ import annotations

import ctypes
import functools
from pathlib import Path

_MAX_BYTES = 1 << 20


@functools.lru_cache(maxsize=1)
def _kernels():
    try:
        lib = ctypes.CDLL(str(Path(__file__).resolve().with_name("catalog_v1.so")))
        words, sentence = lib.jojo_words_v1, lib.jojo_sentence_v1
        collapse = lib.jojo_collapse_v1
    except (OSError, AttributeError):
        return None
    for kernel in (words, sentence):
        kernel.argtypes = [ctypes.c_char_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t]
        kernel.restype = ctypes.c_ssize_t
    collapse.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_ssize_t]
    collapse.restype = ctypes.c_ssize_t
    return words, sentence, collapse


def normalize(text: str, *, sentence: bool) -> str | None:
    if not text or len(text) > _MAX_BYTES or not text.isascii():
        return None
    kernels = _kernels()
    if kernels is None:
        return None
    capacity = len(text) if sentence else 2 * len(text)
    buf = ctypes.create_string_buffer(capacity)
    kernel = kernels[1] if sentence else kernels[0]
    used = kernel(text.encode("ascii"), len(text), buf, capacity)
    if not 0 <= used <= capacity:
        return None
    return buf[:used].decode("ascii")


def collapse_plan(labels: list[str], render, budget: int) -> tuple[int, str] | None:
    """None requests Python fallback; a zero prefix means no layout fits."""
    kernels = _kernels()
    if not kernels or not labels or not -(1 << 62) <= budget < (1 << 62):
        return None
    widths = (ctypes.c_ssize_t * (3 * len(labels)))()
    for i, label in enumerate(labels):
        for j, mode in enumerate(("full", "names", "summary")):
            widths[3 * i + j] = len(render(label, mode)) + 1
    code = kernels[2](widths, len(labels), budget)
    if code < 0 or code == 1 or code // 2 > len(labels):
        return None
    return code // 2, "names" if code % 2 else "full"
