from std.sys import argv
from port import _is_successor


def main() raises:
    var args = argv()
    if len(args) != 6:
        raise Error("expected date_us date_offset_us previous_us previous_offset_us is_prev")
    var direction = Int(args[5])
    if direction != 0 and direction != 1:
        raise Error("is_prev must be 0 or 1")
    var result = _is_successor(
        Int(args[1]), Int(args[2]), Int(args[3]), Int(args[4]), direction == 1
    )
    if result:
        print(1)
    else:
        print(0)
