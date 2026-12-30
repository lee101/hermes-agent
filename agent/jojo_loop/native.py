"""Bind the checked turn graph and code-point overlap matcher without compiling at runtime."""
import ctypes
from functools import lru_cache
from pathlib import Path

from agent.jojo_loop import policy


@lru_cache(maxsize=1)
def kernels():
    try:
        lib = ctypes.CDLL(str(Path(__file__).resolve().with_name("turn_v1.so")))
        advance = lib.mojosub_advance
        overlap = lib.jojo_overlap_v1
    except (OSError, AttributeError):
        return None
    advance.argtypes = [ctypes.c_ssize_t, ctypes.c_ssize_t]
    advance.restype = ctypes.c_ssize_t
    overlap.argtypes = [ctypes.c_void_p] * 3 + [ctypes.c_ssize_t] * 2
    overlap.restype = ctypes.c_ssize_t
    # Never drive a turn with a stale phase graph. Check the complete finite domain.
    for phase in range(policy.FINALIZE):
        for event in range(policy.ERROR + 1):
            if advance(phase, event) != policy.advance(phase, event):
                return None
    return advance, overlap


def transition():
    pair = kernels()
    return pair[0] if pair else policy.advance


def overlap_length(previous: str, continuation: str, minimum: int) -> int | None:
    n = min(len(previous), len(continuation))
    if not 1 <= minimum <= n <= 4_194_304 or ctypes.sizeof(ctypes.c_wchar) != 4:
        return None
    pair = kernels()
    if pair is None:
        return None
    left = ctypes.create_unicode_buffer(previous[-n:])
    right = ctypes.create_unicode_buffer(continuation[:n])
    scratch = (ctypes.c_uint32 * n)()
    result = pair[1](left, right, scratch, n, minimum)
    return result if result == 0 or minimum <= result <= n else None
