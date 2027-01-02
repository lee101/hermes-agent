"""Deterministic part of Hermes compute_error_backoff for a retryable 429."""
from std.pathlib import Path
from std.math import isfinite
from httpcore.port import ascii_header
from payload import decoded, object_fields
from provider import Fields, token


def headers(path: String) raises -> Fields:
    if not Path(path).is_file():
        raise Error("expected regular headers file")
    var raw: String
    with open(path, "r") as f:
        var data = f.read_bytes(65537)
        if len(data) > 65536:
            raise Error("headers exceed 64 KiB")
        raw = String(from_utf8=data^)
    return parse_headers(raw)


def parse_headers(raw: String, http: Bool = False) raises -> Fields:
    if not ascii_header(raw):
        raise Error("expected ASCII response headers")
    var hints = Fields()
    for line in raw.split("\n"):
        var field = String(line)
        if field.endswith("\r"):
            field = String(line[byte=0:line.byte_length()-1])
        if not field.byte_length():
            continue
        var colon = field.find(":")
        if colon <= 0:
            raise Error("expected header name and value")
        var name = String(field[byte=0:colon]).lower()
        for b in name.as_bytes():
            var ch = Int(b)
            if ch <= 32 or ch >= 127 or (http and (
                ch == 34 or 40 <= ch <= 41 or ch == 44 or ch == 47 or
                58 <= ch <= 64 or 91 <= ch <= 93 or ch == 123 or ch == 125
            )):
                raise Error("invalid header name")
        var value = String(field[byte=colon+1:])
        for b in value.as_bytes():
            if (b < 32 and b != 9) or b == 127:
                raise Error("invalid header value")
        if name == "retry-after" or name == "retry-after-ms":
            if name in hints:
                raise Error("duplicate retry header")
            hints[name] = String(value.strip())
        elif http and (name == "content-length" or name == "transfer-encoding"
                       or name == "content-encoding" or name == "trailer"):
            if name in hints:
                raise Error("duplicate framing header")
            hints[name] = String(value.strip()).lower()
    return hints^


def duration(raw: String) raises -> Float64:
    # A valid zero ms suppresses Retry-After; invalid ms does not.
    var value: Float64
    try:
        value = Float64(raw)
    except:
        return -1.0
    return max(0.0, value) if isfinite(value) else -1.0


def seconds(raw: String) raises -> Float64:
    if "," in raw or " " in raw:
        raise Error("expected numeric Retry-After, not a date")
    return duration(raw)


def body_wait(fields: Fields) raises -> Float64:
    var raw = token(fields, "retry_after")
    if raw.startswith("\""):
        return seconds(String(decoded(raw).strip()))
    return duration(raw)


def retry_decision(result: String, hints: Fields, http_status: Int = 0) raises -> String:
    var error = object_fields(result)
    var code = token(error, "status_code")
    if http_status and http_status != 200 and http_status != 429:
        raise Error("expected HTTP 200 or 429 for retry replay")
    if code != "429" and not (code == "null" and http_status == 429):
        raise Error("retry replay requires a 429 provider error")
    var wait = duration(token(hints, "retry-after-ms"))
    if wait > 0:
        wait = max(1.0, wait / 1000.0)
    elif wait < 0:
        wait = seconds(token(hints, "retry-after"))
    if wait <= 0:
        var body = object_fields(token(error, "body"))
        var nested = object_fields(token(body, "error"))
        wait = body_wait(nested)
        if wait <= 0:
            wait = body_wait(body)
    if wait <= 0:
        raise Error("no positive cooldown; adaptive backoff not supported")
    return String("{\"status_code\":429,\"wait_seconds\":", String(min(wait, 600.0)), "}")
