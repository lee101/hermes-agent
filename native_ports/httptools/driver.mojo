from std.sys import argv
from port import parse_url


def main():
    var args = argv()
    for i in range(1, len(args)):
        try:
            var u = parse_url(args[i])
            var port_str = String(u.port) if u.port >= 0 else String("None")
            print(u.schema, "|", u.userinfo, "|", u.host, "|", port_str, "|", u.path, "|", u.query, "|", u.fragment, sep="")
        except:
            print("ERR")
