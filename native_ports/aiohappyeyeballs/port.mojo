from std.collections import Dict


def pop_addr_infos_interleave(mut families: List[Int], interleave: Int = 1) raises:
    var seen = Dict[Int, Int]()
    var kept = List[Int]()
    for i in range(len(families)):
        var family = families[i]
        var count = 0
        if family in seen:
            count = seen[family]
        if count >= interleave:
            kept.append(family)
        seen[family] = count + 1
    families = kept^
