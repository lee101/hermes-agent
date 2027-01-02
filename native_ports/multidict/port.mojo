def estimate_log2_keysize(n: Int) -> Int:
    # 7 == HT_MINSIZE - 1
    var size = ((n * 3 + 1) // 2) | 7
    var bits = 0
    while size > 0:
        bits += 1
        size >>= 1
    return bits
