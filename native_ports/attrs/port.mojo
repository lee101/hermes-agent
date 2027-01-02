def _default_init_alias_for(name: String) raises -> String:
    var n = name.byte_length()
    if n > 1048576:
        raise Error("name exceeds supported byte length")
    var data = name.as_bytes()
    var start = 0
    while start < n and data[start] == 95:
        start += 1
    var result = List[UInt8](length=n - start, fill=0)
    for i in range(start, n):
        result[i - start] = data[i]
    return String(from_utf8=result^)
