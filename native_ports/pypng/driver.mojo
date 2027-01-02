from std.sys import argv
from port import check_bitdepth_colortype


def main() raises:
    var args = argv()
    if (len(args) - 1) % 2 != 0:
        raise Error("expected bitdepth and colortype pairs")
    for i in range(1, len(args), 2):
        var message = check_bitdepth_colortype(Int(args[i]), Int(args[i + 1]))
        if message == "":
            print("None")
        else:
            print("FormatError: " + message)
