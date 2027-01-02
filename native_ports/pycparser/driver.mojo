from std.sys import argv
from port import _repr


def main() raises:
    var args = argv()
    var rows = List[List[Int]]()
    var i = 1
    while i < len(args):
        var count = Int(args[i])
        i += 1
        if count < 0 or count > len(args) - i:
            raise Error("invalid row length")
        var row = List[Int]()
        for _ in range(count):
            row.append(Int(args[i]))
            i += 1
        rows.append(row^)
    print(_repr(rows))
