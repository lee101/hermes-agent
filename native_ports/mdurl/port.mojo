def _hex_digit(b: UInt8) -> Bool:
    var folded = b | 32
    return (b >= 48 and b <= 57) or (folded >= 97 and folded <= 102)


def _safe(b: UInt8) -> Bool:
    var folded = b | 32
    if (b >= 48 and b <= 57) or (folded >= 97 and folded <= 122):
        return True
    # In addition to letters and digits, allow ;/?:@&=+$,-_.!~*'()#
    return (
        b == 33 or b == 35 or b == 36 or (b >= 38 and b <= 47)
        or b == 58 or b == 59 or b == 61 or b == 63 or b == 64
        or b == 95 or b == 126
    )


def encode(string: String) -> String:
    var data = string.as_bytes()
    var digits = String("0123456789ABCDEF")
    var hex_chars = digits.as_bytes()
    var result = List[UInt8](capacity=len(data))
    for i in range(len(data)):
        var b = data[i]
        # Valid escapes need no skip: both following digits are also safe.
        if _safe(b) or (
            b == 37 and i + 2 < len(data)
            and _hex_digit(data[i + 1]) and _hex_digit(data[i + 2])
        ):
            result.append(b)
        else:
            result.append(37)
            result.append(hex_chars[Int(b >> 4)])
            result.append(hex_chars[Int(b & 15)])
    return String(unsafe_from_utf8=result^)
