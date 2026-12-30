"""Longest suffix/prefix overlap. Buffers contain Python code points, not UTF-8 bytes."""
comptime Words = Pointer[UInt32, MutAnyOrigin]


@export("jojo_overlap_v1")
def overlap(left: Int, right: Int, scratch: Int, n: Int, minimum: Int) abi("C") -> Int:
    if n < minimum or minimum < 1 or n > 4194304:
        return -1
    if left == 0 or right == 0 or scratch == 0:
        return -1
    var a = Words(unsafe_from_address=left)
    var b = Words(unsafe_from_address=right)
    var prefix = Words(unsafe_from_address=scratch)
    prefix[unsafe_offset=0] = 0
    var matched = 0
    for i in range(1, n):
        while matched > 0 and b[unsafe_offset=i] != b[unsafe_offset=matched]:
            matched = Int(prefix[unsafe_offset=matched - 1])
        if b[unsafe_offset=i] == b[unsafe_offset=matched]:
            matched += 1
        prefix[unsafe_offset=i] = UInt32(matched)
    matched = 0
    for i in range(n):
        while matched > 0 and a[unsafe_offset=i] != b[unsafe_offset=matched]:
            matched = Int(prefix[unsafe_offset=matched - 1])
        if a[unsafe_offset=i] == b[unsafe_offset=matched]:
            matched += 1
    return matched if matched >= minimum else 0
