"""Bounded terminal kernels. None requests the Python path."""
import ctypes
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _markup_kernel():
    try:
        fn = ctypes.CDLL(str(Path(__file__).resolve().with_name("markup_v1.so"))).jojo_markup_escape_v1
    except (OSError, AttributeError):
        return None
    fn.argtypes = [ctypes.c_char_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t]
    fn.restype = ctypes.c_ssize_t
    return fn


def escape_markup(text: str) -> str | None:
    if len(text) > 1 << 20:
        return None
    kernel = _markup_kernel()
    if kernel is None:
        return None
    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError:
        return None
    if len(data) > 1 << 20:
        return None
    # Keep the writable buffer private to this call; CDLL releases the GIL.
    out = ctypes.create_string_buffer(max(1, 2 * len(data)))
    size = kernel(data, len(data), out, len(out))
    if not len(data) <= size <= 2 * len(data):
        return None
    return out[:size].decode("utf-8")


@lru_cache(maxsize=1)
def _kernel():
    try:
        fn = ctypes.CDLL(str(Path(__file__).resolve().with_name("cells_v1.so"))).jojo_cells_v1
    except (OSError, AttributeError):
        return None
    fn.argtypes = [ctypes.c_char_p, ctypes.c_ssize_t, ctypes.c_ssize_t]
    fn.restype = ctypes.c_ssize_t
    return fn


@lru_cache(maxsize=1)
def _wrap_kernel():
    try:
        fn = ctypes.CDLL(str(Path(__file__).resolve().with_name("cells_v1.so"))).jojo_wrap_ascii_v1
    except (OSError, AttributeError):
        return None
    fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_ssize_t, ctypes.c_ssize_t]
    fn.restype = ctypes.c_ssize_t
    return fn


def available() -> bool:
    return _kernel() is not None and _wrap_kernel() is not None


def wrap_ascii(body: str, first: int, rest: int) -> list[str] | None:
    """Greedily wrap printable words in a private, writable ASCII buffer."""
    n = len(body)
    if not 0 < n <= 1 << 20 or not body.isascii() or first <= 0 or rest <= 0:
        return None
    kernel = _wrap_kernel()
    if kernel is None:
        return None
    buf = ctypes.create_string_buffer(body.encode("ascii"))
    size = kernel(buf, n, min(n, first), min(n, rest))
    return buf[:size].decode("ascii").split("\n") if 0 < size <= n else None


def width(text: str, mode: int = 0) -> int | None:
    """Mode 0: printable; 1: SGR escapes; 2: printable and wrapping whitespace."""
    if len(text) > 1 << 20 or not text.isascii():
        return None
    kernel = _kernel()
    if kernel is None:
        return None
    result = kernel(text.encode("ascii"), len(text), mode)
    return result if 0 <= result <= len(text) else None
