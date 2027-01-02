def convert_ipv6_sockaddr(host: String, port: Int, flowinfo: Int = 0, scope_id: Int = 0) -> Tuple[String, Int]:
    if scope_id != 0:
        var parts = host.split("%")
        var address = String(parts[0])
        address += "%"
        address += String(scope_id)
        return (address^, port)
    return (host, port)
