from std.sys import argv
from port import current_async_library


def main():
    var args = argv()
    var i = 1
    while i + 2 < len(args):
        try:
            print("OK:" + current_async_library(args[i], args[i + 1], args[i + 2] == "1"))
        except:
            print("ERR")
        i += 3
