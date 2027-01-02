from std.sys import argv
from port import canonicalize_name


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        print(canonicalize_name(args[i]))
