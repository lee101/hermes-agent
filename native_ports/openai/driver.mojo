from std.sys import argv
from port import coerce_boolean


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(coerce_boolean(args[i]))
