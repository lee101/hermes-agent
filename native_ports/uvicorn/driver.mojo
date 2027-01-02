from std.sys import argv
from port import get_path_with_query_string


def main() raises:
    var args = argv()
    if len(args) % 2 == 0:
        raise Error("expected path/query pairs")
    for i in range(1, len(args), 2):
        print(get_path_with_query_string(args[i], args[i + 1]))
