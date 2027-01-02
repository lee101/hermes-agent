from std.bit import count_trailing_zeros
from std.memory import pack_bits


@always_inline
def _copy_span(
    dst: Pointer[UInt8, MutAnyOrigin],
    pos: Int,
    src: Pointer[UInt8, ImmutAnyOrigin],
    start: Int,
    run: Int,
):
    if run >= 32:
        var k = 0
        while k + 32 <= run:
            dst.unsafe_store(pos + k, src.unsafe_load[width=32](start + k))
            k += 32
        if k < run:
            dst.unsafe_store(
                pos + run - 32, src.unsafe_load[width=32](start + run - 32)
            )
    elif run >= 8:
        var k = 0
        while k + 8 <= run:
            dst.unsafe_store(pos + k, src.unsafe_load[width=8](start + k))
            k += 8
        if k < run:
            dst.unsafe_store(
                pos + run - 8, src.unsafe_load[width=8](start + run - 8)
            )
    else:
        for k in range(run):
            dst[unsafe_offset=pos + k] = src[unsafe_offset=start + k]


def strip_sequences(text: String) -> String:
    var n = text.byte_length()
    if n < 2:
        return text
    var data = text.as_bytes()
    var src = Pointer[UInt8, ImmutAnyOrigin](
        unsafe_from_address=Int(data.unsafe_ptr())
    )

    # Zero-allocation fast path: 32-byte SIMD scan for the first ESC (0x1b).
    var i = 0
    while i + 32 <= n:
        var m = UInt32(pack_bits(src.unsafe_load[width=32](i).eq(27)))
        if m != 0:
            i += Int(count_trailing_zeros(m))
            break
        i += 32
    while i + 1 < n and src[unsafe_offset=i] != 27:
        i += 1
    if i + 1 >= n:
        _ = data
        return text

    # Allocate n + 32 slack bytes so 32-byte SIMD stores never overrun dst.
    var out = List[UInt8](unsafe_uninit_length=n + 32)
    var dst = Pointer[UInt8, MutAnyOrigin](
        unsafe_from_address=Int(out.unsafe_ptr())
    )
    var pos = 0
    if i > 0:
        _copy_span(dst, 0, src, 0, i)
        pos = i

    while i + 1 < n:
        if src[unsafe_offset=i] != 27:
            var found = False
            while i + 32 <= n:
                var v = src.unsafe_load[width=32](i)
                var m = UInt32(pack_bits(v.eq(27)))
                dst.unsafe_store(pos, v)
                if m != 0:
                    var tz = Int(count_trailing_zeros(m))
                    pos += tz
                    i += tz
                    found = True
                    break
                pos += 32
                i += 32
            if not found:
                while i + 1 < n and src[unsafe_offset=i] != 27:
                    dst[unsafe_offset=pos] = src[unsafe_offset=i]
                    pos += 1
                    i += 1
            if i + 1 >= n:
                break
        if src[unsafe_offset=i + 1] != 91:
            dst[unsafe_offset=pos] = 27
            pos += 1
            i += 1
            continue
        var end = i + 2
        # Fast path for the common SGR reset sequence: ESC [ 0 m
        if (
            end + 1 < n
            and src[unsafe_offset=end] == 48
            and src[unsafe_offset=end + 1] == 109
        ):
            i = end + 2
            continue
        while end < n:
            var c = src[unsafe_offset=end]
            if (c - 48) > 11 or c == 58:
                break
            end += 1
        if end == n:
            # The shorter ESC [ match survives even when SGR is incomplete.
            var rem = n - (i + 2)
            if rem > 0:
                _copy_span(dst, pos, src, i + 2, rem)
                pos += rem
            i = n
            break
        if src[unsafe_offset=end] == 109:
            i = end + 1
        else:
            _copy_span(dst, pos, src, i, end - i)
            pos += end - i
            i = end

    if i < n:
        dst[unsafe_offset=pos] = src[unsafe_offset=i]
        pos += 1

    out.resize(pos, 0)
    _ = data
    return String(unsafe_from_utf8=out^)
