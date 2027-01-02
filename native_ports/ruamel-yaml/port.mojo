def preserve_literal(s: String) -> String:
    var data = s.as_bytes()
    var n = len(data)
    var result = String()
    var start = 0
    var i = 0
    while i < n:
        if data[i] != 13:
            i += 1
            continue
        result += s[byte=start:i]
        result += "\n"
        i += 1
        if i < n and data[i] == 10:
            i += 1
        start = i
    result += s[byte=start:n]
    return result^
