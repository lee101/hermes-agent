from std.sys import argv
from port import Arg, _unpack_args


def main() raises:
    var args = argv()
    var items = List[Arg]()
    var i = 1
    while i < len(args):
        var kind = args[i].copy()
        i += 1
        var count = 1
        if kind == "f" or kind == "e":
            if i >= len(args):
                raise Error("missing descriptor length")
            count = Int(args[i])
            i += 1
        elif kind != "s":
            raise Error("unknown argument kind")
        if count < 0 or count > len(args) - i:
            raise Error("invalid descriptor length")
        var values = List[Int]()
        for _ in range(count):
            values.append(Int(args[i]))
            i += 1
        items.append(Arg(kind, values^))

    var result = _unpack_args(items)
    for item in result:
        print(item.kind)
        if item.kind != "s":
            print(len(item.values))
        for value in item.values:
            print(value)
