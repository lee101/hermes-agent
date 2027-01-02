@fieldwise_init
struct Pair(Copyable, Movable):
    var key: String
    var value: Int
    var is_none: Bool


def _dict_not_none(pairs: List[Pair]) -> List[Pair]:
    var result = List[Pair]()
    for pair in pairs:
        if not pair.is_none:
            result.append(pair.copy())
    return result^
