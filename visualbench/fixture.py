"""Offline OpenAI-compatible fixture. No real provider, credentials or model."""
import json
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer

PROMPT = "Read release.txt. Which channel and build are listed?"
ANSWER = "Channel: canary. Build: 417."
CONTENTS = "channel=canary\nbuild=417\n"


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, payload):
        data = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.reply({"object": "list", "data": [{"id": "jojo-fixture", "object": "model"}]})

    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        if not self.path.endswith("/chat/completions") or not 0 < size <= 2_000_000:
            self.send_error(400)
            return
        body = json.loads(self.rfile.read(size))
        messages = body["messages"]
        tools = [t.get("function", {}).get("name") for t in body.get("tools", [])]
        if len(self.server.steps) == 0 and "read_file" in tools and PROMPT in str(messages[-1]):
            step = "read_file"
            message = {"role": "assistant", "content": None, "tool_calls": [{
                "type": "function", "id": "call_read", "function": {
                    "name": "read_file", "arguments": json.dumps({"path": "release.txt"}),
                },
            }]}
        elif self.server.steps == ["read_file"] and any(
            m.get("role") == "tool" and m.get("tool_call_id") == "call_read"
            and all(line in str(m["content"]) for line in CONTENTS.splitlines()) for m in messages
        ):
            step = "answer"
            message = {"role": "assistant", "content": ANSWER}
        else:
            self.server.errors.append((len(messages), tools, [m.get("role") for m in messages]))
            self.send_error(400, "Unexpected fixture request")
            return
        self.server.steps.append(step)
        payload = {
            "id": "chatcmpl-jojo", "model": body["model"], "object": "chat.completion", "created": 1,
            "choices": [{"index": 0, "message": message, "finish_reason": "tool_calls" if step == "read_file" else "stop"}],
            "usage": {"prompt_tokens": 40, "completion_tokens": 10, "total_tokens": 50},
        }
        if not body.get("stream"):
            self.reply(payload)
            return
        for i, tool in enumerate(message.get("tool_calls", [])):
            tool["index"] = i
        payload["object"] = "chat.completion.chunk"
        reason = payload["choices"][0]["finish_reason"]
        begin = dict(payload, usage=None, choices=[{"index": 0, "delta": message, "finish_reason": None}])
        payload["choices"] = [{"index": 0, "delta": {}, "finish_reason": reason}]
        data = f"data: {json.dumps(begin)}\n\ndata: {json.dumps(payload)}\n\ndata: [DONE]\n\n".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


@contextmanager
def provider():
    with HTTPServer(("127.0.0.1", 0), Fixture) as server:
        server.steps, server.errors = [], []
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield server
        finally:
            server.shutdown()
            worker.join(timeout=5)
