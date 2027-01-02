from std.sys import argv
from port import _remove_path_dot_segments


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(_remove_path_dot_segments(args[i]))
