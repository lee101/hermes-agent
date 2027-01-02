from std.sys import argv
from port import split_address_port_from_string


def main():
    var args = argv()
    for i in range(1, len(args)):
        try:
            var result = split_address_port_from_string(args[i])
            print("OK", result[0], result[1], sep="\t")
        except:
            print("ERR")
