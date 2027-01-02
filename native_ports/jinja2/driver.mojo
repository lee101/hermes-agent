from std.sys import argv
from port import escape_json_html


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(escape_json_html(args[i]))
