"""Serialize a synthetic streaming POST. No client, credentials or network."""
from std.pathlib import Path
from std.sys import argv
from httpcore.port import ascii_header
from httpx.port import normalize_path
from websockets.port import build_host, is_ipv6
from payload import decoded, object_fields, require_object, string_list_contains
from provider import Fields, token
from response import response
from wire import quote


def alnum(c: Int) -> Bool:
    return 48 <= c <= 57 or 65 <= c <= 90 or 97 <= c <= 122


def authority(name: String, port_text: String) raises -> String:
    if not (1 <= name.byte_length() <= 253) or not ascii_header(name):
        raise Error("expected synthetic ASCII hostname")
    var host = name.lower()
    if ":" in host:
        if not host.startswith("2001:db8:") or not is_ipv6(host):
            raise Error("expected unbracketed documentation IPv6 address")
    else:
        if not host.endswith(".invalid"):
            raise Error("expected a .invalid hostname")
        for part in host.split("."):
            if not (1 <= part.byte_length() <= 63) or part.startswith("-") or part.endswith("-"):
                raise Error("invalid hostname label")
            for b in part.as_bytes():
                if not alnum(Int(b)) and b != 45:
                    raise Error("invalid hostname character")
    if not (1 <= port_text.byte_length() <= 5) or port_text.startswith("0"):
        raise Error("expected port 1..65535")
    var port = 0
    for b in port_text.as_bytes():
        if b < 48 or b > 57:
            raise Error("invalid port")
        port = 10 * port + Int(b) - 48
    if port > 65535:
        raise Error("invalid port")
    # HTTPX lowercases DNS names, not the spelling of IPv6 literals.
    return build_host(name if ":" in host else host, port, True)


def check_usage_rejection(path: String) raises:
    # Replay only the first pre-delta rejection, never a general streaming error.
    if not Path(path).is_file():
        raise Error("expected a regular rejection capture")
    var data: List[UInt8]
    with open(path, "r") as f:
        data = f.read_bytes(1048577)
    if len(data) > 1048576:
        raise Error("capture exceeds 1 MiB")
    var fields = Fields()
    var status = 0
    var text = response(data, fields, status)
    if status != 400 and status != 422:
        raise Error("expected HTTP 400 or 422")
    var error = token(object_fields(text), "error")
    var message = token(object_fields(error), "message")
    if message.startswith("\""):
        var reason = decoded(message).lower()
        if "stream_options" in reason:
            for marker in ["extra", "not supported", "unrecognized", "unexpected", "unknown"]:
                if marker in reason:
                    return
    raise Error("expected a stream_options rejection in error.message")


def message_json(role: String, content: String) raises -> String:
    # Unix argv can contain arbitrary bytes. Validate before iterating codepoints.
    var raw = List[UInt8](capacity=content.byte_length())
    for b in content.as_bytes():
        raw.append(b)
    var message = String(from_utf8=raw^)
    return String("{\"role\":", quote(role), ",\"content\":", quote(message, True), "}")


def stream_usage(path: String, model: String) raises -> Bool:
    if not Path(path).is_file():
        raise Error("expected a model_overrides JSON file")
    var data: List[UInt8]
    with open(path, "r") as f:
        data = f.read_bytes(65537)
    if len(data) > 65536:
        raise Error("model overrides exceed 64 KiB")
    var overrides = require_object(String(from_utf8=data^))
    if "model_overrides" in overrides:
        raise Error("supply only the model_overrides section")
    if "custom" not in overrides:
        return True
    var section = require_object(overrides["custom"])
    # Exact spelling wins, then the first case-insensitive model match.
    # The stream policy does not inherit a provider's _default entry.
    var key = model.copy()
    if key not in section:
        var lower = model.lower()
        for candidate in section:
            if candidate != "_default" and candidate.lower() == lower:
                key = candidate
                break
    if key not in section:
        return True
    var fields = require_object(section[key])
    return token(fields, "stream_usage") != "false" and not string_list_contains(
        token(fields, "unsupported_params"), "stream_options"
    )


def request() raises -> String:
    var args = argv()
    var history = False
    var overrides = 0
    var start = 2
    while start < len(args):
        if not history and args[start] == "--messages":
            history = True
            start += 1
        elif not overrides and args[start] == "--model-overrides":
            overrides = start + 1
            start += 2
        else:
            break
    var first = start + 4
    var retry = len(args) >= first + 3 and args[len(args) - 2] == "--after-rejection"
    var end = len(args) - 2 * Int(retry)
    var count = end - first
    if history:
        if count < 2 or count > 128 or count % 2:
            raise Error("expected 1..64 ROLE TEXT pairs")
    elif count != 1:
        raise Error("expected HOST PORT PATH MODEL MESSAGE [--after-rejection FILE]")
    var host = authority(args[start], args[start + 1])
    var path = args[start + 2]
    if path.byte_length() > 2048 or not path.startswith("/") or "//" in path:
        raise Error("expected absolute origin path")
    for b in path.as_bytes():
        if not alnum(Int(b)) and b != 45 and b != 46 and b != 47 and b != 95 and b != 126:
            raise Error("invalid request path")
    var target = normalize_path(path)
    if not target.endswith("/chat/completions"):
        raise Error("expected chat completions endpoint")
    var model = args[start + 3]
    if not (1 <= model.byte_length() <= 128) or not alnum(Int(model.as_bytes()[0])):
        raise Error("expected model identifier")
    for b in model.as_bytes():
        if not alnum(Int(b)) and b != 45 and b != 46 and b != 47 and b != 58 and b != 95:
            raise Error("invalid model identifier")
    var usage = not overrides or stream_usage(args[overrides], model)
    var body = String("{\"messages\":[")
    var total = 0
    var name = model.lower()
    for i in range(first, end, 1 + Int(history)):
        var role = String("user")
        if history:
            role = args[i]
            if role != "user" and role != "assistant" and role != "system" and role != "developer":
                raise Error("unsupported text message role")
            # Hermes changes only the leading system role on this custom route.
            if i == first and role == "system" and ("gpt-5" in name or "codex" in name):
                role = "developer"
        var content = args[i + Int(history)]
        total += content.byte_length()
        if not content.byte_length() or total > 65536:
            raise Error("expected nonempty messages totaling at most 65536 bytes")
        if i != first:
            body += ","
        body += message_json(role, content)
    if retry:
        check_usage_rejection(args[end + 1])
    body.write("],\"model\":", quote(model), ",\"stream\":true")
    if usage and not retry:
        body += ",\"stream_options\":{\"include_usage\":true}"
    body += "}"
    return String(
        "POST ", target, " HTTP/1.1\r\nHost: ", host,
        "\r\nAccept: application/json\r\nContent-Type: application/json\r\nContent-Length: ",
        String(body.byte_length()), "\r\n\r\n", body,
    )
