from std.sys import argv
from port import Doc


def main():
    var args = argv()
    for i in range(1, len(args)):
        var d = Doc(args[i])
        print(d.repr())
