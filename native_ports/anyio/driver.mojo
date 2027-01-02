from std.sys import argv
from port import convert_ipv6_sockaddr


def main() raises:
    var args = argv()
    if len(args) == 3:
        var result = convert_ipv6_sockaddr(args[1], Int(args[2]))
        print(result[0])
        print(result[1])
    elif len(args) == 5:
        var result = convert_ipv6_sockaddr(args[1], Int(args[2]), Int(args[3]), Int(args[4]))
        print(result[0])
        print(result[1])
    else:
        raise Error("expected host port [flowinfo scope_id]")
