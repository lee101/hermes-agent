def insert(mut items: List[Int], frozen: Bool, pos: Int, item: Int) raises:
    if frozen:
        raise Error("Cannot modify frozen list.")
    var n = len(items)
    var index = pos
    if index < 0:
        index = max(0, n + index)
    else:
        index = min(index, n)
    items.append(item)
    for i in range(n, index, -1):
        items[i] = items[i - 1]
    items[index] = item
