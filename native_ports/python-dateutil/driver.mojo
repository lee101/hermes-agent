from std.sys import argv
from port import within_delta


def main() raises:
    var args = argv()
    if len(args) != 4:
        raise Error("expected dt1_us dt2_us delta_us")
    var dt1 = Int(args[1])
    var dt2 = Int(args[2])
    var delta = Int(args[3])
    if within_delta(dt1, dt2, delta):
        print(1)
    else:
        print(0)
