"""Bounded ASCII width scans. None delegates to prompt_toolkit."""
import ctypes
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _kernel():
    try:
        fn = ctypes.CDLL(str(Path(__file__).resolve().with_name("cells_v1.so"))).jojo_cells_v1
    except (OSError, AttributeError):
        return None
    fn.argtypes = [ctypes.c_char_p, ctypes.c_ssize_t, ctypes.c_ssize_t]
    fn.restype = ctypes.c_ssize_t
    return fn


def available() -> bool:
    return _kernel() is not None


def width(text: str, mode: int = 0) -> int | None:
    """Mode 0: printable; 1: SGR escapes; 2: printable and wrapping whitespace."""
    if len(text) > 1 << 20 or not text.isascii():
        return None
    kernel = _kernel()
    if kernel is None:
        return None
    result = kernel(text.encode("ascii"), len(text), mode)
    return result if 0 <= result <= len(text) else None
