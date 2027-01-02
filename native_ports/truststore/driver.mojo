from std.sys import argv
from port import is_hashed_cert_filename


def main():
    var args = argv()
    for i in range(1, len(args)):
        print("1" if is_hashed_cert_filename(args[i]) else "0")
