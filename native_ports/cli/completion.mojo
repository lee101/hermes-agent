"""Offline RelayChatAccumulator for chat-completions SSE. Never dispatch tools."""
from payload import argument_text, array_items, decoded, require_object
from sse import space
from provider import Fields, token, truth
from wire import quote


def _text(raw: String) raises -> String:
    return String() if raw == "null" else decoded(raw)


def _nullable(value: String) -> String:
    return quote(value) if value.byte_length() else String("null")


def _part(raw: String) raises -> String:
    if raw.startswith("\""):
        return decoded(raw)
    if raw.startswith("{"):
        var part = require_object(raw)
        var kind = _text(token(part, "type")).strip().lower()
        if kind in ["image", "image_url", "input_image", "audio", "input_audio"]:
            return ""
        for key in ["text", "content", "input_text", "output_text", "summary_text"]:
            var value = token(part, key)
            if value.startswith("\""):
                return decoded(value)
    return ""


def _flatten(raw: String) raises -> String:
    if raw.startswith("["):
        var result = String()
        for part in array_items(raw):
            result += _part(part)
        return result^
    if raw.startswith("{"):
        var text = _part(raw)
        if not text.byte_length():
            raise Error("unsupported content object")
        return text^
    return _text(raw)


def _thought(raw: String) raises -> Bool:
    if not raw.startswith("{"):
        return False
    var extra = require_object(raw)
    var google = token(extra, "google")
    if google.startswith("{"):
        return token(require_object(google), "thought") == "true"
    return token(extra, "thought") == "true"


struct _Call(Copyable, Movable):
    var identifier: String
    var name: String
    var arguments: String
    var extra: String
    var signature: String
    var started: Bool
    var depth: Int
    var quoted: Bool
    var escaped: Bool

    def __init__(out self):
        self.identifier = ""
        self.name = ""
        self.arguments = ""
        self.extra = "null"
        self.signature = ""
        self.started = False
        self.depth = 0
        self.quoted = False
        self.escaped = False

    def closed(self) -> Bool:
        return self.started and self.depth == 0 and not self.quoted

    def append(mut self, fragment: String):
        # Track balance across fragments, not validity: even a trailing comma
        # can close a slot. Never rescan or parse partially generated JSON.
        self.arguments += fragment
        for b in fragment.as_bytes():
            if self.quoted:
                if self.escaped:
                    self.escaped = False
                elif b == 92:
                    self.escaped = True
                elif b == 34:
                    self.quoted = False
            elif b == 34:
                self.quoted = True
            elif b == 91 or b == 123:
                self.started = True
                self.depth += 1
            elif b == 93 or b == 125:
                self.depth -= 1

    def render(self) -> String:
        var result = String('{"id":', quote(self.identifier), ',"type":"function","function":{"name":',
                            quote(self.name), ',"arguments":', quote(self.arguments),
                            '},"extra_content":', self.extra)
        if self.signature.byte_length():
            result.write(',"thought_signature":', quote(self.signature))
        result += "}"
        return result^


