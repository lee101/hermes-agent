from std.sys import argv
from websockets.port import build_host


def main() raises:
    var args = argv()
    for i in range(1, len(args), 4):
        print(build_host(args[i], Int(args[i + 1]), args[i + 2] == "1", always_include_port=args[i + 3] == "1"))
