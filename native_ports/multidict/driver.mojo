from std.sys import argv
from port import estimate_log2_keysize


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        var n = Int(args[i])
        if n < 0 or n > 1000000000:
            raise Error("input outside supported range")
        print(estimate_log2_keysize(n))
