@fieldwise_init
struct Arg(Copyable, Movable):
    var kind: String
    var values: List[Int]


def _unpack_args(args: List[Arg]) -> List[Arg]:
    var result = List[Arg]()
    for arg in args:
        if arg.kind == "f":
            for value in arg.values:
                var values = List[Int]()
                values.append(value)
                result.append(Arg("s", values^))
        else:
            result.append(arg.copy())
    return result^
