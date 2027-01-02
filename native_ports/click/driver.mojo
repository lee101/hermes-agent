from std.sys import argv
from port import strip_ansi


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(strip_ansi(args[i]))
