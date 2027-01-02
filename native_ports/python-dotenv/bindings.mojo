"""Binding grammar for python-dotenv 1.2.4; see ../notices/python-dotenv/LICENSE."""

comptime Chars = Pointer[UInt32, MutAnyOrigin]


def at(s: Chars, n: Int, i: Int) -> Int:
    return Int(s[unsafe_offset=i]) if i < n else -1


def newline(c: Int) -> Bool:
    return c == 10 or c == 13


def space(c: Int) -> Bool:
    # Python Unicode regex \s, including the four ASCII information separators.
    return (
        9 <= c <= 13 or 28 <= c <= 32 or c == 133 or c == 160 or c == 5760
        or 8192 <= c <= 8202 or c == 8232 or c == 8233 or c == 8239
        or c == 8287 or c == 12288
    )


def horizontal(c: Int) -> Bool:
    return space(c) and not newline(c)


def skip(s: Chars, n: Int, start: Int) -> Int:
    var i = start
    while horizontal(at(s, n, i)):
        i += 1
    return i


def escape(c: Int, quote: Int) -> Int:
    if c == 92 or c == 39 or c == quote:
        return c
    if quote == 34:
        if c == 97:
            return 7
        if c == 98:
            return 8
        if c == 102:
            return 12
        if c == 110:
            return 10
        if c == 114:
            return 13
        if c == 116:
            return 9
        if c == 118:
            return 11
    return -1


def unescape(s: Chars, start: Int, end: Int, quote: Int) -> Int:
    var i = start
    var dst = start
    while i < end:
        var c = at(s, end, i)
        i += 1
        if c == 92:
            var decoded = escape(at(s, end, i), quote)
            if decoded >= 0:
                c = decoded
                i += 1
        s[unsafe_offset=dst] = UInt32(c)
        dst += 1
    return dst


@export("jojo_dotenv_bindings_v1")
def bindings(src: Int, n: Int, dst: Int, capacity: Int) abi("C") -> Int:
    # Mutable UTF-32 scratch copy. Rows: original end, line, key bounds,
    # value bounds, error. Negative starts denote absent key/value.
    if src == 0 or dst == 0 or n < 0 or n > 262144 or capacity < 0:
        return -1
    var s = Chars(unsafe_from_address=src)
    var rows = Pointer[Int, MutAnyOrigin](unsafe_from_address=dst)
    var i = 0
    var count = 0
    var line = 1
    var budget = 4 * n
    while i < n:
        if count >= capacity:
            return -1
        var mark = i
        while space(at(s, n, i)):
            i += 1
        var whitespace_only = i == n
        if (
            at(s, n, i) == 101 and at(s, n, i + 1) == 120
            and at(s, n, i + 2) == 112 and at(s, n, i + 3) == 111
            and at(s, n, i + 4) == 114 and at(s, n, i + 5) == 116
            and horizontal(at(s, n, i + 6))
        ):
            i = skip(s, n, i + 6)
        var key = -1
        var key_end = -1
        var value = -1
        var value_end = -1
        var quote = 0
        var bad = False
        if at(s, n, i) == 39:
            key = i + 1
            key_end = key
            while key_end < n and at(s, n, key_end) != 39:
                key_end += 1
            bad = key_end == n or key_end == key
            if not bad:
                i = key_end + 1
        elif not whitespace_only and at(s, n, i) != 35:
            key = i
            while i < n:
                var c = at(s, n, i)
                if c == 61 or c == 35 or space(c):
                    break
                i += 1
            key_end = i
            bad = key == key_end
        i = skip(s, n, i)
        if not bad and at(s, n, i) == 61:
            var eq = i
            i = skip(s, n, i + 1)
            var first = at(s, n, i)
            if first == 34 or first == 39:
                quote = first
                value = i + 1
                value_end = value
                while value_end < n and at(s, n, value_end) != quote:
                    budget -= 1
                    if budget < 0:
                        return -1
                    value_end += 2 if at(s, n, value_end) == 92 else 1
                bad = value_end >= n
                if not bad:
                    i = value_end + 1
            else:
                value = i
                value_end = i
                while i < n and not newline(at(s, n, i)):
                    var c = at(s, n, i)
                    if c == 35 and i > eq + 1 and space(at(s, n, i - 1)):
                        break
                    i += 1
                    if not space(c):
                        value_end = i
        i = skip(s, n, i)
        if at(s, n, i) == 35:
            while i < n and not newline(at(s, n, i)):
                i += 1
        if bad or (i < n and not newline(at(s, n, i))):
            bad = True
            key = -1
            value = -1
            while i < n and not newline(at(s, n, i)):
                i += 1
        if i < n:
            # Error recovery consumes only CR, unlike a valid CRLF ending.
            i += 2 if not bad and at(s, n, i) == 13 and at(s, n, i + 1) == 10 else 1
        var base = count * 7
        rows[unsafe_offset=base] = i
        rows[unsafe_offset=base + 1] = line
        for j in range(mark, i):
            var c = at(s, n, j)
            if c == 13 or (c == 10 and (j == mark or at(s, n, j - 1) != 13)):
                line += 1
        if not bad and quote != 0:
            value_end = unescape(s, value, value_end, quote)
        rows[unsafe_offset=base + 2] = key
        rows[unsafe_offset=base + 3] = key_end
        rows[unsafe_offset=base + 4] = value
        rows[unsafe_offset=base + 5] = value_end
        rows[unsafe_offset=base + 6] = Int(bad)
        count += 1
    return count
