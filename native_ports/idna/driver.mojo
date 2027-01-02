from std.sys import argv
from port import check_hyphen_ok


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(check_hyphen_ok(args[i]))
