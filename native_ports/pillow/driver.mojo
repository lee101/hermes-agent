from std.sys import argv
from port import getmodebands


def main():
    var args = argv()
    for i in range(1, len(args)):
        try:
            print(getmodebands(args[i]))
        except:
            print("KeyError")
