from std.sys import argv
from port import html_escape


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(html_escape(args[i]))
        print(html_escape(args[i], False))
