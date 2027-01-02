def split_cmd(cmd: String) raises -> List[String]:
    var data = cmd.as_bytes()
    var n = len(data)
    var words = List[String]()
    var word = String()
    var active = False
    var quote: UInt8 = 0
    var i = 0
    var start = 0
    while i < n:
        var c = data[i]
        if quote == 0 and (c == 32 or c == 9 or c == 10 or c == 13):
            word += cmd[byte=start:i]
            if active:
                words.append(word^)
                word = String()
                active = False
            i += 1
            start = i
            continue
        active = True
        if quote == 0 and (c == 39 or c == 34):
            word += cmd[byte=start:i]
            quote = c
        elif quote != 0 and c == quote:
            word += cmd[byte=start:i]
            quote = 0
        elif c == 92 and quote != 39:
            word += cmd[byte=start:i]
            i += 1
            if i == n:
                raise Error("No escaped character")
            if quote == 34 and data[i] != 34 and data[i] != 92:
                word += "\\"
            start = i
            i += 1
            continue
        else:
            i += 1
            continue
        i += 1
        start = i
    if quote != 0:
        raise Error("No closing quotation")
    if active:
        word += cmd[byte=start:n]
        words.append(word^)
    return words^
