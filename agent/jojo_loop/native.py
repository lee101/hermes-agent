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
    overlap.ascii = getattr(lib, "jojo_ascii_overlap_v1", None)
    if overlap.ascii is not None:
        overlap.ascii.argtypes = overlap.argtypes
        overlap.ascii.restype = overlap.restype
    direct = getattr(lib, "jojo_direct_overlap_v1", None)
    if direct is not None:
        direct.argtypes = [ctypes.c_void_p] * 2 + [ctypes.c_ssize_t] * 3
        direct.restype = ctypes.c_ssize_t
    # Retain the native graph we already evaluate during validation. A turn
    # then needs no GIL release / FFI round trip per phase transition.
    events = range(policy.ERROR + 1)
    graph = tuple(tuple(advance(p, e) for e in events) for p in range(policy.FINALIZE))
    for p, row in enumerate(graph):
        if any(row[e] != policy.advance(p, e) for e in events):
            return None

    def lookup(phase, event):
        return graph[phase][event]

    return lookup, overlap, direct


def transition():
    loaded = kernels()
    return loaded[0] if loaded else policy.advance


def overlap_length(previous: str, continuation: str, minimum: int) -> int | None:
    n = min(len(previous), len(continuation))
    if not 1 <= minimum <= n <= 4_194_304:
        return None
    loaded = kernels()
    if loaded is None:
        return None
    _, kmp, direct = loaded
    # Test the maximal overlap before slicing, encoding or allocating scratch.
    if (previous.endswith(continuation) if len(previous) >= len(continuation)
            else continuation.startswith(previous)):
        return n
    a, b = previous[-n:], continuation[:n]
    ascii_pair = a.isascii() and b.isascii()
    if direct is not None and ascii_pair:
        # One byte per character; the ABI uses explicit lengths, including NULs.
        left, right = a.encode("ascii"), b.encode("ascii")
        result = direct(left, right, n, minimum, 1)
        if result == 0 or minimum <= result <= n:
            return result
    if direct is not None and ascii_pair and kmp.ascii is not None:
        kmp = kmp.ascii
    else:
        if ctypes.sizeof(ctypes.c_wchar) != 4:
            return None
        left, right = ctypes.c_wchar_p(a), ctypes.c_wchar_p(b)
        if direct is not None and not ascii_pair:
            result = direct(left, right, n, minimum, 4)
            if result == 0 or minimum <= result <= n:
                return result
    scratch = (ctypes.c_uint32 * n)()
    result = kmp(left, right, scratch, n, minimum)
    return result if result == 0 or minimum <= result <= n else None
