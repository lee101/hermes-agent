def _validate_method(method: String) raises -> String:
    var data = method.as_bytes()
    var buf = List[UInt8]()
    for i in range(len(data)):
        var c = Int(data[i])
        if c >= 97 and c <= 122:
            c -= 32
        buf.append(UInt8(c))
    var upper = String(unsafe_from_utf8=buf^)
    if (upper == "GET" or upper == "POST" or upper == "PUT" or
        upper == "PATCH" or upper == "DELETE" or upper == "HEAD" or
        upper == "OPTIONS"):
        return upper^
    raise Error("Invalid HTTP method: " + method.copy() + ". Must be one of GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS")
