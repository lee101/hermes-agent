def field(value: String) -> String:
    if value.byte_length() == 0:
        return String("-")
    return String("+") + value


def split_netloc(netloc: String) -> String:
    var user = String("-")
    var password = String("-")
    var parts = netloc.split("@")
    var hostinfo = String(parts[len(parts) - 1])
    if len(parts) > 1:
        var info = String(parts[0])
        for i in range(1, len(parts) - 1):
            info += "@"
            info += parts[i]
        var creds = info.split(":")
        user = field(String(creds[0]))
        if len(creds) > 1:
            password = String("+") + String(creds[1])
            for i in range(2, len(creds)):
                password += ":"
                password += creds[i]

    var host: String
    var digits = String()
    var invalid = String("E\tInvalid IPv6 URL")
    if "[" in hostinfo:
        var opens = hostinfo.split("[")
        if len(opens) != 2 or opens[0].byte_length() != 0:
            return invalid^
        var closes = String(opens[1]).split("]")
        if len(closes) > 2:
            return invalid^
        host = String(closes[0])
        if len(closes) == 2 and closes[1].byte_length() > 0:
            var suffix = String(closes[1])
            var fields = suffix.split(":")
            if fields[0].byte_length() != 0:
                return invalid^
            digits = String(fields[1])
            for i in range(2, len(fields)):
                digits += ":"
                digits += fields[i]
    else:
        var fields = hostinfo.split(":")
        host = String(fields[0])
        if len(fields) > 1:
            digits = String(fields[1])
            for i in range(2, len(fields)):
                digits += ":"
                digits += fields[i]

    var result = String("O\t") + user + "\t" + password + "\t" + field(host) + "\t"
    if digits.byte_length() == 0:
        return result + "-"
    var number = 0
    for b in digits.as_bytes():
        var d = Int(b) - 48
        if d < 0 or d > 9:
            return String("E\tInvalid URL: port can't be converted to integer")
        if number <= 65535:
            number = number * 10 + d
    if number > 65535:
        return String("E\tPort out of range 0-65535")
    return result + "+" + String(number)
