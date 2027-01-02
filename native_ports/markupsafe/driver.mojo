from std.sys import argv
from port import _escape_inner


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(_escape_inner(args[i]))
