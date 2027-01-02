from std.sys import argv
from port import _parse_lsb_release_content


def main() raises:
    var args = argv()
    if len(args) != 2:
        raise Error("expected one ASCII line")
    var result = _parse_lsb_release_content(args[1].copy())
    print(len(result))
    for i in range(len(result)):
        print(result[i].copy())
