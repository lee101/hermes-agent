from std.sys import argv
from port import get_route_path


def main() raises:
    var args = argv()
    if len(args) % 2 == 0:
        raise Error("expected path and root_path pairs")
    for i in range(1, len(args), 2):
        print(get_route_path(args[i], args[i + 1]))
