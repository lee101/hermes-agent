from std.sys import argv
from port import pkcs7_pad, pkcs7_unpad


def hex_decode(s: String) raises -> List[UInt8]:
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


def main() raises:
    var args = argv()
    var i = 1
    while i + 2 < len(args):
        var mode = args[i]
        var bits = Int(args[i + 1])
        var data = hex_decode(args[i + 2])
        try:
            if mode == "pad":
                print("OK:" + hex_encode(pkcs7_pad(data, bits)))
            else:
                print("OK:" + hex_encode(pkcs7_unpad(data, bits)))
        except:
            print("ERR")
        i += 3
