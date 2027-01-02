def _bare_key(s: String) -> Bool:
    for byte in s.as_bytes():
        var b = Int(byte)
        if not (97 <= b <= 122 or 65 <= b <= 90 or 48 <= b <= 57 or b == 45 or b == 95):
            return False
    return s.byte_length() != 0


def _hex_digit(n: Int) -> String:
    return chr(n + (48 if n < 10 else 87))


def format_key_part(part: String) -> String:
    if _bare_key(part):
        return part.copy()
    var result = String(capacity_bytes=part.byte_length() + 2)
    result.write('"')
    for c in part.codepoints():
        var n = Int(c)
        if n == 34 or n == 92:
            result.write("\\", c)
        elif n == 8:
            result.write("\\b")
        elif n == 10:
            result.write("\\n")
        elif n == 12:
            result.write("\\f")
        elif n == 13:
            result.write("\\r")
        elif (n < 32 and n != 9) or n == 127:
            result.write("\\u00", _hex_digit(n >> 4), _hex_digit(n & 15))
        else:
            result.write(c)
    result.write('"')
    return result^
