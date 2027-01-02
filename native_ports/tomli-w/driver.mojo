from std.sys import argv
from port import format_key_part


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(format_key_part(args[i]))
