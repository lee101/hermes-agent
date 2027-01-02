"""Offline counterpart of chat_completion_helpers._parse_provider_sse_events."""
from std.pathlib import Path
from std.sys import argv
from sse import scan_wide
from wire import quote, status
from provider import error_event, fallback, is_failure
from retry import headers, retry_decision
from provider import Fields
from response import response
from completion import Completion


struct Event(Movable):
    var has_event: Bool
    var name: String
    var has_data: Bool
    var data: String
    var comments: List[String]
    var fields: Dict[String, String]

    def __init__(out self):
        self.has_event = False
        self.name = ""
        self.has_data = False
        self.data = ""
        self.comments = []
        self.fields = {}

    def status_code(self) raises -> Int:
        for comment in self.comments:
            var code = status(comment)
            if code:
                return code
        for key in ["status", "status_code", "http_status"]:
            if key in self.fields:
                var code = status(self.fields[key])
                if code:
                    return code
        return 0

    def emit(self, mut result: String, errors: Bool) raises:
        # An empty data line counts, but an empty event name alone does not.
        if not (self.has_data or self.name.byte_length() or len(self.comments) or len(self.fields)):
            return
        var code = self.status_code()
        if errors:
            result = error_event(self.name, self.data, code)
            return
        if result.byte_length() > 1:
            result += ","
        result.write("{\"event\":", quote(self.name) if self.has_event else String("null"),
                     ",\"data\":", quote(self.data), ",\"comments\":[")
        for i in range(len(self.comments)):
            if i:
                result += ","
            result += quote(self.comments[i])
        result += "],\"fields\":{"
        var first = True
        for key in self.fields:
            if not first:
                result += ","
            first = False
            result.write(quote(key), ":", quote(self.fields[key]))
        result.write("},\"status_code\":", String(code) if code else String("null"), "}")


def scan_capture(points: List[UInt32], mut rows: List[Int32]) -> Int:
    # Borrow both buffers for the entire ABI call; raw addresses lose their origins.
    return scan_wide(Int(points.unsafe_ptr()), len(points), Int(rows.unsafe_ptr()), len(rows) // 5)


def parse_events(text: String, reason: String, assemble: Bool = False) raises -> String:
    var completion = Completion()
    var errors = is_failure(reason)
    if not text.byte_length() and not assemble:
        return fallback(text, reason) if errors else String("[]")
    # The existing SSE kernel returns code point offsets, not UTF-8 byte offsets.
    var points = List[UInt32]()
    var offsets = List[Int]()
    var pos = 0
    for c in text.codepoints():
        if len(points) == 262144:
            raise Error("more than 262144 code points")
        offsets.append(pos)
        var u = UInt32(c)
        points.append(u)
        pos += 1 + Int(u >= 128) + Int(u >= 2048) + Int(u >= 65536)
    offsets.append(pos)
    comptime LIMIT = 8192
    var rows = List[Int32](length=5 * LIMIT, fill=0)
    var count = scan_capture(points, rows)
    if count < 0:
        raise Error("more than 8192 SSE lines")
    var current = Event()
    var result = String("" if errors else "[")
    for i in range(0, 5 * count, 5):
        var kind = Int(rows[i])
        if kind == 0:
            if assemble:
                completion.observe(current.name, current.data)
            else:
                current.emit(result, errors)
            if errors and result.byte_length():
                return result^
            current = Event()
            continue
        var start = offsets[Int(rows[i + 3])]
        var end = offsets[Int(rows[i + 4])]
        var value = String(text[byte=start:end])
        if kind == 1:
            current.comments.append(value^)
        elif kind == 2:
            current.has_event = True
            current.name = value^
        elif kind == 3:
            if current.has_data:
                current.data += "\n"
            current.has_data = True
            current.data += value
        else:
            var a = offsets[Int(rows[i + 1])]
            var b = offsets[Int(rows[i + 2])]
            var key = String(text[byte=a:b])
            # In error mode a whole JSON document may look like an unknown
            # SSE field. Only the status fields affect error selection.
            if not errors:
                for byte in key.as_bytes():
                    if byte > 127:
                        raise Error("non-ASCII field name")
            current.fields[key.lower()] = value^
    if assemble:
        completion.observe(current.name, current.data)
        return completion.finalize()
    current.emit(result, errors)
    if errors:
        if result.byte_length():
            return result^
        return fallback(text, reason)
    result += "]"
    return result^


def replay() raises -> String:
    var args = argv()
    var first = 2
    var http = len(args) > first and args[first] == "--http"
    first += Int(http)
    var assemble = len(args) > first and args[first] == "--completion"
    first += Int(assemble)
    var reason = String()
    var finish = len(args) > first and args[first] == "--finish-reason"
    var retry = False
    if finish:
        if assemble:
            raise Error("choose completion or error inspection")
        if len(args) < first + 3:
            raise Error("expected --finish-reason REASON FILE...")
        reason = args[first + 1].lower()
        first += 2
        if http and args[first] == "--retry":
            retry = True
            first += 1
        elif not http and args[first] == "--retry-headers":
            retry = True
            first += 2
    if not (1 <= len(args) - first <= 64):
        raise Error("expected 1 to 64 capture files in stream order")
    # A chunk can split a code point or CRLF. Decode and frame only after joining.
    var raw = List[UInt8]()
    for i in range(first, len(args)):
        if not Path(args[i]).is_file():
            raise Error("expected a regular capture file")
        with open(args[i], "r") as f:
            var block = f.read_bytes(1048577 - len(raw))
            raw.extend(block^)
            if len(raw) > 1048576:
                raise Error("capture exceeds 1 MiB")
    var hints = Fields()
    var status = 0
    var text = response(raw, hints, status) if http else String(from_utf8=raw^)
    if finish and not is_failure(reason):
        return "null"
    if assemble and http and not (200 <= status < 300):
        raise Error("expected successful HTTP response")
    var result = parse_events(text, reason, assemble)
    if assemble:
        return result^
    if retry:
        if not http:
            hints = headers(args[first - 1])
        return retry_decision(result, hints, status)
    if http and not finish:
        return String("{\"http_status\":", status, ",\"events\":", result, "}")
    return result^
