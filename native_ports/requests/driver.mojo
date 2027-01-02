from std.sys import argv
from port import requote_uri


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        print(requote_uri(args[i]))
