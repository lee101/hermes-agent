def escape_json_html(serialized: String) -> String:
    var result = String(capacity_bytes=serialized.byte_length())
    for c in serialized.codepoints():
        if c == Codepoint("<"):
            result.write("\\u003c")
        elif c == Codepoint(">"):
            result.write("\\u003e")
        elif c == Codepoint("&"):
            result.write("\\u0026")
        elif c == Codepoint("'"):
            result.write("\\u0027")
        else:
            result.write(c)
    return result^
