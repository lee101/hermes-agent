"""Shared infrastructure for provider replay and error normalization."""

def quote(text: String, compact: Bool = False) -> String:
    var out = String("\"")
    var digits = String("0123456789abcdef")
    for c in text.codepoints():
        var code = Int(UInt32(c))
        # HTTPX json= uses Python's short escapes. Preserve replay output.
        if compact and code == 8:
            out += "\\b"
        elif compact and code == 9:
            out += "\\t"
        elif compact and code == 10:
            out += "\\n"
        elif compact and code == 12:
            out += "\\f"
        elif compact and code == 13:
            out += "\\r"
        elif code < 32:
            var hi = code >> 4
            var lo = code & 15
            out.write("\\u00", digits[byte=hi:hi+1], digits[byte=lo:lo+1])
        else:
            if code == 34 or code == 92:
                out += "\\"
            out.write(c)
    out += "\""
    return out^


def word(b: Int) raises -> Bool:
    if b >= 128:
        raise Error("non-ASCII status boundary")
    return b == 95 or 48 <= b <= 57 or 65 <= b <= 90 or 97 <= b <= 122


def status(text: String) raises -> Int:
    # Hermes takes the first standalone 100..599, not arbitrary three-digit substrings.
    var data = text.as_bytes()
    var n = len(data)
    for i in range(n):
        if not (49 <= Int(data[i]) <= 53):
            continue
        if i + 1 < n and data[i + 1] >= 128:
            raise Error("non-ASCII status digits")
        if i + 2 >= n or not (48 <= Int(data[i + 1]) <= 57):
            continue
        if data[i + 2] >= 128:
            raise Error("non-ASCII status digits")
        if not (48 <= Int(data[i + 2]) <= 57):
            continue
        if (i > 0 and word(Int(data[i - 1]))) or (i + 3 < n and word(Int(data[i + 3]))):
            continue
        return Int(data[i]) * 100 + Int(data[i + 1]) * 10 + Int(data[i + 2]) - 48 * 111
    return 0
