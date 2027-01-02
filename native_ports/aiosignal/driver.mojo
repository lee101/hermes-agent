from std.sys import argv
from port import signal_repr


def main() raises:
    var args = argv()
    if len(args) < 3:
        raise Error("expected OWNER FROZEN [LISTENER ...]")
    var frozen = Int(args[2])
    if frozen != 0 and frozen != 1:
        raise Error("FROZEN must be 0 or 1")
    var listeners = List[Int]()
    for i in range(3, len(args)):
        listeners.append(Int(args[i]))
    print(signal_repr(args[1].copy(), frozen == 1, listeners))
