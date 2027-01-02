from std.sys import argv
from port import Pair, _dict_not_none


def main() raises:
    var args = argv()
    if (len(args) - 1) % 2 != 0:
        raise Error("expected alternating keys and values")
    var pairs = List[Pair]()
    for i in range(1, len(args), 2):
        var key = args[i].copy()
        var is_none = args[i + 1] == "None"
        var value = 0
        if not is_none:
            value = Int(args[i + 1])
        pairs.append(Pair(key, value, is_none))
    var result = _dict_not_none(pairs)
    for pair in result:
        print(len(pair.key.as_bytes()))
        print(pair.key)
        print(pair.value)
