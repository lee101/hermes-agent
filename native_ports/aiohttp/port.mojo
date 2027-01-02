# Fields are type|subtype|suffix followed by ordered key|value pairs.
def parse_mimetype(mimetype: String) -> String:
    if mimetype.byte_length() == 0:
        return String("||")
    var parts = mimetype.split(";")
    var fulltype = String(parts[0].strip()).lower()
    if fulltype == "*":
        fulltype = String("*/*")
    var types = fulltype.split("/")
    var subtype = String()
    for i in range(1, len(types)):
        if i > 1:
            subtype += "/"
        subtype += types[i]
    var subs = subtype.split("+")
    var result = String(types[0])
    result += "|"
    result += subs[0]
    result += "|"
    for i in range(1, len(subs)):
        if i > 1:
            result += "+"
        result += subs[i]
    for i in range(1, len(parts)):
        if parts[i].strip().byte_length() == 0:
            continue
        var fields = parts[i].split("=")
        var value = String()
        for j in range(1, len(fields)):
            if j > 1:
                value += "="
            value += fields[j]
        result += "|"
        result += String(fields[0].strip()).lower()
        result += "|"
        result += value.strip(' "')
    return result^
