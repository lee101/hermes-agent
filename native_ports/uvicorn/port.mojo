def _safe(c: Int) -> Bool:
    return (
        97 <= c <= 122 or 65 <= c <= 90 or 48 <= c <= 57
        or c == 45 or c == 46 or c == 47 or c == 95 or c == 126
    )


def get_path_with_query_string(path: String, query: String) raises -> String:
    for b in query.as_bytes():
        if b > 127:
            raise Error("query must be ASCII")
    var data = path.as_bytes()
    var result = String(capacity_bytes=len(data) + query.byte_length() + 1)
    var digits = String("0123456789ABCDEF")
    var start = 0
    for i in range(len(data)):
        var c = Int(data[i])
        if not _safe(c):
            # Safe runs are ASCII; never slice into a multibyte character.
            if start < i:
                result += path[byte=start:i]
            var hi = c >> 4
            var lo = c & 15
            result += "%"
            result += digits[byte=hi:hi + 1]
            result += digits[byte=lo:lo + 1]
            start = i + 1
    if start < len(data):
        result += path[byte=start:len(data)]
    if query.byte_length() != 0:
        result.write("?", query)
    return result^
