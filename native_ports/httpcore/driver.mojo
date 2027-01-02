from std.sys import argv
from httpcore.port import ascii_header


def main():
    var args = argv()
    for i in range(1, len(args)):
        if ascii_header(args[i]):
            print(1)
        else:
            print(0)
