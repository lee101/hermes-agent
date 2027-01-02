def _alnum(c: Int) -> Bool:
    return (c >= 48 and c <= 57) or (c >= 65 and c <= 90) or (c >= 97 and c <= 122)


def _unreserved(c: Int) -> Bool:
    return _alnum(c) or c == 45 or c == 46 or c == 95 or c == 126


def _hex(c: Int) -> Int:
    if c >= 48 and c <= 57:
        return c - 48
    var lower = c | 32
    if lower >= 97 and lower <= 102:
        return lower - 87
    return -1


def _quote(uri: String, decode: Bool) raises -> String:
    var data = uri.as_bytes()
    var result = String()
    var digits = String("0123456789ABCDEF")
    var i = 0
    while i < len(data):
        var c = Int(data[i])
        if decode and c == 37 and i + 2 < len(data):
            var a = Int(data[i + 1])
            var b = Int(data[i + 2])
            if a >= 128 or (_alnum(a) and b >= 128):
                raise Error("non-ASCII percent escape requires Unicode classification")
            if _alnum(a) and _alnum(b):
                var hi = _hex(a)
                var lo = _hex(b)
                if hi < 0 or lo < 0:
                    # Requests retries the original input, quoting every percent.
                    return _quote(uri, False)
                var decoded = hi * 16 + lo
                if _unreserved(decoded):
                    result += chr(decoded)
                    i += 3
                    continue
        # Reserved punctuation: !#$&'()*+,/:;=?@[]
        if (
            _unreserved(c) or (decode and c == 37) or c == 33 or c == 35 or c == 36
            or (c >= 38 and c <= 44) or c == 47 or c == 58 or c == 59
            or c == 61 or c == 63 or c == 64 or c == 91 or c == 93
        ):
            result += uri[byte=i:i + 1]
        else:
            var hi = c >> 4
            var lo = c & 15
            result += "%"
            result += digits[byte=hi:hi + 1]
            result += digits[byte=lo:lo + 1]
        i += 1
    return result^


def requote_uri(uri: String) raises -> String:
    return _quote(uri, True)
