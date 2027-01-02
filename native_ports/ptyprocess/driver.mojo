from std.sys import argv
from port import which


def main():
    var args = argv()
    var i = 1
    while i + 1 < len(args):
        var res = which(args[i], args[i + 1])
        print(res if res.byte_length() > 0 else "NONE")
        i += 2
