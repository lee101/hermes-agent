"""Jojo's ASCII accelerators for tools.tool_search_catalog."""
comptime Bytes = Pointer[UInt8, MutAnyOrigin]


def upper(c: Int) -> Bool:
    return c >= 65 and c <= 90


def lower(c: Int) -> Bool:
    return c >= 97 and c <= 122


def digit(c: Int) -> Bool:
    return c >= 48 and c <= 57


def alnum(c: Int) -> Bool:
    return lower(c) or upper(c) or digit(c)


@export("jojo_words_v1")
def words(src: Int, n: Int, dst: Int, capacity: Int) abi("C") -> Int:
    if src == 0 or dst == 0 or n < 0 or capacity < 0 or n > capacity // 2:
        return -1
    var data = Bytes(unsafe_from_address=src)
    var outp = Bytes(unsafe_from_address=dst)
    var size = 0
    var prev = 0
    for i in range(n):
        var c = Int(data[unsafe_offset=i])
        if c > 127:
            return -1
        if alnum(c):
            var split = not alnum(prev)
            if upper(c):
                split = split or lower(prev) or digit(prev) or (
                    upper(prev) and i + 1 < n and lower(Int(data[unsafe_offset=i + 1]))
                )
            if size > 0 and split:
                outp[unsafe_offset=size] = 32
                size += 1
            outp[unsafe_offset=size] = UInt8(c + 32 if upper(c) else c)
            size += 1
        prev = c
    return size


def space(c: Int) -> Bool:
    # Python str.split includes the ASCII information separators.
    return (c >= 9 and c <= 13) or (c >= 28 and c <= 32)


def abbreviation(buf: Bytes, pos: Int) -> Bool:
    if pos < 3:
        return False
    if pos >= 4:
        var before = Int(buf[unsafe_offset=pos - 4])
        if alnum(before) or before == 95:
            return False
    var a = Int(buf[unsafe_offset=pos - 3])
    var b = Int(buf[unsafe_offset=pos - 2])
    var c = Int(buf[unsafe_offset=pos - 1])
    # e.g, i.e, etc
    return (a == 101 and b == 46 and c == 103) or (
        a == 105 and b == 46 and c == 101
    ) or (a == 101 and b == 116 and c == 99)


@export("jojo_sentence_v1")
def sentence(src: Int, n: Int, dst: Int, capacity: Int) abi("C") -> Int:
    if src == 0 or dst == 0 or n < 0 or n > capacity:
        return -1
    var data = Bytes(unsafe_from_address=src)
    var outp = Bytes(unsafe_from_address=dst)
    var size = 0
    var gap = False
    for i in range(n):
        var c = Int(data[unsafe_offset=i])
        if c > 127:
            return -1
        if space(c):
            gap = size > 0
            continue
        if gap:
            outp[unsafe_offset=size] = 32
            size += 1
            gap = False
        outp[unsafe_offset=size] = UInt8(c)
        if (c == 46 or c == 33 or c == 63) and (
            i + 1 == n or space(Int(data[unsafe_offset=i + 1]))
        ) and not abbreviation(outp, size):
            return size + 1
        size += 1
    return size


@export("jojo_collapse_v1")
def collapse(src: Int, count: Int, budget: Int) abi("C") -> Int:
    # Each row gives full, names-only, summary lengths including newlines,
    # in Hermes' deterministic collapse order. Both uncollapsed modes failed.
    if src == 0 or count < 1:
        return -1
    var rows = Pointer[Int, MutAnyOrigin](unsafe_from_address=src)
    var full = 0
    var names = 0
    for i in range(count):
        full += rows[unsafe_offset=3 * i]
        names += rows[unsafe_offset=3 * i + 1]
    for i in range(count):
        var summary = rows[unsafe_offset=3 * i + 2]
        full += summary - rows[unsafe_offset=3 * i]
        names += summary - rows[unsafe_offset=3 * i + 1]
        if full <= budget:
            return 2 * (i + 1)
        if names <= budget:
            return 2 * (i + 1) + 1
    return 0
