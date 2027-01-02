from std.sys import argv
from port import words


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        print(words(args[i]))
