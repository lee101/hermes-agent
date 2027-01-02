from std.sys import argv
from port import SeparateFlagArgs


def main() raises:
    var args = argv()
    var inputs = List[String]()
    for i in range(1, len(args)):
        inputs.append(args[i].copy())
    var result = SeparateFlagArgs(inputs)
    print(len(result[0]))
    print(len(result[1]))
    for i in range(len(result[0])):
        print(result[0][i])
    for i in range(len(result[1])):
        print(result[1][i])
