from std.sys import argv
from port import format_four_bytes


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        var num = Int(args[i])
        print(format_four_bytes(num))
