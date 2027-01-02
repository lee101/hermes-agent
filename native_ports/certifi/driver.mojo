from std.sys import argv
from port import count_pem_certs, count_pem_certs_file


def main() raises:
    var args = argv()
    if len(args) >= 3 and args[1] == "--file":
        print(count_pem_certs_file(args[2]))
        return
    for i in range(1, len(args)):
        print(count_pem_certs(args[i]))
