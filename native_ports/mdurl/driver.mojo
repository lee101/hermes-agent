from std.sys import argv
from port import encode


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(encode(args[i]))
