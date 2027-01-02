def _field(s: String) -> String:
    var parts = s.split("=")
    if len(parts) == 1:
        return String(s.strip())
    var value = String(parts[1])
    for i in range(2, len(parts)):
        value += "="
        value += parts[i]
    return String(parts[0]).strip().lower() + "=" + value.strip()


def _parseparam(s: String) -> List[String]:
    var result = List[String]()
    var chunks = s.split(";")
    var field = String()
    var quotes = 0
    for i in range(len(chunks)):
        var chunk = String(chunks[i])
        field += chunk
        var data = chunk.as_bytes()
        for j in range(len(data)):
            if data[j] == 34 and (j == 0 or data[j - 1] != 92):
                quotes += 1
        if i + 1 == len(chunks) or quotes % 2 == 0:
            result.append(_field(field))
            field = String()
            quotes = 0
        else:
            field += ";"
    return result^
