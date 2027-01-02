from std.sys import argv
from port import format_cdp_request


def main() raises:
    var args = argv()
    var i = 1
    while i + 3 < len(args):
        print(format_cdp_request(Int(args[i]), args[i + 1], args[i + 2], args[i + 3]))
        i += 4
