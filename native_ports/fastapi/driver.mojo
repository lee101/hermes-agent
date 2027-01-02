from std.sys import argv
from port import is_body_allowed_for_status_code


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        print(is_body_allowed_for_status_code(Int(args[i])))
