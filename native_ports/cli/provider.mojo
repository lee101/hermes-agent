"""ProviderStreamError status and body for an offline, completed capture."""
from payload import decoded, object_fields
from wire import quote, status

comptime Fields = Dict[String, String]


def is_failure(reason: String) -> Bool:
    return reason == "error" or reason == "error_finish" or reason == "network_error"


def token(fields: Fields, key: String) raises -> String:
    return fields[key] if key in fields else String("null")


def truth(value: String) raises -> Bool:
    if value == "null" or value == "false" or value == "\"\"" or value == "0" or value == "-0":
        return False
    if value.startswith("[") or value.startswith("{"):
        return value[byte=1:value.byte_length()-1].strip().byte_length() != 0
    if value == "true" or value.startswith("\""):
        return True
    if "." in value or "e" in value or "E" in value:
        return Float64(value) != 0
    return True


def as_text(value: String) raises -> String:
    if value.startswith("\""):
        return decoded(value)
    if value == "true":
        return "True"
    if value.startswith("[") or value.startswith("{") or "." in value or "e" in value or "E" in value:
        raise Error("unsupported non-string provider message or code")
    return value


def status_value(value: String) raises -> Int:
    if value.startswith("\""):
        return status(decoded(value))
    # Python accepts integers, not floats or an embedded three-digit substring.
    if value.byte_length() == 3 and not ("e" in value or "E" in value or "." in value):
        return status(value)
    return 0


def payload_status(fields: Fields) raises -> Int:
    comptime names = ("status_code", "status", "http_status", "code")
    comptime for i in range(3):
        var code = status_value(token(fields, names[i]))
        if code:
            return code
    var error = token(fields, "error")
    if error.startswith("{"):
        var nested = object_fields(error)
        comptime for i in range(4):
            var code = status_value(token(nested, names[i]))
            if code:
                return code
    return status_value(token(fields, "code"))


def body(fields: Fields, original: String, code: Int) raises -> String:
    if token(fields, "error").startswith("{"):
        return original
    var label = String("provider_stream_error")
    if code:
        label = "HTTP_" + String(code)
    var message = String("Provider stream returned an error event.")
    for key in ["code", "error_code", "type"]:
        var value = token(fields, key)
        if truth(value):
            label = as_text(value)
            break
    for key in ["message", "error_description", "error"]:
        var value = token(fields, key)
        if truth(value):
            message = as_text(value)
            break
    var result = String("{\"error\":{\"message\":", quote(message), ",\"code\":", quote(label))
    for key in ["request_id", "param", "type"]:
        var value = token(fields, key)
        if truth(value):
            result.write(",", quote(key), ":", value)
    result += "}}"
    return result^


def envelope(code: Int, content: String) -> String:
    return String("{\"status_code\":", String(code) if code else String("null"),
                  ",\"body\":", content, "}")


def error_event(name: String, data: String, stream_status: Int) raises -> String:
    var text = String(data.strip())
    var fields = object_fields(text) if text.startswith("{") else Fields()
    var payload_code = payload_status(fields)
    var code = stream_status if stream_status else payload_code
    var error = token(fields, "error")
    if not (
        code >= 400 or name.lower() == "error" or error.startswith("{") or error.startswith("\"")
        or (truth(token(fields, "message")) and (
            truth(token(fields, "code")) or truth(token(fields, "error_code")) or payload_code != 0
        ))
    ):
        return ""
    return envelope(code, body(fields, text, code))


def fallback(text: String, reason: String) raises -> String:
    var raw = String(text.strip())
    if not raw.byte_length():
        return envelope(0, String("{\"error\":{\"code\":", quote(reason),
            ",\"message\":", quote("stream ended with finish_reason=" + reason), "}}"))
    var fields = object_fields(raw) if raw.startswith("{") else Fields()
    var code = payload_status(fields)
    return envelope(code, body(fields, raw, code))
