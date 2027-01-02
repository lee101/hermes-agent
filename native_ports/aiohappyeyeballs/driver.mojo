from std.sys import argv
from port import pop_addr_infos_interleave


def main() raises:
    var args = argv()
    if len(args) < 2:
        raise Error("expected None or an integer followed by family IDs")
    var families = List[Int]()
    for i in range(2, len(args)):
        families.append(Int(args[i]))
    if args[1] == "None":
        pop_addr_infos_interleave(families)
    else:
        pop_addr_infos_interleave(families, Int(args[1]))
    for i in range(len(families)):
        print(families[i])
