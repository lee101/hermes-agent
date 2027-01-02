def html_escape(s: String, quote: Bool = True) -> String:
    var result = String(capacity_bytes=s.byte_length())
    for c in s.codepoints():
        if c == Codepoint("&"):
            result.write("&amp;")
        elif c == Codepoint(">"):
            result.write("&gt;")
        elif c == Codepoint("<"):
            result.write("&lt;")
        elif quote and c == Codepoint("'"):
            result.write("&#x27;")
        elif quote and c == Codepoint('"'):
            result.write("&quot;")
        else:
            result.write(c)
    return result^
