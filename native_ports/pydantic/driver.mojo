from std.sys import argv
from port import to_snake


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        print(to_snake(args[i]))
