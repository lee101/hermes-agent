from std.sys import argv
from port import svg_dimensions


def main():
    var args = argv()
    for i in range(1, len(args)):
        try:
            var wh = svg_dimensions(args[i])
            print(String(wh[0]) + "x" + String(wh[1]))
        except:
            print("ERR")
