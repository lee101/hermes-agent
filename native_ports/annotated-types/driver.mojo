from std.sys import argv
from port import expand_interval


def main() raises:
    var args = argv()
    if len(args) != 5:
        raise Error("expected gt ge lt le; use _ for absent bounds")
    var bounds = expand_interval(args[1], args[2], args[3], args[4])
    for bound in bounds:
        print(bound)
