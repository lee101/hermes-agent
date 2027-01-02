"""Native Mojo Base64URL encoding/decoding matching jwt.utils (PyJWT)."""
from std.memory import bitcast


comptime B64URL = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def base64url_encode(data: List[UInt8]) -> String:
    """RFC 4648 URL-safe base64 encoding without '=' padding."""
    var n = len(data)
    if n == 0:
        return ""
    var full = n // 3
    var rem = n - full * 3
    var out_len = full * 4 + (2 if rem == 1 else (3 if rem == 2 else 0))
    var out = List[UInt8](unsafe_uninit_length=out_len)
    var alpha = B64URL.as_bytes()
    var table = Pointer[UInt8, ImmutAnyOrigin](unsafe_from_address=Int(alpha.unsafe_ptr()))
    var src = Pointer[UInt8, ImmutAnyOrigin](unsafe_from_address=Int(data.unsafe_ptr()))
    var out_ptr = Pointer[UInt8, MutAnyOrigin](unsafe_from_address=Int(out.unsafe_ptr()))
    var i = 0
    var j = 0
    while i + 16 <= n:
        var v = src.unsafe_load[width=16](i)
        var shuf = v.shuffle[2, 1, 0, 0, 5, 4, 3, 3, 8, 7, 6, 6, 11, 10, 9, 9]()
        var w = bitcast[DType.uint32, 4](shuf)
        var packed = (
            ((w >> 18) & 0x3F)
            | ((w >> 4) & 0x3F00)
            | ((w << 10) & 0x3F0000)
            | ((w & 0x3F) << 24)
        )
        var x = bitcast[DType.uint8, 16](packed)
        var ascii = x + 65
        ascii = x.ge(26).select(x + 71, ascii)
        ascii = x.ge(52).select(x - 4, ascii)
        ascii = x.eq(62).select(SIMD[DType.uint8, 16](45), ascii)
        ascii = x.eq(63).select(SIMD[DType.uint8, 16](95), ascii)
        out_ptr.unsafe_store(j, ascii)
        i += 12
        j += 16
    var limit = full * 3
    while i < limit:
        var v = (Int(src[unsafe_offset=i]) << 16) | (Int(src[unsafe_offset=i + 1]) << 8) | Int(src[unsafe_offset=i + 2])
        out_ptr[unsafe_offset=j] = table[unsafe_offset=(v >> 18) & 63]
        out_ptr[unsafe_offset=j + 1] = table[unsafe_offset=(v >> 12) & 63]
        out_ptr[unsafe_offset=j + 2] = table[unsafe_offset=(v >> 6) & 63]
        out_ptr[unsafe_offset=j + 3] = table[unsafe_offset=v & 63]
        i += 3
        j += 4
    if rem == 1:
        var v = Int(src[unsafe_offset=i]) << 16
        out_ptr[unsafe_offset=j] = table[unsafe_offset=(v >> 18) & 63]
        out_ptr[unsafe_offset=j + 1] = table[unsafe_offset=(v >> 12) & 63]
    elif rem == 2:
        var v = (Int(src[unsafe_offset=i]) << 16) | (Int(src[unsafe_offset=i + 1]) << 8)
        out_ptr[unsafe_offset=j] = table[unsafe_offset=(v >> 18) & 63]
        out_ptr[unsafe_offset=j + 1] = table[unsafe_offset=(v >> 12) & 63]
        out_ptr[unsafe_offset=j + 2] = table[unsafe_offset=(v >> 6) & 63]
    _ = alpha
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
