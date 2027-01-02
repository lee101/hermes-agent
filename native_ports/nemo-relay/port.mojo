"""Native Mojo nemo_relay._tool_result.projected_tool_result validator."""


comptime TOOL_RESULT_SCHEMA = "nemo.relay.tool_result@1"


def _skip_ws(data: Span[UInt8, _], mut pos: Int):
    while pos < len(data) and (data[pos] == 32 or data[pos] == 9 or data[pos] == 10 or data[pos] == 13):
        pos += 1


def _scan_json_string(data: Span[UInt8, _], mut pos: Int) raises -> String:
    if pos >= len(data) or data[pos] != 34:
        raise Error("expected string")
    pos += 1
    var out = List[UInt8]()
    while pos < len(data):
        var b = data[pos]
        pos += 1
        if b == 34:
            return String(unsafe_from_utf8=out^)
        if b == 92:
            if pos >= len(data):
                raise Error("truncated escape")
            var e = data[pos]
            pos += 1
            if e == 34 or e == 92 or e == 47:
                out.append(e)
            elif e == 110:
                out.append(10)
            elif e == 114:
                out.append(13)
            elif e == 116:
                out.append(9)
            else:
                out.append(e)
        else:
            out.append(b)
    raise Error("unterminated string")


def _skip_json_value(data: Span[UInt8, _], mut pos: Int) raises -> String:
    _skip_ws(data, pos)
    if pos >= len(data):
        raise Error("unexpected EOF")
    var start = pos
    var b = data[pos]
    if b == 34:
        _ = _scan_json_string(data, pos)
    elif b == 123 or b == 91:
        var depth = 0
        var in_str = False
        var esc = False
        while pos < len(data):
            var c = data[pos]
            pos += 1
            if in_str:
                if esc:
                    esc = False
                elif c == 92:
                    esc = True
                elif c == 34:
                    in_str = False
            elif c == 34:
                in_str = True
            elif c == 123 or c == 91:
                depth += 1
            elif c == 125 or c == 93:
                depth -= 1
                if depth == 0:
                    break
        if depth != 0:
            raise Error("unbalanced container")
    else:
        while pos < len(data):
            var c = data[pos]
            if c == 44 or c == 125 or c == 93 or c == 32 or c == 9 or c == 10 or c == 13:
                break
            pos += 1
    var out = List[UInt8](capacity=pos - start)
    for i in range(start, pos):
        out.append(data[i])
    return String(unsafe_from_utf8=out^)


def projected_tool_result(raw_json: String) -> String:
    """Return 'OK|<is_error>|<raw_content>' or 'NONE' matching nemo_relay._tool_result."""
    try:
        var data = raw_json.as_bytes()
        var pos = 0
        _skip_ws(data, pos)
        if pos >= len(data) or data[pos] != 123:
            return "NONE"
        pos += 1
        var fields = Dict[String, String]()
        while True:
            _skip_ws(data, pos)
            if pos >= len(data):
                return "NONE"
            if data[pos] == 125:
                pos += 1
                break
            var key = _scan_json_string(data, pos)
            _skip_ws(data, pos)
            if pos >= len(data) or data[pos] != 58:
                return "NONE"
            pos += 1
            var val = _skip_json_value(data, pos)
            fields[key] = val^
            _skip_ws(data, pos)
            if pos < len(data) and data[pos] == 44:
                pos += 1
            elif pos < len(data) and data[pos] == 125:
                pos += 1
                break
            else:
                return "NONE"
        if "schema" not in fields or "content" not in fields or "result" not in fields:
            return "NONE"
        if fields["schema"] != '"' + TOOL_RESULT_SCHEMA + '"':
            return "NONE"
        var is_err = fields["is_error"] if "is_error" in fields else String("")
        if is_err != "true" and is_err != "false":
            return "NONE"
        var content = fields["content"]
        if content != "null" and not content.startswith('"') and not content.startswith("["):
            return "NONE"
        return "OK|" + is_err + "|" + content
    except:
        return "NONE"
