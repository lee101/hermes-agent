from std.sys import argv
from port import colored


def main() raises:
    var args = argv()
    if len(args) % 2 != 1:
        raise Error("expected COLOR TEXT pairs")
    for i in range(1, len(args), 2):
        print(colored(args[i + 1], args[i]))
