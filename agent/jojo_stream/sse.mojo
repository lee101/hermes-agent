"""SSE framing for ASCII chat-completion deltas and provider error bodies."""
from std.sys import simd_width_of

comptime Bytes = Pointer[UInt8, MutAnyOrigin]
comptime Rows = Pointer[Int32, MutAnyOrigin]
comptime WIDTH = simd_width_of[DType.uint8]()


@always_inline
def space(c: Int) -> Bool:
    return 9 <= c <= 13 or 28 <= c <= 32


@always_inline
def newline(c: Int) -> Bool:
    return 10 <= c <= 13 or 28 <= c <= 30


@always_inline
def left(data: Bytes, start: Int, stop: Int) -> Int:
    var i = start
    while i < stop and space(Int(data[unsafe_offset=i])):
        i += 1
    return i


@always_inline
def right(data: Bytes, start: Int, stop: Int) -> Int:
    var i = stop
    while i > start and space(Int(data[unsafe_offset=i - 1])):
        i -= 1
    return i


def field(data: Bytes, start: Int, stop: Int, partial: Bool) -> Int:
    # Match folded ASCII names as packed big-endian bytes. A partial final
    # field may be a prefix, even if the provider has already sent a colon.
    var n = stop - start
    if n > 5:
        return 0
    var key = 0
    for i in range(start, stop):
        var c = Int(data[unsafe_offset=i])
        if 65 <= c <= 90:
            c += 32
        key = (key << 8) + c
    if partial:
        if key == (0x6576656e74 >> ((5 - n) * 8)) or key == (0x7265747279 >> ((5 - n) * 8)):
            return 1
        if n <= 4 and key == (0x64617461 >> ((4 - n) * 8)):
            return 1
        if n <= 2 and key == (0x6964 >> ((2 - n) * 8)):
            return 1
        return 0
    if n == 5 and key == 0x6576656e74:  # event
        return 2
    if n == 4 and key == 0x64617461:  # data
        return 3
    if (n == 5 and key == 0x7265747279) or (n == 2 and key == 0x6964):  # retry, id
        return 4
    return 0


@export("jojo_sse_v1")
def scan(src: Int, n: Int, dst: Int, capacity: Int) abi("C") -> Int:
    # With no output buffer, return the pending-control-block predicate.
    # Otherwise emit five Int32s per line: kind, key slice, value slice.
    if src == 0 or n < 0 or n > 1048576 or capacity < 0:
        return -1
    if dst == 0:
        return scan_lines[True](Bytes(unsafe_from_address=src), n, dst, capacity)
    return scan_lines[False](Bytes(unsafe_from_address=src), n, dst, capacity)


def scan_lines[probe: Bool](data: Bytes, n: Int, dst: Int, capacity: Int) -> Int:
    var i = left(data, 0, n) if probe else 0
    var count = 0
    var seen = False
    while i < n:
        var start = i
        var colon = n
        while i < n:
            var byte = Int(data[unsafe_offset=i])
            if newline(byte):
                break
            if byte == 58:
                colon = i
                i += 1
                # Additional colons in JSON are ordinary payload. All ASCII
                # splitlines separators are <= 30; scan the tail exactly.
                while i + WIDTH <= n:
                    var block = data.unsafe_load[width=WIDTH, alignment=1](i)
                    if block.le(UInt8(30)).reduce_or():
                        break
                    i += WIDTH
                while i < n and not newline(Int(data[unsafe_offset=i])):
                    i += 1
                break
            i += 1
            # The standard fields are <= 5 bytes. For plain model output
            # or long extension keys, look for either delimiter in parallel.
            if i == start + 8:
                while i + WIDTH <= n:
                    var key_block = data.unsafe_load[width=WIDTH, alignment=1](i)
                    if (key_block.le(UInt8(30)) | key_block.eq(UInt8(58))).reduce_or():
                        break
                    i += WIDTH
        var stop = i
        if i < n:
            var cr = data[unsafe_offset=i] == 13
            i += 1
            if cr and i < n and data[unsafe_offset=i] == 10:
                i += 1
        var kind = 0
        var a = 0
        var b = 0
        var c = stop
        var d = stop
        if start != stop:
            seen = True
            if colon == start:
                kind = 1
                c = left(data, start + 1, stop)
                d = right(data, c, stop)
            else:
                a = left(data, start, min(colon, stop))
                b = right(data, a, min(colon, stop))
                if probe:
                    var last = i == n and data[unsafe_offset=n - 1] != 13 and data[unsafe_offset=n - 1] != 10
                    if not last and colon == n:
                        return 0
                    if field(data, a, b, last) == 0:
                        return 0
                    continue
                kind = 4
                if colon < stop:
                    kind = field(data, a, b, False)
                    if kind == 0:
                        kind = 4
                    c = colon + 1
                    if c < stop and data[unsafe_offset=c] == 32:
                        c += 1
                    if kind == 2:
                        c = left(data, c, stop)
                        d = right(data, c, stop)
        if not probe:
            if count >= capacity:
                return -1
            var rows = Rows(unsafe_from_address=dst)
            rows[unsafe_offset=count * 5] = Int32(kind)
            rows[unsafe_offset=count * 5 + 1] = Int32(a)
            rows[unsafe_offset=count * 5 + 2] = Int32(b)
            rows[unsafe_offset=count * 5 + 3] = Int32(c)
            rows[unsafe_offset=count * 5 + 4] = Int32(d)
            count += 1
    return Int(seen) if probe else count
