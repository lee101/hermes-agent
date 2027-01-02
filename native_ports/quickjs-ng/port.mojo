"""Native Mojo JS numeric expression evaluator matching quickjs.Context.eval."""


struct _ExprEval:
    var data: List[UInt8]
    var pos: Int

    def __init__(out self, src: String):
        var b = src.as_bytes()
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

    def parse_expr(mut self) raises -> Int:
        var left = self.parse_term()
        while True:
            self.skip_ws()
            if self.pos >= len(self.data):
                break
            var c = self.data[self.pos]
            if c == 43:  # '+'
                self.pos += 1
                left += self.parse_term()
            elif c == 45:  # '-'
                self.pos += 1
                left -= self.parse_term()
            else:
                break
        return left

    def parse_term(mut self) raises -> Int:
        var left = self.parse_unary()
        while True:
            self.skip_ws()
            if self.pos >= len(self.data):
                break
            var c = self.data[self.pos]
            if c == 42:  # '*'
                self.pos += 1
                left *= self.parse_unary()
            elif c == 37:  # '%'
                self.pos += 1
                var rhs = self.parse_unary()
                if rhs == 0:
                    raise Error("modulo by zero")
                # JS remainder preserves dividend sign (truncating toward zero)
                var q = abs(left) // abs(rhs)
                var rem = abs(left) - q * abs(rhs)
                left = -rem if left < 0 else rem
            else:
                break
        return left

    def parse_unary(mut self) raises -> Int:
        self.skip_ws()
        if self.pos >= len(self.data):
            raise Error("unexpected EOF")
        var c = self.data[self.pos]
        if c == 45:  # '-'
            self.pos += 1
            return -self.parse_unary()
        if c == 43:  # '+'
            self.pos += 1
            return self.parse_unary()
        if c == 40:  # '('
            self.pos += 1
            var val = self.parse_expr()
            self.skip_ws()
            if self.pos >= len(self.data) or self.data[self.pos] != 41:
                raise Error("missing )")
            self.pos += 1
            return val
        if 48 <= Int(c) <= 57:
            var n = 0
            while self.pos < len(self.data) and 48 <= Int(self.data[self.pos]) <= 57:
                n = n * 10 + Int(self.data[self.pos]) - 48
                self.pos += 1
            return n
        raise Error("unexpected token")


def eval_int_expr(expr: String) raises -> Int:
    """Evaluate a pure JS integer arithmetic expression matching quickjs.Context.eval."""
    var ev = _ExprEval(expr)
    var res = ev.parse_expr()
    ev.skip_ws()
    if ev.pos != len(ev.data):
        raise Error("trailing tokens")
    return res
