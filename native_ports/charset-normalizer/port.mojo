def identify_sig_or_bom(data: List[UInt8]) -> Tuple[String, Int]:
    var n = len(data)
    # UTF-32 LE shares its first two bytes with UTF-16 LE.
    if n >= 4:
        if data[0] == 255 and data[1] == 254 and data[2] == 0 and data[3] == 0:
            return ("utf_32", 4)
        if data[0] == 0 and data[1] == 0 and data[2] == 254 and data[3] == 255:
            return ("utf_32", 4)
    if n >= 3:
        if data[0] == 239 and data[1] == 187 and data[2] == 191:
            return ("utf_8", 3)
    if n >= 2:
        if (data[0] == 255 and data[1] == 254) or (data[0] == 254 and data[1] == 255):
            return ("utf_16", 2)
    return ("", 0)
