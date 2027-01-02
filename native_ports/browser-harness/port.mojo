def words(value: String) -> Int:
    var data = value.as_bytes()
    var count = 0
    var inside = False
    for i in range(len(data)):
        var c = Int(data[i])
        var space = (9 <= c and c <= 13) or (28 <= c and c <= 32)
        if space:
            inside = False
        elif not inside:
            count += 1
            inside = True
    return count
