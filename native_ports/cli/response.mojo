"""One complete, explicitly framed HTTP/1.1 response, never a live socket."""
from provider import Fields
from retry import parse_headers


def line(data: List[UInt8], mut pos: Int, limit: Int) raises -> String:
    var raw = List[UInt8]()
    while pos < limit:
        var b = data[pos]
        pos += 1
        if b == 13:
            if pos >= limit or data[pos] != 10:
                raise Error("expected CRLF")
            pos += 1
            return String(from_utf8=raw^)
        if (b < 32 and b != 9) or b >= 127:
            raise Error("invalid HTTP line")
        raw.append(b)
    raise Error("truncated or oversized HTTP line")


def number(text: String, base: Int) raises -> Int:
    if not text.byte_length():
        raise Error("empty HTTP number")
    var n = 0
    for b in text.as_bytes():
        var digit = Int(b) - 48
        if base == 16 and 65 <= Int(b) <= 70:
            digit = Int(b) - 55
        elif base == 16 and 97 <= Int(b) <= 102:
            digit = Int(b) - 87
        elif digit < 0 or digit > 9:
            raise Error("invalid HTTP number")
        n = n * base + digit
        if n > 1048576:
            raise Error("HTTP length exceeds capture limit")
    return n


def response(data: List[UInt8], mut hints: Fields, mut status: Int) raises -> String:
    var pos = 0
    var limit = min(len(data), 65536)
    var start = line(data, pos, limit)
    if not start.startswith("HTTP/1.1 ") or start.byte_length() < 13 or start.as_bytes()[12] != 32:
        raise Error("expected HTTP/1.1 status line")
    status = number(String(start[byte=9:12]), 10)
    if status < 200 or status > 599 or status == 204 or status == 205 or status == 304:
        raise Error("expected a final HTTP response permitting a body")
    var block = String()
    while True:
        var field = line(data, pos, limit)
        if not field.byte_length():
            break
        block.write(field, "\n")
    hints = parse_headers(block, True)
    if "content-encoding" in hints and hints["content-encoding"] != "identity":
        raise Error("unsupported Content-Encoding")
    if "trailer" in hints:
        raise Error("HTTP trailers unsupported")
    var body = List[UInt8]()
    if "transfer-encoding" in hints:
        if "content-length" in hints:
            raise Error("ambiguous HTTP framing")
        if hints["transfer-encoding"] != "chunked":
            raise Error("unsupported Transfer-Encoding")
        # A transfer chunk can end inside a UTF-8 scalar or SSE line.
        while True:
            var end = min(pos + 18, len(data))
            var size = number(line(data, pos, end), 16)
            if pos + size + 2 > len(data):
                raise Error("truncated HTTP chunk")
            for i in range(pos, pos + size):
                body.append(data[i])
            pos += size
            if data[pos] != 13 or data[pos + 1] != 10:
                raise Error("invalid chunk footer or unsupported trailers")
            pos += 2
            if not size:
                break
        if pos != len(data):
            raise Error("unexpected bytes after chunked response")
    else:
        if "content-length" not in hints:
            raise Error("expected Content-Length or chunked framing")
        if number(hints["content-length"], 10) != len(data) - pos:
            raise Error("HTTP body length mismatch")
        for i in range(pos, len(data)):
            body.append(data[i])
    return String(from_utf8=body^)
