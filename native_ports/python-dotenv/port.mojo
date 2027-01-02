@fieldwise_init
struct Atom(Copyable, Movable):
    var variable: Bool
    var start: Int
    var end: Int
    var separator: Int


def parse_variables(value: String) -> List[Atom]:
    """Return UTF-8 byte ranges, excluding variable delimiters."""
    var data = value.as_bytes()
    var n = len(data)
    var tokens = List[Atom]()
    var cursor = 0
    var i = 0
    while i + 1 < n:
        if data[i] != 36 or data[i + 1] != 123:  # ${
            i += 1
            continue
        var start = i
        i += 2
        while i < n and data[i] != 58 and data[i] != 125:
            i += 1
        var separator = -1
        if i < n and data[i] == 58:
            # Any nested opener in the name would hit the same invalid colon.
            if i + 1 == n or data[i + 1] != 45:
                i += 1
                continue
            separator = i
            i += 2
            while i < n and data[i] != 125:
                i += 1
        if i == n:
            break
        if cursor < start:
            tokens.append(Atom(False, cursor, start, -1))
        tokens.append(Atom(True, start + 2, i, separator))
        i += 1
        cursor = i
    if cursor < n:
        tokens.append(Atom(False, cursor, n, -1))
    return tokens^


@export("jojo_dotenv_variables_v1")
def scan(src: Int, n: Int, dst: Int, capacity: Int) abi("C") -> Int:
    # capacity counts four-Int rows. Never publish a partial token stream.
    if src == 0 or dst == 0 or n < 0 or n > 65536 or capacity < 0:
        return -1
    var data = Pointer[UInt8, MutAnyOrigin](unsafe_from_address=src)
    var raw = List[UInt8](capacity=n)
    for i in range(n):
        raw.append(data[unsafe_offset=i])
    try:
        var tokens = parse_variables(String(from_utf8=raw^))
        if len(tokens) > capacity:
            return -1
        var out = Pointer[Int, MutAnyOrigin](unsafe_from_address=dst)
        for i in range(len(tokens)):
            ref t = tokens[i]
            out[unsafe_offset=4 * i] = Int(t.variable)
            out[unsafe_offset=4 * i + 1] = t.start
            out[unsafe_offset=4 * i + 2] = t.end
            out[unsafe_offset=4 * i + 3] = t.separator
        return len(tokens)
    except:
        return -1


@export("jojo_dotenv_lookup_v1")
def lookup(rows: Int, masks: Int, count: Int, prefer_file: Int) abi("C") -> Int:
    # Rewrite scan rows into source selectors. The two presence bits refer
    # to explicit lookup (1) and earlier file assignments (2), never truthiness.
    if rows == 0 or masks == 0 or count < 0 or count > 4096:
        return -1
    var tokens = Pointer[Int, MutAnyOrigin](unsafe_from_address=rows)
    var present = Pointer[UInt8, MutAnyOrigin](unsafe_from_address=masks)
    for i in range(count):
        var base = 4 * i
        if tokens[unsafe_offset=base] == 0:
            continue
        var sources = Int(present[unsafe_offset=i])
        if sources == 3:
            sources = 2 if prefer_file != 0 else 1
        if sources == 0:
            # Missing: reuse a literal range for the default, or an empty slice.
            var sep = tokens[unsafe_offset=base + 3]
            var end = tokens[unsafe_offset=base + 2]
            tokens[unsafe_offset=base + 1] = sep + 2 if sep >= 0 else end
        tokens[unsafe_offset=base] = sources
    return count


@export("jojo_dotenv_order_v1")
def order(events: Int, count: Int, slots: Int, names: Int) abi("C") -> Int:
    # One-based IDs. A positive read becomes the previous value index;
    # zero denotes an external name. A negative write ends one expansion.
    if events == 0 or slots == 0 or count < 0 or count > 65536 or names < 0 or names > 8192:
        return -1
    var stream = Pointer[Int, MutAnyOrigin](unsafe_from_address=events)
    var latest = Pointer[Int, MutAnyOrigin](unsafe_from_address=slots)
    for i in range(names):
        latest[unsafe_offset=i] = -1
    var index = 0
    for i in range(count):
        var event = stream[unsafe_offset=i]
        if event < -names or event > names:
            return -1
        if event < 0:
            # Release the superseded expansion after its last possible read.
            stream[unsafe_offset=i] = latest[unsafe_offset=-event - 1]
            latest[unsafe_offset=-event - 1] = index
            index += 1
        elif event == 0:
            stream[unsafe_offset=i] = -1
        else:
            stream[unsafe_offset=i] = latest[unsafe_offset=event - 1]
    return index
