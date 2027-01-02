from std.sys import argv
from port import get_comma_header


def main():
    var args = argv()
    if len(args) < 2 or len(args) % 2 != 0:
        print("usage: driver name [header value ...]")
        return
    var headers = List[String]()
    for i in range(2, len(args)):
        headers.append(args[i].copy())
    var tokens = get_comma_header(headers, args[1])
    for i in range(len(tokens)):
        print(tokens[i])
