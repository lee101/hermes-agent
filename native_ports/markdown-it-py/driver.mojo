from std.sys import argv
from port import isValidEntityCode


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        var c = Int(args[i])
        if isValidEntityCode(c):
            print(1)
        else:
            print(0)
