def strip_ansi(value: String) -> String:
    """Remove complete ESC [ parameter* intermediate* final sequences."""
    var data = value.as_bytes()
    var n = len(data)
    var result = String()
    var start = 0
    var i = 0
    while i + 1 < n:
        if data[i] != 27 or data[i + 1] != 91:
            i += 1
            continue
        var end = i + 2
        while end < n and data[end] >= 48 and data[end] <= 63:
            end += 1
        while end < n and data[end] >= 32 and data[end] <= 47:
            end += 1
        if end < n and data[end] >= 64 and data[end] <= 126:
            # Only ASCII delimiters define slice boundaries, even with UTF-8.
            result += value[byte=start:i]
            end += 1
            start = end
        i = end
    result += value[byte=start:n]
    return result^
