from std.sys import argv
from port import _is_ascii


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(_is_ascii(args[i]))
