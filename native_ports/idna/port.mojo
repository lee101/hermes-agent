def check_hyphen_ok(label: String) -> String:
    var data = label.as_bytes()
    var position = 0
    var third_hyphen = False
    for i in range(len(data)):
        # UTF-8 continuation bytes do not start a code point.
        if (data[i] & 0xC0) == 0x80:
            continue
        if position == 2:
            third_hyphen = data[i] == 45
        if position == 3:
            if third_hyphen and data[i] == 45:
                return "hyphen_3_4"
            break
        position += 1
    if len(data) > 0:
        if data[0] == 45 or data[len(data) - 1] == 45:
            return "hyphen_start_end"
    return "True"
