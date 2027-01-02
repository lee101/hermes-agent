@fieldwise_init
struct Transformation(Copyable, Movable):
    var tag: String
    var values: List[Int]


def _crop(transformations: List[Transformation]) -> List[List[Int]]:
    var result = List[List[Int]]()
    for item in transformations:
        if item.tag == "clap" and (item.values[0] != 0 or item.values[1] != 0 or item.values[2] >= 64 or item.values[3] >= 64):
            result.append(item.values.copy())
    return result^
