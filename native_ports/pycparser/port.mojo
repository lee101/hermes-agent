def _repr(obj: List[List[Int]]) -> String:
    var buf = List[UInt8]()
    buf.append(91)
    for i in range(len(obj)):
        if i > 0:
            buf.append(44)
            buf.append(10)
            buf.append(32)
        buf.append(91)
        for j in range(len(obj[i])):
            if j > 0:
                buf.append(44)
                buf.append(10)
                buf.append(32)
                buf.append(32)
            var number = String(obj[i][j])
            for byte in number.as_bytes():
                buf.append(byte)
        buf.append(10)
        buf.append(32)
        buf.append(93)
    buf.append(10)
    buf.append(93)
    return String(unsafe_from_utf8=buf^)
