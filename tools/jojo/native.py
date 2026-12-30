"""Optional Jojo native catalog kernels. Only load a trusted, locally built sibling."""
from __future__ import annotations

import ctypes
import functools
from pathlib import Path

_MAX_BYTES = 1 << 20
_SmallOutput = ctypes.c_char * 512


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
    score = getattr(lib, "jojo_score_v1", None)
    if score is not None:
        score.argtypes = [ctypes.c_void_p] * 3 + [ctypes.c_ssize_t] * 3 + [ctypes.c_double] * 3
        score.restype = ctypes.c_ssize_t
    stem = getattr(lib, "jojo_english_v1", None)
    if stem is not None:
        stem.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t]
        stem.restype = ctypes.c_ssize_t
    return words, sentence, collapse, score, stem


def english(token: str) -> str | None:
    if not token or len(token) > _MAX_BYTES or not token.isascii():
        return None
    kernels = _kernels()
    if not kernels or kernels[4] is None:
        return None
    buf = _SmallOutput() if len(token) <= 512 else (ctypes.c_char * len(token))()
    buf.value = token.encode("ascii")
    size = kernels[4](buf, len(token))
    return buf[:size].decode("ascii") if 0 < size <= len(token) else None


def normalize(text: str, *, sentence: bool) -> str | None:
    if not text or len(text) > _MAX_BYTES or not text.isascii():
        return None
    kernels = _kernels()
    if kernels is None:
        return None
    capacity = len(text) if sentence else 2 * len(text)
    # Avoid synthesizing a ctypes array type for each short tool description.
    buf = _SmallOutput() if capacity <= 512 else (ctypes.c_char * capacity)()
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


def _score_cells(pool, terms, actions, anchored, personal):
    stride = len(terms) + 1
    cells = bytearray(stride * len(pool))
    columns = [(t.stem, t.alternatives, t.stem in actions) for t in terms]
    for i, entry in enumerate(pool):
        base = i * stride
        fields = entry.fields
        if not anchored and entry.source == "mcp":
            cells[base] = 2 if personal and {"my", "mine", "own", "your"}.isdisjoint(fields) else 1
        for j, (stem, options, action) in enumerate(columns, 1):
            exact = fields.get(stem, 0)
            weight = exact
            if action:
                for alternative in options:
                    weight = max(weight, fields.get(alternative, 0))
                if weight == 1 and entry.actions and options.isdisjoint(entry.actions):
                    weight = 0
            cells[base + j] = weight | (4 if exact else 0) | (8 if exact == 2 else 0) | (16 if action else 0)
    return cells


def score_catalog(pool, terms, actions, anchored, personal, partial, strong):
    """Batch score numeric features. None requests the original Python implementation."""
    # Packing dominates on tiny pools. Bound both the lookup table and matrix.
    if not terms or len(pool) < 24 or len(terms) > 1024 or (len(terms) + 1) * len(pool) > _MAX_BYTES:
        return None
    kernels = _kernels()
    if not kernels or kernels[3] is None:
        return None
    cells = _score_cells(pool, terms, actions, anchored, personal)
    # Pre-round the eight possible contributions per term in Python order;
    # a fused multiply-add can otherwise break exact relevance ties.
    table = (ctypes.c_double * (8 * len(terms)))()
    for j, term in enumerate(terms):
        table[8 * j] = term.weight
        for weight in (1, 2, 3):
            table[8 * j + weight] = term.weight * weight * 0.7
            table[8 * j + weight + 4] = term.weight * weight
    scores = (ctypes.c_double * (2 * len(pool)))()
    flags = int(anchored) | (all(t.known for t in terms) << 1) | (any(t.stem not in actions for t in terms) << 2)
    data = (ctypes.c_ubyte * len(cells)).from_buffer(cells)
    if kernels[3](data, table, scores, len(pool), len(terms), flags,
                  sum(t.weight for t in terms), partial, strong) != len(pool):
        return None
    hits = []
    for i, entry in enumerate(pool):
        base = i * (len(terms) + 1)
        status = cells[base]
        if status:
            missing = [t.word for j, t in enumerate(terms, 1) if not cells[base + j] & 3]
            if status & 4:
                missing.append("my")
            hits.append((entry, "strong" if status & 2 else "partial", tuple(missing), scores[2 * i], scores[2 * i + 1]))
    return hits
