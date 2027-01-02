"""Optional checkout-local PEP 503 normalization for plugin extras only."""
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _kernel():
    path = Path(__file__).resolve().with_name("name_v1.so")
    if not path.is_file():
        return None
    try:
        import ctypes as c

        fn = c.CDLL(str(path)).jojo_package_name_v1
        fn.argtypes = [c.c_char_p, c.c_ssize_t, c.c_void_p, c.c_ssize_t]
        fn.restype = c.c_ssize_t
        return fn
    except (ImportError, OSError, AttributeError):
        return None


def canonicalize_name(name: str) -> str:
    fn = _kernel()
    if fn is not None and name.isascii() and len(name) <= 65536:
        from ctypes import create_string_buffer

        size = len(name)
        buf = create_string_buffer(size + 1)
        written = fn(name.encode("ascii"), size, buf, size)
        if 0 <= written <= size:
            return buf.raw[:written].decode("ascii")
    from packaging.utils import canonicalize_name as fallback

    return fallback(name)
