# Appended to cells.mojo. Wrap runs of printable ASCII bytes, replacing
# separators only where the following whole word would exceed the budget.
@export("jojo_wrap_ascii_v1")
def wrap_ascii(src: Int, n: Int, first: Int, rest: Int) abi("C") -> Int:
    if src == 0 or n <= 0 or n > 1048576 or first <= 0 or rest <= 0:
        return -1
    var data = Bytes(unsafe_from_address=src)
    if data[unsafe_offset=0] == 32 or scan[0](data, n) < 0:
        return -1
    var i = 0
    var start = 0
    var end = 0
    var size = 0
    var budget = first
    while i < n:
        while i < n and data[unsafe_offset=i] == 32:
            i += 1
        if i == n:
            break
        var word = i
        while i < n and data[unsafe_offset=i] != 32:
            i += 1
        if i - start > budget and word > start:
            # Output cannot overtake input: each break consumes >=1 space.
            for j in range(start, end):
                data[unsafe_offset=size] = data[unsafe_offset=j]
                size += 1
            data[unsafe_offset=size] = 10
            size += 1
            start = word
            budget = rest
        end = i
    for j in range(start, end):
        data[unsafe_offset=size] = data[unsafe_offset=j]
        size += 1
    return size
