from std.sys import argv
from port import _check_parse_mode


def main() raises:
    var args = argv()
    if len(args) != 2:
        raise Error("expected one parse_mode argument")
    print(Int(_check_parse_mode(args[1])))
