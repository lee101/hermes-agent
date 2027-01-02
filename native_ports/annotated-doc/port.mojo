"""Native Mojo Doc annotation value matching annotated_doc.Doc."""


struct Doc(Copyable, Movable):
    var documentation: String

    def __init__(out self, documentation: String):
        self.documentation = documentation

    def repr(self) -> String:
        # Match Python repr() for single-quoted / double-quoted printable strings.
        var has_sq = "'" in self.documentation
        var has_dq = '"' in self.documentation
        var quote = '"' if (has_sq and not has_dq) else "'"
        var out = String("Doc(") + quote
        for b in self.documentation.as_bytes():
            if b == 92:
                out += "\\\\"
            elif b == 10:
                out += "\\n"
            elif b == 13:
                out += "\\r"
            elif b == 9:
                out += "\\t"
            elif quote == "'" and b == 39:
                out += "\\'"
            elif quote == '"' and b == 34:
                out += '\\"'
            else:
                out += chr(Int(b))
        out += quote + ")"
        return out^

    def equals(self, other: Doc) -> Bool:
        return self.documentation == other.documentation
