from std.sys import argv
from port import code_escape


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(code_escape(args[i]))
