"""Optional mount-prefix handling for Jojo's dashboard plugin callers."""

from functools import lru_cache
from pathlib import Path

import starlette
from starlette._utils import get_route_path as _fallback
from starlette.types import Scope


@lru_cache(maxsize=1)
def _kernel():
    path = Path(__file__).resolve().with_name("route_v1.so")
    if getattr(starlette, "__version__", None) != "1.10.0" or not path.is_file():
        return None
    try:
        import ctypes as c

        prefix = c.CDLL(str(path)).jojo_route_prefix_v1
        prefix.argtypes = [c.c_char_p, c.c_ssize_t] * 2
        prefix.restype = c.c_ssize_t
        return prefix
    except (ImportError, OSError, AttributeError):
        return None


def get_route_path(scope: Scope) -> str:
    prefix = _kernel()
    if prefix is None or type(scope) is not dict:
        return _fallback(scope)
    path = scope["path"]
    root = scope.get("root_path", "")
    if type(path) is not str or type(root) is not str:
        return _fallback(scope)
    if not root:
        return path
    if max(len(path), len(root)) > 65536:
        return _fallback(scope)
    try:
        data, mount = path.encode("utf-8"), root.encode("utf-8")
    except UnicodeEncodeError:
        return _fallback(scope)
    size = prefix(data, len(data), mount, len(mount))
    if size == 0:
        return path
    if size == len(mount):
        # The ABI compares bytes, but Python slices by Unicode code point.
        return path[len(root):]
    return _fallback(scope)
