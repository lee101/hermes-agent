from std.sys import argv
from httpx.port import normalize_path


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(normalize_path(args[i]))
