def BCH_type_info(data: Int) raises -> Int:
    if data < 0 or data > 31:
        raise Error("QR format data must be in 0..31")
    var d = data << 10
    var shift = 4
    while shift >= 0:
        if (d & (1 << (shift + 10))) != 0:
            d ^= 0x537 << shift
        shift -= 1
    return ((data << 10) | d) ^ 0x5412
