from std.sys import argv
from port import _literal_type_check


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        if _literal_type_check(args[i].copy()):
            print("ok")
        else:
            print("TypeError")
