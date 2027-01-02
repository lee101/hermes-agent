def format_four_bytes(num: Int) -> String:
    var digits = String("0123456789ABCDEF")
    var buf = List[UInt8]()
    for i in range(4):
        var b = (num >> (24 - 8 * i)) & 255
        buf.append(92)
        buf.append(120)
        buf.append(digits.as_bytes()[b >> 4])
        buf.append(digits.as_bytes()[b & 15])
    return String(unsafe_from_utf8=buf^)
