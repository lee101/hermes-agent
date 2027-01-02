from std.sys import argv
from port import insert


def main() raises:
    var args = argv()
    var frozen = Int(args[1]) != 0
    var pos = Int(args[2])
    var item = Int(args[3])
    var items = List[Int]()
    for i in range(4, len(args)):
        items.append(Int(args[i]))
    try:
        insert(items, frozen, pos, item)
        print("OK")
    except err:
        print("RuntimeError:", err)
    for i in range(len(items)):
        print(items[i])
