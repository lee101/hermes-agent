def canonicalize_name(name: String) raises -> String:
    """Normalize ASCII distribution names without validating their syntax."""
    var result = List[UInt8](capacity=name.byte_length())
    var separator = False
    for b in name.as_bytes():
        if b > 127:
            raise Error("expected an ASCII distribution name")
        if b == 45 or b == 46 or b == 95:
            if not separator:
                result.append(45)
            separator = True
        else:
            result.append(b + 32 if b >= 65 and b <= 90 else b)
            separator = False
    return String(unsafe_from_utf8=result^)


@export("jojo_package_name_v1")
def normalize(src: Int, n: Int, dst: Int, capacity: Int) abi("C") -> Int:
    if src == 0 or dst == 0 or n < 0 or n > 65536 or capacity < n:
        return -1
    var source = Pointer[UInt8, MutAnyOrigin](unsafe_from_address=src)
    var result = Pointer[UInt8, MutAnyOrigin](unsafe_from_address=dst)
    var buf = List[UInt8](capacity=n)
    for i in range(n):
        var b = source[unsafe_offset=i]
        if b > 127:
            return -1
        buf.append(b)
    try:
        var name = canonicalize_name(String(unsafe_from_utf8=buf^))
        var data = name.as_bytes()
        for i in range(len(data)):
            result[unsafe_offset=i] = data[i]
        return len(data)
    except:
        return -1
