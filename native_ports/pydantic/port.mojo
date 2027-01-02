@always_inline
def upper(c: UInt8) -> Bool:
    return c >= 65 and c <= 90


@always_inline
def lower(c: UInt8) -> Bool:
    return c >= 97 and c <= 122


@always_inline
def digit(c: UInt8) -> Bool:
    return c >= 48 and c <= 57


def to_snake(camel: String) raises -> String:
    var n = camel.byte_length()
    if n > 65536:
        raise Error("input too long")
    var data = camel.as_bytes()
    var result = List[UInt8]()
    var prev: UInt8 = 0
    for i in range(n):
        var c = data[i]
        if c < 32 or c > 126:
            raise Error("expected printable ASCII")
        # Inspect original case before emitting lowercase bytes.
        if upper(c):
            if lower(prev) or digit(prev) or (upper(prev) and i + 1 < n and lower(data[i + 1])):
                result.append(95)
            result.append(c + 32)
        else:
            if lower(prev) and digit(c):
                result.append(95)
            if c == 45:
                result.append(95)
            else:
                result.append(c)
        prev = c
    return String(from_utf8=result^)
