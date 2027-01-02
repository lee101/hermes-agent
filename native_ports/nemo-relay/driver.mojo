from std.sys import argv
from port import projected_tool_result


def main():
    var args = argv()
    for i in range(1, len(args)):
        print(projected_tool_result(args[i]))
