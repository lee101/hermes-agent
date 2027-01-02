from std.sys import argv
from port import parse_variables


def main():
    var args = argv()
    for i in range(1, len(args)):
        var tokens = parse_variables(args[i])
        for t in tokens:
            print(Int(t.variable), t.start, t.end, t.separator, end=";")
        print()
