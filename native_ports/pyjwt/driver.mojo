from std.sys import argv
from port import base64url_encode, base64url_decode


def hex_decode(s: String) -> List[UInt8]:
    var out = List[UInt8](capacity=s.byte_length() // 2)
    var b = s.as_bytes()
    var i = 0
    while i + 1 < len(b):
        var hi = Int(b[i])
        var lo = Int(b[i + 1])
        var hv = hi - 48 if hi <= 57 else (hi - 87 if hi >= 97 else hi - 55)
        var lv = lo - 48 if lo <= 57 else (lo - 87 if lo >= 97 else lo - 55)
        out.append(UInt8((hv << 4) | lv))
        i += 2
    return out^


def hex_encode(data: List[UInt8]) -> String:
    comptime HEX = "0123456789abcdef"
    var hb = HEX.as_bytes()
    var out = List[UInt8](capacity=len(data) * 2)
    for v in data:
        out.append(hb[Int(v >> 4)])
        out.append(hb[Int(v & 15)])
    return String(unsafe_from_utf8=out^)


def main():
    var args = argv()
    var i = 1
    while i + 1 < len(args):
        var mode = args[i]
        var val = args[i + 1]
        if mode == "enc":
            print(base64url_encode(hex_decode(val)))
        else:
            try:
                print("OK:" + hex_encode(base64url_decode(val)))
            except:
                print("ERR")
        i += 2
