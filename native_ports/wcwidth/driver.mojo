from std.sys import argv
from port import strip_sequences


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(strip_sequences(args[i]))
