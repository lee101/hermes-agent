from std.sys import argv
from port import BCH_type_info


def main() raises:
    var args = argv()
    if len(args) != 2:
        raise Error("usage: driver DATA")
    var data = Int(args[1])
    print(BCH_type_info(data))
