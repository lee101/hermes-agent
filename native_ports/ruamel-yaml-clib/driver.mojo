from std.sys import argv
from port import parse_yaml_flat_scalars


def main():
    var args = argv()
    for i in range(1, len(args)):
        var pairs = parse_yaml_flat_scalars(args[i])
        var line = String()
        for j in range(len(pairs)):
            if j > 0:
                line += ";"
            line += pairs[j]
        print(line)
