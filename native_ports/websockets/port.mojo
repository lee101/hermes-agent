def is_ipv6(host: String) -> Bool:
    if ":" not in host:
        return False
    var parts = host.split(":")
    var groups = 0
    var compressed = False
    for i in range(len(parts)):
        var n = parts[i].byte_length()
        if n == 0:
            if i == 0:
                if parts[1].byte_length() != 0:
                    return False
            elif i == len(parts) - 1:
                if parts[i - 1].byte_length() != 0:
                    return False
            else:
                if compressed:
                    return False
                compressed = True
            continue
        if n > 4:
            return False
        for b in parts[i].as_bytes():
            if not ((b >= 48 and b <= 57) or (b >= 65 and b <= 70) or (b >= 97 and b <= 102)):
                return False
        groups += 1
    if compressed:
        return groups < 8
    return groups == 8


def build_host(host: String, port: Int, secure: Bool, *, always_include_port: Bool = False) -> String:
    var result = String()
    if is_ipv6(host):
        result += "["
        result += host
        result += "]"
    else:
        result += host
    var default_port = 80
    if secure:
        default_port = 443
    if always_include_port or port != default_port:
        result += ":"
        result += String(port)
    return result^
