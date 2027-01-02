from std.sys import argv
from port import preserve_literal


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(preserve_literal(args[i]))
