def split_address_port_from_string(address: String) raises -> Tuple[String, Int]:
    var host: String
    var suffix: String
    if address.startswith("["):
        var parts = address.split("]:")
        if len(parts) != 2:
            raise Error("Invalid address + port")
        var inner = parts[0].split("[")
        if len(inner) != 2:
            raise Error("Invalid address + port")
        host = String(inner[1])
        suffix = String(parts[1])
    else:
        var parts = address.split(":")
        if len(parts) != 2:
            raise Error("Invalid address + port")
        host = String(parts[0])
        suffix = String(parts[1])

    var digits = suffix.as_bytes()
    if len(digits) == 0 or len(digits) > 9:
        raise Error("Invalid address + port")
    var port = 0
    for i in range(len(digits)):
        var digit = Int(digits[i]) - 48
        if digit < 0 or digit > 9:
            raise Error("Invalid address + port")
        port = port * 10 + digit
    return (host^, port)
