def ensure_binary(s: String) -> List[UInt8]:
    var result = List[UInt8]()
    for b in s.as_bytes():
        result.append(b)
    return result^


def ensure_binary(s: List[UInt8]) -> List[UInt8]:
    return s.copy()
