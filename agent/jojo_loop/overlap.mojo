"""Longest suffix/prefix overlap. One lane per code point, never a UTF-8 fragment."""
from std.sys.info import simd_width_of

comptime Words = Pointer[UInt32, MutAnyOrigin]


@always_inline
def verify[dt: DType](
    a: Pointer[Scalar[dt], MutAnyOrigin], b: Pointer[Scalar[dt], MutAnyOrigin],
    offset: Int, n: Int, mut budget: Int,
) -> Bool:
    comptime W = simd_width_of[dt]()
    var i = 0
    while offset + i + W <= n:
        budget -= W
        if a.unsafe_load[width=W](offset + i) != b.unsafe_load[width=W](i):
            return False
        i += W
    while offset + i < n:
        budget -= 1
        if a[unsafe_offset=offset + i] != b[unsafe_offset=i]:
            return False
        i += 1
    return True


def direct[dt: DType](left: Int, right: Int, n: Int, minimum: Int) -> Int:
    comptime W = simd_width_of[dt]()
    var a = Pointer[Scalar[dt], MutAnyOrigin](unsafe_from_address=left)
    var b = Pointer[Scalar[dt], MutAnyOrigin](unsafe_from_address=right)
    var first = b[unsafe_offset=0]
    var anchor = b[unsafe_offset=minimum - 1]
    var stop = n - minimum + 1
    # Filter possible starts in longest-first order. Bound exact comparisons
    # even for periodic input: request linear KMP after two buffers of work.
    var budget = 2 * n
    var i = 0
    while i + W <= stop:
        var front = a.unsafe_load[width=W](i)
        var back = a.unsafe_load[width=W](i + minimum - 1)
        var candidates = front.eq(first) & back.eq(anchor)
        if candidates.reduce_or():
            for lane in range(W):
                if candidates[lane]:
                    if verify[dt](a, b, i + lane, n, budget):
                        return n - i - lane
                    if budget <= 0:
                        return -1
        i += W
    while i < stop:
        if a[unsafe_offset=i] == first and a[unsafe_offset=i + minimum - 1] == anchor:
            if verify[dt](a, b, i, n, budget):
                return n - i
            if budget <= 0:
                return -1
        i += 1
    return 0


@export("jojo_direct_overlap_v1")
def direct_overlap(left: Int, right: Int, n: Int, minimum: Int, width: Int) abi("C") -> Int:
    if left == 0 or right == 0 or n < minimum or minimum < 1 or n > 4194304:
        return -1
    if width == 1:
        return direct[DType.uint8](left, right, n, minimum)
    if width == 4:
        return direct[DType.uint32](left, right, n, minimum)
    return -1


@export("jojo_ascii_overlap_v1")
def ascii_overlap(left: Int, right: Int, scratch: Int, n: Int, minimum: Int) abi("C") -> Int:
    return kmp[DType.uint8](left, right, scratch, n, minimum)


@export("jojo_overlap_v1")
def overlap(left: Int, right: Int, scratch: Int, n: Int, minimum: Int) abi("C") -> Int:
    return kmp[DType.uint32](left, right, scratch, n, minimum)


def kmp[dt: DType](left: Int, right: Int, scratch: Int, n: Int, minimum: Int) -> Int:
    if n < minimum or minimum < 1 or n > 4194304:
        return -1
    if left == 0 or right == 0 or scratch == 0:
        return -1
    var a = Pointer[Scalar[dt], MutAnyOrigin](unsafe_from_address=left)
    var b = Pointer[Scalar[dt], MutAnyOrigin](unsafe_from_address=right)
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
