struct BaseStemmer:
    var current: String
    var cursor: Int
    var limit: Int

    def __init__(out self, current: String, cursor: Int, limit: Int):
        self.current = current.copy()
        self.cursor = cursor
        self.limit = limit

    def in_grouping(mut self, s: String) -> Bool:
        if self.cursor < 0 or self.cursor >= self.limit or self.cursor >= self.current.byte_length():
            return False
        var ch = self.current.as_bytes()[self.cursor]
        for member in s.as_bytes():
            if member == ch:
                self.cursor += 1
                return True
        return False
