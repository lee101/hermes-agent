@export("jojo_route_prefix_v1")
def route_prefix(src: Int, n: Int, prefix: Int, size: Int) abi("C") -> Int:
    """Return the byte count to strip, zero for no match, or -1 on invalid buffers."""
    if n < 0 or size < 0:
        return -1
    if size == 0 or size > n:
        return 0
    if src == 0 or prefix == 0:
        return -1
    var path = Pointer[UInt8, MutAnyOrigin](unsafe_from_address=src)
    var root = Pointer[UInt8, MutAnyOrigin](unsafe_from_address=prefix)
    if size < n and path[unsafe_offset=size] != 47:
        return 0
    for i in range(size):
        if path[unsafe_offset=i] != root[unsafe_offset=i]:
            return 0
    return size


def get_route_path(path: String, root_path: String) -> String:
    var end = route_prefix(
        Int(path.as_bytes().unsafe_ptr()), path.byte_length(),
        Int(root_path.as_bytes().unsafe_ptr()), root_path.byte_length(),
    )
    return String(path[byte=end:]) if end > 0 else path
