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


def _parse_port(s: String) raises -> Int:
    if s.byte_length() == 0 or s.byte_length() > 5:
        raise Error("invalid port")
    var port = 0
    for b in s.as_bytes():
        if b < 48 or b > 57:
            raise Error("invalid port")
        port = port * 10 + Int(b) - 48
    if port > 65535:
        raise Error("invalid port")
    return port


def parse_url(raw: String) raises -> ParsedURL:
    var out = ParsedURL()
    var n = raw.byte_length()
    if n == 0:
        raise Error("empty URL")
    var pos = 0
    var data = raw.as_bytes()
    # Reject control characters / spaces
    for b in data:
        if b <= 32 or b == 127:
            raise Error("invalid URL character")
    if data[0] != 47:  # not '/' origin-form
        var scheme_end = raw.find("://")
        if scheme_end > 0:
            # Validate scheme [A-Za-z][A-Za-z0-9+.-]*
            var c0 = Int(data[0])
            if not ((65 <= c0 <= 90) or (97 <= c0 <= 122)):
                raise Error("invalid scheme")
            for i in range(1, scheme_end):
                var c = Int(data[i])
                if not ((65 <= c <= 90) or (97 <= c <= 122) or (48 <= c <= 57) or c == 43 or c == 45 or c == 46):
                    raise Error("invalid scheme")
            out.schema = String(raw[byte=0:scheme_end])
            pos = scheme_end + 3
            # Authority runs until '/', '?', '#' or end
            var auth_end = n
            for i in range(pos, n):
                var c = data[i]
                if c == 47 or c == 63 or c == 35:
                    auth_end = i
                    break
            var auth = String(raw[byte=pos:auth_end])
            pos = auth_end
            var at = auth.rfind("@")
            var hostport = auth
            if at >= 0:
                out.userinfo = String(auth[byte=0:at])
                hostport = String(auth[byte=at + 1:])
            if hostport.byte_length() == 0:
                raise Error("empty host")
            if hostport.startswith("["):
                var close = hostport.find("]")
                if close < 0:
                    raise Error("unclosed IPv6 literal")
                out.host = String(hostport[byte=1:close])
                var rest = String(hostport[byte=close + 1:])
                if rest.startswith(":"):
                    out.port = _parse_port(String(rest[byte=1:]))
                elif rest.byte_length() > 0:
                    raise Error("invalid authority after IPv6")
            else:
                var colon = hostport.rfind(":")
                if colon >= 0:
                    out.host = String(hostport[byte=0:colon])
                    out.port = _parse_port(String(hostport[byte=colon + 1:]))
                else:
                    out.host = hostport
        elif raw == "*":
            out.path = "*"
            return out^
        else:
            raise Error("unsupported URL form")
    if pos < n:
        var rest = String(raw[byte=pos:])
        var hash_idx = rest.find("#")
        var before_frag = rest
        if hash_idx >= 0:
            out.fragment = String(rest[byte=hash_idx + 1:])
            before_frag = String(rest[byte=0:hash_idx])
        var q_idx = before_frag.find("?")
        if q_idx >= 0:
            out.path = String(before_frag[byte=0:q_idx])
            out.query = String(before_frag[byte=q_idx + 1:])
        else:
            out.path = before_frag
    return out^
