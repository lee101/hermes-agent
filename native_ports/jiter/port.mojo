"""Native Mojo JSON validator and canonicalizer matching jiter.from_json."""


struct _Parser:
    var data: List[UInt8]
    var pos: Int

    def __init__(out self, text: String):
        var b = text.as_bytes()
        self.data = List[UInt8](capacity=len(b))
        for ch in b:
            self.data.append(ch)
        self.pos = 0

    def skip_ws(mut self):
        while self.pos < len(self.data):
            var c = self.data[self.pos]
            if c == 32 or c == 9 or c == 10 or c == 13:
                self.pos += 1
            else:
                break

    def parse_value(mut self) raises -> String:
        self.skip_ws()
        if self.pos >= len(self.data):
            raise Error("unexpected EOF")
        var c = self.data[self.pos]
        if c == 123:  # '{'
            return self.parse_object()
        if c == 91:  # '['
            return self.parse_array()
        if c == 34:  # '"'
            return self.parse_string()
        if c == 116:  # true
            return self.expect_lit("true")
        if c == 102:  # false
            return self.expect_lit("false")
        if c == 110:  # null
            return self.expect_lit("null")
        if c == 45 or (48 <= Int(c) <= 57):
            return self.parse_number()
        raise Error("unexpected token")

    def expect_lit(mut self, lit: String) raises -> String:
        var lb = lit.as_bytes()
        if self.pos + len(lb) > len(self.data):
            raise Error("truncated literal")
        for i in range(len(lb)):
            if self.data[self.pos + i] != lb[i]:
                raise Error("invalid literal")
        self.pos += len(lb)
        return lit

    def parse_string(mut self) raises -> String:
        var start = self.pos
        self.pos += 1
        while self.pos < len(self.data):
            var c = self.data[self.pos]
            self.pos += 1
            if c < 32:
                raise Error("unescaped control character")
            if c == 34:
                var out = List[UInt8](capacity=self.pos - start)
                for i in range(start, self.pos):
                    out.append(self.data[i])
                return String(unsafe_from_utf8=out^)
            if c == 92:
                if self.pos >= len(self.data):
                    raise Error("truncated escape")
                var e = self.data[self.pos]
                self.pos += 1
                if e == 117:  # \uXXXX
                    if self.pos + 4 > len(self.data):
                        raise Error("truncated unicode escape")
                    for _ in range(4):
                        var h = Int(self.data[self.pos])
                        self.pos += 1
                        if not ((48 <= h <= 57) or (65 <= h <= 70) or (97 <= h <= 102)):
                            raise Error("invalid hex escape")
                elif not (e == 34 or e == 92 or e == 47 or e == 98 or e == 102 or e == 110 or e == 114 or e == 116):
                    raise Error("invalid escape")
        raise Error("unterminated string")

    def parse_number(mut self) raises -> String:
        var start = self.pos
        if self.data[self.pos] == 45:
            self.pos += 1
        if self.pos >= len(self.data):
            raise Error("invalid number")
        if self.data[self.pos] == 48:
            self.pos += 1
        elif 49 <= Int(self.data[self.pos]) <= 57:
            self.pos += 1
            while self.pos < len(self.data) and 48 <= Int(self.data[self.pos]) <= 57:
                self.pos += 1
        else:
            raise Error("invalid number")
        if self.pos < len(self.data) and self.data[self.pos] == 46:
            self.pos += 1
            if self.pos >= len(self.data) or not (48 <= Int(self.data[self.pos]) <= 57):
                raise Error("invalid fraction")
            while self.pos < len(self.data) and 48 <= Int(self.data[self.pos]) <= 57:
                self.pos += 1
        if self.pos < len(self.data) and (self.data[self.pos] == 101 or self.data[self.pos] == 69):
            self.pos += 1
            if self.pos < len(self.data) and (self.data[self.pos] == 43 or self.data[self.pos] == 45):
                self.pos += 1
            if self.pos >= len(self.data) or not (48 <= Int(self.data[self.pos]) <= 57):
                raise Error("invalid exponent")
            while self.pos < len(self.data) and 48 <= Int(self.data[self.pos]) <= 57:
                self.pos += 1
        var out = List[UInt8](capacity=self.pos - start)
        for i in range(start, self.pos):
            out.append(self.data[i])
        return String(unsafe_from_utf8=out^)

    def parse_array(mut self) raises -> String:
        self.pos += 1
        self.skip_ws()
        var out = String("[")
        if self.pos < len(self.data) and self.data[self.pos] == 93:
            self.pos += 1
            return "[]"
        var first = True
        while True:
            if not first:
                out += ","
            first = False
            out += self.parse_value()
            self.skip_ws()
            if self.pos >= len(self.data):
                raise Error("unterminated array")
            var c = self.data[self.pos]
            if c == 44:
                self.pos += 1
            elif c == 93:
                self.pos += 1
                break
            else:
                raise Error("expected comma or ]")
        out += "]"
        return out^

    def parse_object(mut self) raises -> String:
        self.pos += 1
        self.skip_ws()
        var out = String("{")
        if self.pos < len(self.data) and self.data[self.pos] == 125:
            self.pos += 1
            return "{}"
        var first = True
        while True:
            self.skip_ws()
            if self.pos >= len(self.data) or self.data[self.pos] != 34:
                raise Error("expected string key")
            var k = self.parse_string()
            self.skip_ws()
            if self.pos >= len(self.data) or self.data[self.pos] != 58:
                raise Error("expected :")
            self.pos += 1
            var v = self.parse_value()
            if not first:
                out += ","
            first = False
            out += k + ":" + v
            self.skip_ws()
            if self.pos >= len(self.data):
                raise Error("unterminated object")
            var c = self.data[self.pos]
            if c == 44:
                self.pos += 1
            elif c == 125:
                self.pos += 1
                break
            else:
                raise Error("expected comma or }")
        out += "}"
        return out^


def from_json_validate(raw: String) raises -> String:
    """Validate RFC 8259 JSON and return compact canonical representation."""
    var p = _Parser(raw)
    var val = p.parse_value()
    p.skip_ws()
    if p.pos != len(p.data):
        raise Error("trailing characters")
    return val^
