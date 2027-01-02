"""Compare native SSE and HTTP assembly with the actual Hermes Relay collector."""
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable

REFERENCE = """
import json, sys
from agent.chat_completion_helpers_relay import RelayChatAccumulator
results = []
for stream in json.load(sys.stdin):
    collector = RelayChatAccumulator()
    for chunk in stream:
        collector.observe(chunk)
    results.append(collector.finalize())
json.dump(results, sys.stdout)
"""


def chunk(**delta: object) -> dict:
    return {"choices": [{"delta": delta}]}


def call(identifier: str | int, name: str | None, args: str | dict, index: int = 0) -> dict:
    return {"index": index, "id": identifier, "function": {"name": name, "arguments": args}}


def cases() -> list[list[dict]]:
    signed = call(0, "lookup", '{"city":"Oslo"}', 7)
    signed["function"]["thought_signature"] = "opaque"
    signed["extra_content"] = {"google": {"thought_signature": "preserved"}}
    streams = [
        [chunk(role="assistant", content="Hi 🚀"), chunk(content="\nthere"),
         {"choices": [{"finish_reason": "length"}]}, {"choices": [], "usage": {"total_tokens": 12}}],
        [chunk(content=None)], [chunk(refusal="no"), chunk(refusal=" thanks")],
        [chunk(reasoning_content="first", reasoning="ignored"), chunk(reasoning="**Next**"),
         chunk(reasoning=" **"), chunk(reasoning="last**"), chunk(content="answer")],
        [chunk(content="hidden", extra_content={"thought": True}, reasoning="also "),
         chunk(content="visible", extra_content={"thought": True, "google": {"thought": False}}),
         chunk(content="secret", extra_content={"google": {"thought": True}})],
        [chunk(content=["a", {"text": "b"}, {"type": "image", "text": "ignored"},
                        {"output_text": "c"}], reasoning_details=[{"signature": "x"}, None]),
         chunk(reasoning_details=[{"parts": [True, 1, {}, ""]}])],
        [{**chunk(content="one"), "model": "old"}, {"model": "new", "usage": {"x": 2}},
         {"usage": {}, "choices": [{"delta": {"content": "two"}}, {"delta": {"content": "bad"}}]}],
        [chunk(tool_calls=[signed, call("a", "read", "{")]),
         chunk(tool_calls=[call("b", "", '"x":1,}')]),
         chunk(tool_calls=[call("c", "read", "{}")]), {"choices": [{"finish_reason": "tool_calls"}]}],
        [chunk(tool_calls=[call(7, "read", "{"), call("7", "write", "{}")])],
        [chunk(tool_calls=[call("a", "lookup", {"é": [True, False, 2, None, {"a": "\t\n\"\\"}]})])],
        [chunk(tool_calls=[call(str(i), name, args)]) for i, (name, args) in enumerate([
            ("terminal", ""), (None, '{"com'), (None, 'mand": '), (None, '"ls"}')], 1)],
        [chunk(tool_calls=[call(str(i), name, args)]) for i, (name, args) in enumerate([
            ("terminal", '{"command": '), ("terminal", '"echo \\"}{\\""}'),
            ("terminal", '{"command": "pwd",}'), ("terminal", '{"command": "ls"}'),
            ("read_file", "{}")], 1)],
        [chunk(tool_calls=[{"function": {"name": "x"}, "model_extra": {"extra_content": {"q": 2}}}])],
    ]
    rng = random.Random(9124)
    for _ in range(32):
        stream = []
        for index in (2, 0, 2):
            args = json.dumps({"q": ['x\\"}]', 3, {"text": "é"}]}, ensure_ascii=False)
            while args:
                width = rng.randint(1, 7)
                stream.append(chunk(tool_calls=[call(len(stream) + 1, "same", args[:width], index)]))
                args = args[width:]
        streams.append(stream)
    streams.append([chunk(tool_calls=[call("a", "long", "x" * 64)]) for _ in range(1000)])
    return streams


def reference(streams: list[list[dict]], home: Path, env: dict) -> list[dict]:
    oracle = subprocess.run([sys.executable, "-I", "-c", REFERENCE], cwd=home, env=env,
                            input=json.dumps(streams).encode(), capture_output=True, timeout=30, check=True)
    return json.loads(oracle.stdout)


def check_completion(binary: Path, home: Path, root: Path, env: dict,
                     invoke: Callable, check_launcher: Callable | None) -> None:
    streams = cases()
    if check_launcher is None:
        expected = json.loads(Path(__file__).with_name("expected.json").read_text())
    else:
        expected = reference(streams, home, env)
    first, last = root / "first", root / "last"
    for i, (stream, result) in enumerate(zip(streams, expected, strict=True)):
        data = b": keepalive\r\n\r\n" + b"".join(
            b"data: " + json.dumps(item, ensure_ascii=False).encode() + b"\r\n\r\n" for item in stream)
        if i != 1:
            data += b"data: [DONE]\n\ndata: ignored\n\n"
        for http in (False, True):
            raw = data
            args = ["replay"]
            if http:
                args.append("--http")
                raw = f"HTTP/1.1 200 OK\r\nContent-Length: {len(data)}\r\n\r\n".encode() + data
            cut = raw.index("🚀".encode()) + 1 if i == 0 else len(raw) // 2
            first.write_bytes(raw[:cut])
            last.write_bytes(raw[cut:])
            args.extend(["--completion", str(first), str(last)])
            actual = invoke([binary, *args], native=True)
            if actual[0] or actual[2] or json.loads(actual[1]) != result:
                raise AssertionError((i, http, actual[0], actual[1][:500], actual[2][:200], str(result)[:500]))
            if not i and check_launcher is not None:
                check_launcher(args, env, actual)

    invalid = [b"", b"data: [DONE]", b"data: {", b"event: error\ndata: {}",
               b'data: {"error":{"message":"no"}}', b'data: {"choices":{}}',
               b'data: {"choices":[{"delta":{"tool_calls":[{"index":-1}]}}]}',
               b'data: {"choices":[{"delta":{"tool_calls":[{"function":{"arguments":{"a":1.2}}}]}}]}',
               b'data: {"choices":[{"delta":{"tool_calls":[{"function":{"arguments":{"a":1,"a":2}}}]}}]}',
               b'data: {"choices":[{}]}\n\ndata: broken']
    for payload in invalid:
        first.write_bytes(payload)
        rc, out, err = invoke([binary, "replay", "--completion", first], native=True)
        if rc != 2 or out or not err:
            raise AssertionError((payload, rc, out[:100], err[:100]))
    source = "live Hermes oracle + 2 launcher checks" if check_launcher else "frozen Hermes oracle"
    print(f"{2 * len(streams)} completion comparisons ({source}), {len(invalid)} rejections passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        env = {"HOME": tmp, "HERMES_HOME": tmp, "PATH": "/nonexistent"}

        def invoke(command: list, *, native: bool) -> tuple:
            proc = subprocess.run(command, cwd=root, env=env, capture_output=True, timeout=15)
            return proc.returncode, proc.stdout, proc.stderr

        check_completion(Path(__file__).resolve().with_name("jojo-native"), root, root, env, invoke, None)
