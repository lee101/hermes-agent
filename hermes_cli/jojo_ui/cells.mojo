"""ASCII terminal width. Delegate non-ASCII and non-SGR controls to prompt_toolkit."""
from std.sys.info import simd_width_of

comptime Bytes = Pointer[UInt8, MutAnyOrigin]
comptime WIDTH = simd_width_of[DType.uint8]()


@always_inline
def scan[mode: Int](data: Bytes, n: Int) -> Int:
    var i = 0
    var cells = 0
    while i < n:
        if i + WIDTH <= n:
            var chunk = data.unsafe_load[width=WIDTH, alignment=1](i)
            if not (chunk.lt(32) | chunk.gt(126)).reduce_or():
                i += WIDTH
                cells += WIDTH
                continue
        # A mixed block can contain several short colour runs. Do not
        # rescan overlapping vectors for each printable byte before ESC.
        var stop = min(n, i + WIDTH)
        while i < stop:
            var c = Int(data[unsafe_offset=i])
            i += 1
            if 32 <= c <= 126:
                cells += 1
                continue
            comptime if mode == 2:
                if 9 <= c <= 13 or 28 <= c <= 31:
                    continue
            comptime if mode == 1:
                if c == 27 and i < n and data[unsafe_offset=i] == 91:
                    i += 1
                    var start = i
                    while i < n and i - start < 64:
                        var code = Int(data[unsafe_offset=i])
                        if code != 59 and not (48 <= code <= 57):
                            break
                        i += 1
                    if i < n and data[unsafe_offset=i] == 109:
                        i += 1
                        continue
            return -1
    return cells


@export("jojo_cells_v1")
def width(src: Int, n: Int, mode: Int) abi("C") -> Int:
    if src == 0 or n < 0 or n > 1048576:
        return -1
    var data = Bytes(unsafe_from_address=src)
    if mode == 1:
        return scan[1](data, n)
    if mode == 2:
        return scan[2](data, n)
    if mode == 0:
        return scan[0](data, n)
    return -1
