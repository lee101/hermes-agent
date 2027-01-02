from std.sys import argv
from port import from_json_validate


def main():
    var args = argv()
    for i in range(1, len(args)):
        try:
            print("OK:" + from_json_validate(args[i]))
        except:
            print("ERR")
