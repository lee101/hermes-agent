from std.sys import argv
from port import normalize_file


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(normalize_file(args[i]))
