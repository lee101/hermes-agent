"""Native Mojo Chrome DevTools Protocol (CDP) JSON-RPC frame serializer matching cdp_use.client."""


def _escape_json_str(s: String) -> String:
    var out = String('"')
    for b in s.as_bytes():
        if b == 34:
            out += '\\"'
        elif b == 92:
            out += "\\\\"
        elif b == 10:
            out += "\\n"
        elif b == 13:
            out += "\\r"
        elif b == 9:
            out += "\\t"
        else:
            out += chr(Int(b))
    out += '"'
    return out^


def format_cdp_request(
    msg_id: Int,
    method: String,
    params_json: String = "{}",
    session_id: String = "",
) -> String:
    """Serialize a CDP JSON-RPC command frame matching CDPClient.send_raw."""
    var out = String('{"id":', String(msg_id), ',"method":', _escape_json_str(method), ',"params":', params_json)
    if session_id.byte_length() > 0:
        out += ',"sessionId":' + _escape_json_str(session_id)
    out += "}"
    return out^