struct _Calls(Movable):
    var slots: Dict[Int, _Call]
    var active: Dict[Int, Int]
    var last: Dict[Int, String]
    var next_slot: Int

    def __init__(out self):
        self.slots = {}
        self.active = {}
        self.last = {}
        self.next_slot = 0

    def feed(mut self, raw: String) raises:
        var delta = require_object(raw)
        var index = token(delta, "index")
        var idx = 0
        if index != "null":
            if index.byte_length() > 9:
                raise Error("tool index too large")
            for b in index.as_bytes():
                if b < 48 or b > 57:
                    raise Error("expected nonnegative tool index")
                idx = idx * 10 + Int(b) - 48
        var identifier = token(delta, "id")
        var value = String()
        if identifier.startswith("\""):
            value = decoded(identifier)
        elif identifier != "null":
            if identifier == "true" or identifier == "false" or identifier.startswith("[") or identifier.startswith("{") or "." in identifier or "e" in identifier or "E" in identifier:
                raise Error("expected string or integer tool id")
            value = String("0") if identifier == "-0" else identifier
        var function = token(delta, "function")
        var fields: Fields = {}
        if function != "null":
            fields = require_object(function)
        var name = _text(token(fields, "name"))
        var slot = self.active[idx] if idx in self.active else idx
        if truth(identifier):
            # Preserve the distinction between integer and string IDs while
            # comparing decoded strings independent of their wire escaping.
            var key = quote(value) if identifier.startswith("\"") else identifier
            if idx in self.last and self.last[idx] != key and name.byte_length():
                if self.slots[slot].name != name or self.slots[slot].closed():
                    slot = self.next_slot
            self.last[idx] = key^
        self.active[idx] = slot
        if slot not in self.slots:
            self.slots[slot] = _Call()
            self.next_slot = max(self.next_slot, slot + 1)
        if value.byte_length():
            self.slots[slot].identifier = value^
        if name.byte_length():
            self.slots[slot].name = name^
        var args = token(fields, "arguments")
        if truth(args):
            self.slots[slot].append(argument_text(args))
        var sig = token(fields, "thought_signature")
        if sig.startswith("\"") and truth(sig):
            self.slots[slot].signature = decoded(sig)
        var extra = token(delta, "extra_content")
        if extra == "null":
            var model_extra = token(delta, "model_extra")
            if model_extra.startswith("{"):
                extra = token(require_object(model_extra), "extra_content")
        if extra != "null":
            self.slots[slot].extra = extra^

    def render(self) raises -> String:
        if not len(self.slots):
            return "null"
        var indices = List[Int]()
        for slot in self.slots:
            indices.append(slot)
        sort(Span(indices))
        var result = String("[")
        for slot in indices:
            if result.byte_length() > 1:
                result += ","
            result += self.slots[slot].render()
        result += "]"
        return result^


struct Completion(Movable):
    var model: String
    var usage: String
    var role: String
    var finish: String
    var content: String
    var reasoning: String
    var mid_line: Bool
    var refusal: String
    var details: String
    var calls: _Calls
    var done: Bool
    var seen: Bool

    def __init__(out self):
        self.model = "null"
        self.usage = "null"
        self.role = '"assistant"'
        self.finish = '"stop"'
        self.content = ""
        self.reasoning = ""
        self.mid_line = False
        self.refusal = ""
        self.details = ""
        self.calls = _Calls()
        self.done = False
        self.seen = False

    def observe(mut self, event: String, data: String) raises:
        if self.done:
            return
        if event == "error":
            raise Error("provider error event")
        if not data.byte_length():
            return
        if data == "[DONE]":
            self.done = True
            return
        var chunk = require_object(data)
        if truth(token(chunk, "error")):
            raise Error("provider error payload")
        if truth(token(chunk, "model")):
            self.model = chunk["model"]
        if truth(token(chunk, "usage")):
            self.usage = chunk["usage"]
        var choices = array_items(token(chunk, "choices"))
        if not len(choices):
            return
        var choice = require_object(choices[0])
        self.seen = True
        if truth(token(choice, "finish_reason")):
            self.finish = choice["finish_reason"]
        var raw = token(choice, "delta")
        if raw == "null":
            return
        var delta = require_object(raw)
        if truth(token(delta, "role")):
            self.role = delta["role"]
        var text = _flatten(token(delta, "content"))
        var reason = token(delta, "reasoning_content")
        if not truth(reason):
            reason = token(delta, "reasoning")
        var thought = _flatten(reason)
        if _thought(token(delta, "extra_content")):
            thought += text
        else:
            self.content += text
        if self.mid_line and thought.startswith("**") and "**" in thought[byte=2:]:
            self.reasoning += "\n\n"
        for c in thought.codepoints():
            self.mid_line = not space(Int(UInt32(c)))
        self.reasoning += thought
        var refusal = token(delta, "refusal")
        if refusal.startswith("\""):
            self.refusal += decoded(refusal)
        for detail in array_items(token(delta, "reasoning_details")):
            if self.details.byte_length():
                self.details += ","
            self.details += detail
        for call in array_items(token(delta, "tool_calls")):
            self.calls.feed(call)

    def finalize(self) raises -> String:
        if not self.seen:
            raise Error("no completion choice")
        var details = String("[", self.details, "]") if self.details.byte_length() else String("null")
        return String('{"model":', self.model, ',"usage":', self.usage,
                      ',"choices":[{"message":{"role":', self.role,
                      ',"content":', _nullable(self.content),
                      ',"reasoning_content":', _nullable(self.reasoning),
                      ',"refusal":', _nullable(self.refusal),
                      ',"reasoning_details":', details, ',"tool_calls":', self.calls.render(),
                      '},"finish_reason":', self.finish, "}]}")
