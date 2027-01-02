from std.sys import argv
from port import ensure_binary


def main() raises:
    var args = argv()
    if len(args) < 2:
        raise Error("expected str or bytes")
    var result: List[UInt8]
    if args[1] == "str":
        if len(args) != 3:
            raise Error("expected one string")
        result = ensure_binary(args[2].copy())
    elif args[1] == "bytes":
        var buf = List[UInt8]()
        for i in range(2, len(args)):
            var value = Int(args[i])
            if value < 0 or value > 255:
                raise Error("byte out of range")
            buf.append(UInt8(value))
        result = ensure_binary(buf)
    else:
        raise Error("expected str or bytes")
    for b in result:
        print(Int(b))
