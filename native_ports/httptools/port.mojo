"""Native Mojo HTTP URL parser matching httptools.parse_url."""


struct ParsedURL(Copyable, Movable):
    var schema: String
    var host: String
    var port: Int
    var path: String
    var query: String
    var fragment: String
    var userinfo: String

    def __init__(out self):
        self.schema = ""
        self.host = ""
        self.port = -1
        self.path = ""
        self.query = ""
        self.fragment = ""
        self.userinfo = ""


@always_inline
def _parse_port_span(data: Span[UInt8, _], start: Int, end: Int) raises -> Int:
    var length = end - start
    if length <= 0 or length > 5:
        raise Error("invalid port")
    var port = 0
    for i in range(start, end):
        var b = data[i]
        if b < 48 or b > 57:
            raise Error("invalid port")
        port = port * 10 + Int(b) - 48
    if port > 65535:
        raise Error("invalid port")
    return port


def parse_url(raw: String) raises -> ParsedURL:
    var out = ParsedURL()
    var data = raw.as_bytes()
    var n = len(data)
    if n == 0:
        raise Error("empty URL")

    var pos = 0
    var b0 = data[0]
    if b0 <= 32 or b0 == 127:
        raise Error("invalid URL character")

    if b0 != 47:  # not '/' origin-form
        if n == 1 and b0 == 42:  # '*'
            out.path = "*"
            return out^

        # Single-pass scheme scan + validation until "://"
        if not ((b0 >= 65 and b0 <= 90) or (b0 >= 97 and b0 <= 122)):
            raise Error("unsupported URL form")
        var scheme_end = -1
        var i = 1
        while i + 2 < n:
            var c = data[i]
            if c == 58 and data[i + 1] == 47 and data[i + 2] == 47:  # "://"
                scheme_end = i
                break
            if not (
                (c >= 65 and c <= 90)
                or (c >= 97 and c <= 122)
                or (c >= 48 and c <= 57)
                or c == 43
                or c == 45
                or c == 46
            ):
                if c <= 32 or c == 127:
                    raise Error("invalid URL character")
                raise Error("unsupported URL form")
            i += 1
        if scheme_end <= 0:
            raise Error("unsupported URL form")

        out.schema = String(raw[byte=0:scheme_end])
        var auth_start = scheme_end + 3

        # Single-pass authority scan (validates control chars, finds '/', '?', '#', last '@')
        var auth_end = n
        var last_at = -1
        var j = auth_start
        while j < n:
            var c = data[j]
            if c <= 32 or c == 127:
                raise Error("invalid URL character")
            if c == 47 or c == 63 or c == 35:
                auth_end = j
                break
            if c == 64:  # '@'
                last_at = j
            j += 1

        var hp_start = auth_start
        if last_at >= 0:
            out.userinfo = String(raw[byte=auth_start:last_at])
            hp_start = last_at + 1
        if hp_start >= auth_end:
            raise Error("empty host")

        if data[hp_start] == 91:  # '[' IPv6 literal
            var close = -1
            for k in range(hp_start + 1, auth_end):
                if data[k] == 93:  # ']'
                    close = k
                    break
            if close < 0:
                raise Error("unclosed IPv6 literal")
            out.host = String(raw[byte=hp_start + 1:close])
            if close + 1 < auth_end:
                if data[close + 1] != 58:  # ':'
                    raise Error("invalid authority after IPv6")
                out.port = _parse_port_span(data, close + 2, auth_end)
        else:
            var last_colon = -1
            for k in range(auth_end - 1, hp_start - 1, -1):
                if data[k] == 58:  # ':'
                    last_colon = k
                    break
            if last_colon >= 0:
                out.host = String(raw[byte=hp_start:last_colon])
                out.port = _parse_port_span(data, last_colon + 1, auth_end)
            else:
                out.host = String(raw[byte=hp_start:auth_end])
        pos = auth_end

    # Single-pass path / query / fragment scan + control-char validation
    if pos < n:
        var q_idx = -1
        var hash_idx = -1
        for k in range(pos, n):
            var c = data[k]
            if c <= 32 or c == 127:
                raise Error("invalid URL character")
            if hash_idx < 0:
                if c == 35:  # '#'
                    hash_idx = k
                elif q_idx < 0 and c == 63:  # '?'
                    q_idx = k
        var end_before_frag = hash_idx if hash_idx >= 0 else n
        if q_idx >= 0:
            out.path = String(raw[byte=pos:q_idx])
            out.query = String(raw[byte=q_idx + 1:end_before_frag])
        else:
            out.path = String(raw[byte=pos:end_before_frag])
        if hash_idx >= 0:
            out.fragment = String(raw[byte=hash_idx + 1:n])
    return out^
