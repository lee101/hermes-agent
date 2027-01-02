from std.sys import argv
from port import is_dumb_terminal


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(is_dumb_terminal(args[i]))
