from std.bit import count_trailing_zeros, pop_count
from std.memory import pack_bits, stack_allocation


def _escape_inner(s: String, /) -> String:
    var n = s.byte_length()
    if n == 0:
        return s
    var data = s.as_bytes()
    var src = Pointer[UInt8, ImmutAnyOrigin](unsafe_from_address=Int(data.unsafe_ptr()))

    # Pass 1: 32-byte SIMD scan to count extra bytes needed; fast-path unchanged
    # strings with zero allocation. UTF-8 multi-byte sequences never contain
    # bytes < 0x80, so raw byte scanning is 100% UTF-8 safe.
    var extra = 0
    var i = 0
    while i + 32 <= n:
        var v = src.unsafe_load[width=32](i)
        var c4 = v.eq(38) | v.eq(39) | v.eq(34)
        var c3 = v.eq(60) | v.eq(62)
        extra += Int(pop_count(pack_bits(c4))) * 4 + Int(pop_count(pack_bits(c3))) * 3
        i += 32
    while i < n:
        var b = src[unsafe_offset=i]
        if b == 38 or b == 39 or b == 34:
            extra += 4
        elif b == 60 or b == 62:
            extra += 3
        i += 1
    if extra == 0:
        _ = data
        return s

    # Perfect hash for {34:'"', 38:'&', 39:"'", 60:'<', 62:'>'}:
    # slot = (b ^ (b >> 2)) & 7 -> {2, 7, 6, 3, 1}
    var words = stack_allocation[8, UInt64]()
    words[unsafe_offset=1] = 0x000000003b746726  # > -> &gt;  (4)
    words[unsafe_offset=2] = 0x0000003b34332326  # " -> &#34; (5)
    words[unsafe_offset=3] = 0x000000003b746c26  # < -> &lt;  (4)
    words[unsafe_offset=6] = 0x0000003b39332326  # ' -> &#39; (5)
    words[unsafe_offset=7] = 0x0000003b706d6126  # & -> &amp; (5)
    var lens = stack_allocation[8, UInt8]()
    lens[unsafe_offset=1] = 4
    lens[unsafe_offset=2] = 5
    lens[unsafe_offset=3] = 4
    lens[unsafe_offset=6] = 5
    lens[unsafe_offset=7] = 5

    # Allocate exact output length + 32 slack bytes so 8-byte unaligned stores never
    # overrun the buffer, then trim to out_len before constructing String.
    var out_len = n + extra
    var out = List[UInt8](unsafe_uninit_length=out_len + 32)
    var dst_addr = Int(out.unsafe_ptr())
    var dst = Pointer[UInt8, MutAnyOrigin](unsafe_from_address=dst_addr)
    var pos = 0
    i = 0

    # Pass 2: 32-byte SIMD bitmask + tzcnt + bulk copy + branchless escape table.
    # Bound i + 40 <= n guarantees any 8-byte load at i + prev (prev <= 32) stays in bounds.
    while i + 40 <= n:
        var v = src.unsafe_load[width=32](i)
        var sp = v.eq(38) | v.eq(60) | v.eq(62) | v.eq(34) | v.eq(39)
        var m = UInt32(pack_bits(sp))
        if m == 0:
            dst.unsafe_store(pos, v)
            i += 32
            pos += 32
            continue
        var prev = 0
        while m != 0:
            var tz = Int(count_trailing_zeros(m))
            var run = tz - prev
            if run <= 8:
                dst.unsafe_store(pos, src.unsafe_load[width=8](i + prev))
            else:
                var k = 0
                while k < run:
                    dst.unsafe_store(pos + k, src.unsafe_load[width=8](i + prev + k))
                    k += 8
            pos += run
            var b = src[unsafe_offset=i + tz]
            var slot = Int((b ^ (b >> 2)) & 7)
            Pointer[UInt64, MutAnyOrigin](unsafe_from_address=dst_addr + pos)[unsafe_offset=0] = words[unsafe_offset=slot]
            pos += Int(lens[unsafe_offset=slot])
            prev = tz + 1
            m &= m - 1
        var rem = 32 - prev
        if rem <= 8:
            dst.unsafe_store(pos, src.unsafe_load[width=8](i + prev))
        else:
            var k = 0
            while k < rem:
                dst.unsafe_store(pos + k, src.unsafe_load[width=8](i + prev + k))
                k += 8
        pos += rem
        i += 32

    comptime MASK: UInt64 = (
        (UInt64(1) << 34)
        | (UInt64(1) << 38)
        | (UInt64(1) << 39)
        | (UInt64(1) << 60)
        | (UInt64(1) << 62)
    )
    while i < n:
        var b = src[unsafe_offset=i]
        if b < 64 and ((MASK >> UInt64(b)) & 1) != 0:
            var slot = Int((b ^ (b >> 2)) & 7)
            Pointer[UInt64, MutAnyOrigin](unsafe_from_address=dst_addr + pos)[unsafe_offset=0] = words[unsafe_offset=slot]
            pos += Int(lens[unsafe_offset=slot])
        else:
            dst[unsafe_offset=pos] = b
            pos += 1
        i += 1

    out.resize(out_len, 0)
    _ = data
    return String(unsafe_from_utf8=out^)
