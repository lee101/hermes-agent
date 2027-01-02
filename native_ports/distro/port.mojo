def _is_space(c: UInt8) -> Bool:
    return (c >= 9 and c <= 13) or (c >= 28 and c <= 32)


def _parse_lsb_release_content(line: String) -> List[String]:
    var data = line.as_bytes()
    var start = 0
    var end = len(data)
    while start < end and data[start] == 10:
        start += 1
    while end > start and data[end - 1] == 10:
        end -= 1
    var split = start
    while split < end and data[split] != 58:
        split += 1
    var result = List[String]()
    if split == end:
        return result^
    var key = List[UInt8]()
    for i in range(start, split):
        var c = data[i]
        if c == 32:
            c = 95
        elif c >= 65 and c <= 90:
            c += 32
        key.append(c)
    var left = split + 1
    while left < end and _is_space(data[left]):
        left += 1
    while end > left and _is_space(data[end - 1]):
        end -= 1
    var value = List[UInt8]()
    for i in range(left, end):
        value.append(data[i])
    result.append(String(unsafe_from_utf8=key^))
    result.append(String(unsafe_from_utf8=value^))
    return result^
