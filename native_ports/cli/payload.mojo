"""Bounded, non-recursive JSON extraction for offline provider events."""

from wire import quote
from ujson import (
    K_ARRAY_END, K_ARRAY_START, K_FLOAT, K_INT, K_KEY, K_OBJECT_END,
    K_OBJECT_START, K_STRING, mujson_parse,
)


def _scan(
    text: String, mut kinds: List[UInt8], mut starts: List[Int],
    mut ends: List[Int], mut strings: List[UInt8], mut types: List[UInt8],
    mut states: List[UInt8], mut errors: List[Int],
) -> Int:
    # Keep all owners borrowed until the integer-address ABI call returns.
    return mujson_parse(
        Int(text.as_bytes().unsafe_ptr()), text.byte_length(), Int(kinds.unsafe_ptr()),
        Int(starts.unsafe_ptr()), Int(ends.unsafe_ptr()), Int(strings.unsafe_ptr()),
        Int(types.unsafe_ptr()), Int(states.unsafe_ptr()), Int(errors.unsafe_ptr()),
    )


struct _Tokens(Movable):
    var count: Int
    var kinds: List[UInt8]
    var starts: List[Int]
    var ends: List[Int]
    var strings: String

    def __init__(out self, text: String) raises:
        var n = text.byte_length()
        if n == 0 or n > 1024 * 1024:
            raise Error("JSON payload outside size limit")
        # At most n events and decoded bytes, plus a root slot on each stack.
        self.kinds = List[UInt8](length=n, fill=0)
        self.starts = List[Int](length=n, fill=0)
        self.ends = List[Int](length=n, fill=0)
        var raw = List[UInt8](length=n, fill=0)
        var types = List[UInt8](length=n + 1, fill=0)
        var states = List[UInt8](length=n + 1, fill=0)
        var errors = List[Int](length=3, fill=0)
        self.count = _scan(
            text, self.kinds, self.starts, self.ends, raw, types, states, errors
        )
        if self.count <= 0:
            raise Error("invalid JSON")
        raw.resize(errors[2], 0)
        self.strings = String(from_utf8=raw^)


def decoded(value: String) raises -> String:
    """Decode a previously checked JSON string token."""
    if value.startswith('"') and value.endswith('"') and value.byte_length() >= 2 and "\\" not in value:
        return String(value[byte=1:value.byte_length()-1])
    var tokens = _Tokens(value)
    if tokens.count != 1 or tokens.kinds[0] != K_STRING:
        raise Error("expected a JSON string")
    return tokens.strings


def argument_text(raw: String) raises -> String:
    """Match json.dumps(ensure_ascii=False) for decoded integer-only JSON containers."""
    if raw.startswith('"'):
        return decoded(raw)
    if not (raw.startswith("{") or raw.startswith("[")):
        raise Error("expected tool argument string or container")
    var tokens = _Tokens(raw)
    var out = String()
    var previous = UInt8(K_ARRAY_START)
    var keys = List[Dict[String, Bool]]()
    for i in range(tokens.count):
        var kind = tokens.kinds[i]
        var start = tokens.starts[i]
        var end = tokens.ends[i]
        if kind == K_FLOAT:
            raise Error("send floating-point arguments as JSON text")
        if kind == K_OBJECT_START:
            keys.append({})
        elif kind == K_OBJECT_END:
            _ = keys.pop()
        if kind != K_ARRAY_END and kind != K_OBJECT_END:
            if previous == K_KEY:
                out += ": "
            elif previous != K_ARRAY_START and previous != K_OBJECT_START:
                out += ", "
        if kind == K_KEY or kind == K_STRING:
            var value = String(tokens.strings[byte=start:end])
            if kind == K_KEY:
                if value in keys[len(keys) - 1]:
                    raise Error("duplicate tool argument key")
                keys[len(keys) - 1][value] = True
            out += quote(value, True)
        elif kind == K_INT and raw[byte=start:end] == "-0":
            out += "0"
        else:
            out += raw[byte=start:end]
        previous = kind
    return out^


def _number_ok(text: String, start: Int, end: Int) -> Bool:
    # ujson also accepts NaN, Infinity, 01 and 1. (including 1.e2).
    var data = text.as_bytes()
    var i = start + Int(data[start] == 45)
    if i >= end or not (48 <= Int(data[i]) <= 57):
        return False
    if data[i] == 48 and i + 1 < end and 48 <= Int(data[i + 1]) <= 57:
        return False
    while i < end:
        if data[i] == 46:
            return i + 1 < end and 48 <= Int(data[i + 1]) <= 57
        i += 1
    return True


def string_list_contains(text: String, name: String) raises -> Bool:
    """Hermes ignores an entire unsupported_params list if any member is invalid."""
    if not text.startswith("["):
        return False
    var items = _Tokens(text)
    var found = False
    for i in range(1, items.count - 1):
        if items.kinds[i] != K_STRING or items.starts[i] == items.ends[i]:
            return False
        if items.strings[byte=items.starts[i]:items.ends[i]] == name:
            found = True
    return found


def object_fields(text: String) raises -> Dict[String, String]:
    # Malformed provider event data means no object. Explicit configuration
    # instead calls require_object and must never silently enable defaults.
    try:
        return require_object(text)
    except:
        return {}


def require_object(text: String) raises -> Dict[String, String]:
    """Map decoded top-level names to their exact value tokens, last key wins."""
    var result: Dict[String, String] = {}
    var items: List[String] = []
    _extract(text, False, result, items)
    return result^


def array_items(text: String) raises -> List[String]:
    var fields: Dict[String, String] = {}
    var items: List[String] = []
    if text != "null":
        _extract(text, True, fields, items)
    return items^


def _extract(text: String, array: Bool, mut result: Dict[String, String],
             mut items: List[String]) raises:
    var tokens = _Tokens(text)
    if array and tokens.kinds[0] != K_ARRAY_START:
        raise Error("expected JSON array")
    if not array and tokens.kinds[0] != K_OBJECT_START:
        raise Error("expected JSON object")
    var data = text.as_bytes()
    var cursor = tokens.ends[0]
    var depth = 1
    var key = String()
    var value_start = 0
    for i in range(1, tokens.count - 1):
        var kind = tokens.kinds[i]
        var start = tokens.starts[i]
        var end = tokens.ends[i]
        if kind == K_KEY or kind == K_STRING:
            # String offsets refer to decoded storage, not the source. Walk
            # forward only, recovering raw spans and rejecting raw controls.
            if kind == K_KEY and depth == 1:
                key = String(tokens.strings[byte=start:end])
            while cursor < len(data) and data[cursor] != 34:
                cursor += 1
            start = cursor
            cursor += 1
            while cursor < len(data) and data[cursor] != 34:
                if data[cursor] < 32:
                    raise Error("invalid JSON control")
                if data[cursor] == 92:
                    cursor += 1
                cursor += 1
            if cursor >= len(data):
                raise Error("unterminated JSON string")
            end = cursor + 1
        elif kind == K_INT or kind == K_FLOAT:
            if not _number_ok(text, start, end):
                raise Error("invalid JSON number")
        cursor = end
        if kind == K_KEY:
            continue
        if depth == 1:
            value_start = start
        if kind == K_OBJECT_START or kind == K_ARRAY_START:
            depth += 1
        elif kind == K_OBJECT_END or kind == K_ARRAY_END:
            depth -= 1
        if depth == 1:
            if array:
                items.append(String(text[byte=value_start:end]))
            else:
                result[key] = String(text[byte=value_start:end])
