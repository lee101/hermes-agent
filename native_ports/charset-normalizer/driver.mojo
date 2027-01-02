from std.sys import argv
from port import identify_sig_or_bom


def digit(c: UInt8) raises -> Int:
    if c >= 48 and c <= 57:
        return Int(c) - 48
    if c >= 97 and c <= 102:
        return Int(c) - 87
    raise Error("invalid lowercase hex")


def render(text: String) raises:
    var n = text.byte_length()
    if n % 2 != 0 or n > 8192:
        raise Error("invalid hex input length")
    var raw = text.as_bytes()
    var data = List[UInt8]()
    for i in range(0, n, 2):
        data.append(UInt8(16 * digit(raw[i]) + digit(raw[i + 1])))
    var result = identify_sig_or_bom(data)
    if result[1] == 0:
        print("-")
        return
    print(result[0], end="")
    for i in range(result[1]):
        print(" ", Int(data[i]), sep="", end="")
    print("")


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        render(args[i])
