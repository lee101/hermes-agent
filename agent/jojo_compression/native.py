"""Typed bridge to the optional local Mojo compaction library."""

from __future__ import annotations

import ctypes
from array import array
from functools import lru_cache
from pathlib import Path

# Keep all integer to float conversions exact, including accumulated image sizes.
_LIMIT = 1 << 52


@lru_cache(maxsize=1)
def _library():
    if ctypes.sizeof(ctypes.c_ssize_t) != 8:
        return None
    try:
        lib = ctypes.CDLL(str(Path(__file__).resolve().with_name("budgets_v1.so")))
        integer, real = ctypes.c_ssize_t, ctypes.c_double
        lib.jojo_threshold_v1.argtypes = [integer, real, integer, real]
        lib.jojo_tail_budget_v1.argtypes = [integer] * 5
        lib.jojo_image_target_v1.argtypes = [ctypes.c_void_p] + [integer] * 9
        v2 = getattr(lib, "jojo_image_target_v2", None)
        if v2 is not None:
            v2.argtypes = [ctypes.c_void_p] + [integer] * 10
            v2.restype = integer
        for fn in (lib.jojo_threshold_v1, lib.jojo_tail_budget_v1, lib.jojo_image_target_v1):
            fn.restype = integer
        return lib
    except (OSError, AttributeError):
        return None


def available() -> bool:
    return _library() is not None


def _safe(value: int) -> bool:
    return type(value) is int and 0 <= value <= _LIMIT


def threshold(window: int, ratio: float, floor: int, cap_ratio: float) -> int | None:
    lib = _library()
    if lib is None or not _safe(window) or type(ratio) is not float or not 0 <= ratio <= 1:
        return None
    return lib.jojo_threshold_v1(window, ratio, floor, cap_ratio)


def tail_budget(window: int, trigger: int, floor: int, cap: int, summary_min: int) -> int | None:
    lib = _library()
    if lib is None or not _safe(window) or not _safe(trigger):
        return None
    return lib.jojo_tail_budget_v1(window, trigger, floor, cap, summary_min)


def image_target(lengths: list[int], total: int, body: int, limit: int | None, aggressive: bool,
                 meaningful: int, floor: int, default_total: int, aggressive_total: int, max_image: int) -> int | None:
    """Return zero for no shrink; None delegates to Python. Input lengths come from len(data_url)."""
    lib = _library()
    if (lib is None or not _safe(body) or not _safe(total) or not 1 <= len(lengths) <= 65536
            or type(aggressive) is not bool or (limit is not None and not _safe(limit))):
        return None
    v2 = getattr(lib, "jojo_image_target_v2", None)
    if v2 is not None:
        addr = 0
        if len(lengths) > 1:
            # Keep the private packed storage alive across the GIL-releasing call.
            scratch = array("q", lengths)
            addr = scratch.buffer_info()[0]
        result = v2(addr, len(lengths), total, body, limit or 0, aggressive, meaningful, floor,
                    default_total, aggressive_total, max_image)
    else:
        sizes = (ctypes.c_ssize_t * len(lengths))(*sorted(lengths))
        result = lib.jojo_image_target_v1(sizes, len(lengths), body, limit or 0, aggressive, meaningful, floor,
                                          default_total, aggressive_total, max_image)
    return result if 0 <= result <= max_image else None
