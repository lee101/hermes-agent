"""Native Mojo Base64URL encoding/decoding matching jwt.utils (PyJWT)."""


comptime B64URL = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def base64url_encode(data: List[UInt8]) -> String:
    """RFC 4648 URL-safe base64 encoding without '=' padding."""
    var alpha = B64URL.as_bytes()
    var n = len(data)
    var out = List[UInt8](capacity=((n + 2) // 3) * 4)
    var i = 0
    while i + 3 <= n:
        var v = (Int(data[i]) << 16) | (Int(data[i + 1]) << 8) | Int(data[i + 2])
        out.append(alpha[(v >> 18) & 63])
        out.append(alpha[(v >> 12) & 63])
        out.append(alpha[(v >> 6) & 63])
        out.append(alpha[v & 63])
        i += 3
    var rem = n - i
    if rem == 1:
        var v = Int(data[i]) << 16
        out.append(alpha[(v >> 18) & 63])
        out.append(alpha[(v >> 12) & 63])
    elif rem == 2:
        var v = (Int(data[i]) << 16) | (Int(data[i + 1]) << 8)
        out.append(alpha[(v >> 18) & 63])
        out.append(alpha[(v >> 12) & 63])
        out.append(alpha[(v >> 6) & 63])
    return String(unsafe_from_utf8=out^)


def _b64_val(b: UInt8) -> Int:
    var c = Int(b)
    if 65 <= c <= 90:
        return c - 65
    if 97 <= c <= 122:
        return c - 97 + 26
    if 48 <= c <= 57:
        return c - 48 + 52
    if c == 45 or c == 43:  # '-' or '+'
        return 62
    if c == 95 or c == 47:  # '_' or '/'
        return 63
    return -1


def base64url_decode(s: String) raises -> List[UInt8]:
    """Decode unpadded or padded base64url bytes."""
    var raw = s.as_bytes()
    var n = len(raw)
    while n > 0 and raw[n - 1] == 61:  # strip '='
        n -= 1
    if n % 4 == 1:
        raise Error("invalid base64url length")
    var out = List[UInt8](capacity=(n * 3) // 4)
    var i = 0
    while i + 4 <= n:
        var a = _b64_val(raw[i])
        var b = _b64_val(raw[i + 1])
        var c = _b64_val(raw[i + 2])
        var d = _b64_val(raw[i + 3])
        if a < 0 or b < 0 or c < 0 or d < 0:
            raise Error("invalid base64url character")
        var v = (a << 18) | (b << 12) | (c << 6) | d
        out.append(UInt8((v >> 16) & 255))
        out.append(UInt8((v >> 8) & 255))
        out.append(UInt8(v & 255))
        i += 4
    var rem = n - i
    if rem == 2:
        var a = _b64_val(raw[i])
        var b = _b64_val(raw[i + 1])
        if a < 0 or b < 0:
            raise Error("invalid base64url character")
        out.append(UInt8(((a << 2) | (b >> 4)) & 255))
    elif rem == 3:
        var a = _b64_val(raw[i])
        var b = _b64_val(raw[i + 1])
        var c = _b64_val(raw[i + 2])
        if a < 0 or b < 0 or c < 0:
            raise Error("invalid base64url character")
        var v = (a << 10) | (b << 4) | (c >> 2)
        out.append(UInt8((v >> 8) & 255))
        out.append(UInt8(v & 255))
    return out^
