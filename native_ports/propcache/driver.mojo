from std.sys import argv
from port import PropCache


def main() raises:
    var args = argv()
    var cache = PropCache()
    var i = 1
    while i < len(args):
        var op = args[i]
        if op == "get" and i + 2 < len(args):
            print(cache.get_or_compute(args[i + 1], args[i + 2]))
            i += 3
        elif op == "set" and i + 2 < len(args):
            cache.set(args[i + 1], args[i + 2])
            i += 3
        elif op == "del" and i + 1 < len(args):
            print("1" if cache.delete(args[i + 1]) else "0")
            i += 2
        elif op == "clear":
            cache.clear()
            i += 1
        elif op == "stats":
            print(cache.hits, cache.misses)
            i += 1
        else:
            i += 1
