def within_delta(dt1: Int, dt2: Int, delta: Int) -> Bool:
    var tolerance = Int128(delta)
    if tolerance < 0:
        tolerance = -tolerance
    var difference = Int128(dt1) - Int128(dt2)
    return -tolerance <= difference and difference <= tolerance
