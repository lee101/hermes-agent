comptime Bytes = Pointer[UInt8, MutAnyOrigin]


@export("jojo_markup_escape_v1")
def escape(src: Int, n: Int, dst: Int, capacity: Int) abi("C") -> Int:
    # Separate buffers. Each input backslash and opening bracket can
    # contribute at most one extra byte, including a final lone backslash.
    if src == 0 or dst == 0 or n < 0 or n > 1048576 or capacity < 2 * n:
        return -1
    var data = Bytes(unsafe_from_address=src)
    var result = Bytes(unsafe_from_address=dst)
    var size = 0
    var start = 0
    var i = 0
    while i + 2 < n:
        if data[unsafe_offset=i] != 91:
            i += 1
            continue
        var c = data[unsafe_offset=i + 1]
        if not ((c >= 97 and c <= 122) or c == 35 or c == 47 or c == 64):
            i += 1
            continue
        var end = i + 2
        while end < n and data[unsafe_offset=end] != 91 and data[unsafe_offset=end] != 93:
            end += 1
        if end == n or data[unsafe_offset=end] == 91:
            i = end
            continue
        # All cuts are at ASCII boundaries. Double the preceding slash run.
        var back = i
        while back > start and data[unsafe_offset=back - 1] == 92:
            back -= 1
        for j in range(start, i):
            result[unsafe_offset=size] = data[unsafe_offset=j]
            size += 1
        for _ in range(i - back + 1):
            result[unsafe_offset=size] = 92
            size += 1
        start = i
        i = end + 1
    for j in range(start, n):
        result[unsafe_offset=size] = data[unsafe_offset=j]
        size += 1
    if n > 0 and data[unsafe_offset=n - 1] == 92 and (n == 1 or data[unsafe_offset=n - 2] != 92):
        result[unsafe_offset=size] = 92
        size += 1
    return size
