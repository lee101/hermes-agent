"""Optional, checkout-local Mojo scanner. Never cache profile data."""

from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _kernel():
    return _load("variables")


@lru_cache(maxsize=1)
def _lookup_kernel():
    # An older scanner-only build can still serve parse_variables.
    return _load("lookup")


@lru_cache(maxsize=1)
def _order_kernel():
    return _load("order")


@lru_cache(maxsize=1)
def _binding_kernel():
    scan = _load("bindings")
    if scan is not None:
        from importlib.metadata import PackageNotFoundError, version

        try:
            if version("python-dotenv") == "1.2.4":
                return scan
        except PackageNotFoundError:
            pass
    return None


def _load(name):
    library = "variables" if name in ("lookup", "order") else name
    path = Path(__file__).resolve().with_name(f"{library}_v1.so")
    if not path.is_file():
        return None
    try:
        import ctypes as c

        scan = getattr(c.CDLL(str(path)), f"jojo_dotenv_{name}_v1")
        if name == "lookup":
            scan.argtypes = [c.POINTER(c.c_ssize_t), c.POINTER(c.c_uint8), c.c_ssize_t, c.c_ssize_t]
        elif name == "order":
            scan.argtypes = [c.POINTER(c.c_ssize_t), c.c_ssize_t] * 2
        else:
            src = c.c_char_p if name == "variables" else c.POINTER(c.c_uint32)
            scan.argtypes = [src, c.c_ssize_t, c.POINTER(c.c_ssize_t), c.c_ssize_t]
        scan.restype = c.c_ssize_t
        return scan
    except (ImportError, OSError, AttributeError):
        return None


def native_bindings(text: str):
    """Return complete raw records or None for whole-document Python fallback."""
    scan = _binding_kernel()
    if scan is None or len(text) > 262144:
        return None
    import sys
    from ctypes import c_ssize_t, c_uint32
    from dotenv.parser import Binding, Original

    text = text.removeprefix("\ufeff")
    # One element per Python index. Only the scratch copy is unescaped.
    encoding = "utf-32-le" if sys.byteorder == "little" else "utf-32-be"
    try:
        scratch = (c_uint32 * len(text)).from_buffer_copy(text.encode(encoding))
    except UnicodeEncodeError:
        return None
    capacity = min(8192, 1 + text.count("\r") + text.count("\n"))
    rows = (c_ssize_t * (7 * capacity))()
    count = scan(scratch, len(text), rows, capacity)
    if not 0 <= count <= capacity:
        return None
    decoded = bytes(scratch).decode(encoding)
    records = []
    start = 0
    for i in range(0, 7 * count, 7):
        end, line, k, ke, v, ve, error = rows[i:i + 7]
        key = None if k < 0 else text[k:ke]
        value = None if v < 0 else decoded[v:ve]
        records.append(Binding(key, value, Original(text[start:end], line), bool(error)))
        start = end
    return records


def _scan(value):
    scan = _kernel()
    if scan is None or len(value) > 65536:
        return None
    from ctypes import c_ssize_t

    try:
        data = value.encode("utf-8")
    except UnicodeEncodeError:
        return None
    # At most one variable and one preceding literal per opener, plus a tail.
    capacity = min(4096, 2 * data.count(b"${") + 1)
    rows = (c_ssize_t * (4 * capacity))()
    count = scan(data, len(data), rows, capacity)
    if not 0 <= count <= capacity:
        return None
    return data, rows, count


def native_expand(value: str, lookup, earlier: dict, override: bool) -> str | None:
    """Apply a native lookup plan without copying either environment across the ABI."""
    # Preserve Python's mapping-unpack semantics for custom mappings.
    if type(lookup) is not dict or type(value) is not str or _kernel() is None:
        return None
    plan = _lookup_kernel()
    if plan is None:
        return None
    result = _scan(value)
    if result is None:
        return None
    return _expand(result, lookup, earlier.get, override, plan)


def _references(result):
    data, rows, count = result
    for i in range(count):
        kind, start, end, sep = rows[4 * i:4 * i + 4]
        if kind:
            yield i, data[start:sep if sep >= 0 else end].decode()


def _expand(result, lookup, get_local, override, plan):
    from ctypes import c_uint8

    data, rows, count = result
    masks = (c_uint8 * count)()
    # Snapshot just the referenced candidates before ctypes releases the GIL.
    missing = object()
    candidates = [(missing, missing)] * count
    for i, name in _references(result):
        outer, local = lookup.get(name, missing), get_local(name, missing)
        candidates[i] = (outer, local)
        masks[i] = (outer is not missing) | ((local is not missing) << 1)
    if plan(rows, masks, count, int(bool(override))) != count:
        return None
    parts = []
    for i, pair in enumerate(candidates):
        source, start, end, _ = rows[4 * i:4 * i + 4]
        if source == 0:
            parts.append(data[start:end].decode())
        elif source in (1, 2) and pair[source - 1] is not missing:
            item = pair[source - 1]
            parts.append("" if item is None else item)
        else:
            return None
    return "".join(parts)


def native_ordered(assignments, lookup, override):
    """Resolve a bounded non-live document. No environment values cross the order ABI."""
    if type(assignments) is not list or type(lookup) is not dict or len(assignments) > 8192:
        return None
    if _kernel() is None:
        return None
    order, plan = _order_kernel(), _lookup_kernel()
    if order is None or plan is None:
        return None
    from ctypes import c_ssize_t

    ids = {}
    scans = []
    events = []
    remaining = 262144
    for name, value in assignments:
        if type(name) is not str:
            return None
        slot = ids.setdefault(name, len(ids) + 1)
        if value is None:
            continue  # Reserve insertion order but never shadow a value.
        if type(value) is not str or len(value) > remaining:
            return None
        remaining -= len(value)
        scan = _scan(value)
        if scan is None:
            return None
        scans.append(scan)
        events.extend(ids.get(ref, 0) for _, ref in _references(scan))
        events.append(-slot)  # Commit after reads, including self-references.
        if len(events) > 65536:
            return None

    stream = (c_ssize_t * len(events))(*events)
    latest = (c_ssize_t * len(ids))()
    if order(stream, len(events), latest, len(ids)) != len(scans):
        return None
    values = []
    links = iter(stream)

    def previous(_name, missing):
        index = next(links)
        return missing if index < 0 else values[index]

    for scan in scans:
        value = _expand(scan, lookup, previous, override, plan)
        if value is None:
            return None
        replaced = next(links)
        if replaced >= 0:
            values[replaced] = None
        values.append(value)
    return {name: None if index < 0 else values[index] for name, index in zip(ids, latest)}


def parse_variables(value: str):
    from dotenv.variables import Literal, Variable, parse_variables as fallback

    result = _scan(value)
    if result is None:
        yield from fallback(value)
        return
    data, rows, count = result
    for i in range(0, 4 * count, 4):
        variable, start, end, separator = rows[i:i + 4]
        # The scanner indexes UTF-8 bytes, not Python code points.
        if not variable:
            yield Literal(data[start:end].decode())
        elif separator < 0:
            yield Variable(data[start:end].decode(), None)
        else:
            yield Variable(data[start:separator].decode(), data[separator + 2:end].decode())
