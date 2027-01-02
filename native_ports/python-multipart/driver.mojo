from std.sys import argv
from port import _parseparam


def main():
    var args = argv()
    for i in range(1, len(args)):
        var fields = _parseparam(args[i])
        print(len(fields))
        for j in range(len(fields)):
            print(fields[j])
