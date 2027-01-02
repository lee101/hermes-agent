def get_comma_header(headers: List[String], name: String) -> List[String]:
    var result = List[String]()
    for i in range(0, len(headers), 2):
        if headers[i] == name:
            var value = headers[i + 1].lower()
            var parts = value.split(",")
            for j in range(len(parts)):
                var token = String(parts[j].strip())
                if token.byte_length() > 0:
                    result.append(token^)
    return result^
