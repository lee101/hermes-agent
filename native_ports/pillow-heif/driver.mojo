from std.sys import argv
from port import Transformation, _crop


def main() raises:
    var args = argv()
    var transformations = List[Transformation]()
    var i = 1
    while i < len(args):
        if i + 1 >= len(args):
            raise Error("missing transformation length")
        var tag = args[i].copy()
        var count = Int(args[i + 1])
        i += 2
        if count < 0 or count > len(args) - i or (tag == "clap" and count < 4):
            raise Error("invalid transformation length")
        var values = List[Int]()
        for _ in range(count):
            values.append(Int(args[i]))
            i += 1
        transformations.append(Transformation(tag, values^))
    var result = _crop(transformations)
    print(len(result))
    for row in result:
        print(len(row))
        for value in row:
            print(value)
