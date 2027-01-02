from std.sys import argv
from port import _validate_method


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        try:
            var result = _validate_method(String(args[i]))
            print(result)
        except:
            print("INVALID")
