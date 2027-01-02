from std.sys import argv
from port import _default_init_alias_for


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        print(_default_init_alias_for(args[i]))
