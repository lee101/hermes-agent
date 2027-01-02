from std.sys import argv
from port import usage_percent


def main() raises:
    var args = argv()
    if (len(args) - 1) % 2 != 0:
        raise Error("expected used total pairs")
    var i = 1
    while i < len(args):
        var used = Float64(Int(args[i]))
        var total = Float64(Int(args[i + 1]))
        print(usage_percent(used, total))
        i += 2
