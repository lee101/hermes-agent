from std.sys import argv
from port import split_netloc


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(split_netloc(args[i]))
