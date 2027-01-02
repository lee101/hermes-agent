"""Exercise the initial request and its pre-delta compatibility retry offline."""
import json
import subprocess
import sys


REFERENCE = r"""
import json, sys
from types import SimpleNamespace

def offline(event, args):
    if event.startswith("socket."):
        raise RuntimeError(event)

sys.addaudithook(offline)
import h11, httpx, openai
from agent import models_dev
from agent.chat_completion_helpers import _rejects_stream_options
from agent.reasoning_carriers import chat_wire_messages
from agent.request_compat import apply_stream_policy
from agent.sdk_transform_bypass import bypass_chat_sdk_request_transform
from agent.transports.chat_completions import ChatCompletionsTransport

base = "https://chat.invalid/v1/"
results = []

def capture(req):
    if "authorization" in req.headers:
        raise AssertionError("unexpected credentials")
    keep = (b"host", b"accept", b"content-type", b"content-length")
    headers = [(k, v) for k, v in req.headers.raw if k.lower() in keep]
    conn = h11.Connection(h11.CLIENT)
    wire = b"".join(conn.send(event) for event in (
        h11.Request(method=req.method, target=req.url.raw_path, headers=headers),
        h11.Data(data=req.content), h11.EndOfMessage()))
    attempts.append(wire.decode())
    if len(attempts) == 1:
        return httpx.Response(status, json={"error": {"message": reason}})
    return httpx.Response(200, headers={"content-type": "text/event-stream"},
                          content=b"data: [DONE]\n\n")

with openai.OpenAI(base_url=base, api_key="", _enforce_credentials=False, max_retries=0,
                   http_client=httpx.Client(transport=httpx.MockTransport(capture),
                                            trust_env=False)) as client:
    for status, reason, model, history, overrides in json.load(sys.stdin):
        # Replace only the config source, not model selection or stream policy.
        if overrides is not None:
            models_dev._load_model_overrides = lambda **kwargs: overrides
        attempts = []
        agent = SimpleNamespace(provider="custom", model=model, base_url=base)
        profile, messages = chat_wire_messages(agent, history)
        kwargs = ChatCompletionsTransport().build_kwargs(
            agent.model, messages, provider_name=agent.provider, base_url=base, provider_profile=profile)
        for _ in range(2):
            request = dict(kwargs, stream=True, extra_headers={"Authorization": openai.Omit()})
            apply_stream_policy(request, agent)
            try:
                client.chat.completions.create(**bypass_chat_sdk_request_transform(request, client)).close()
                break
            except openai.APIStatusError as exc:
                if not _rejects_stream_options(exc):
                    break
                agent._stream_options_unsupported = True
        results.append(attempts)
json.dump(results, sys.stdout)
"""


def check_rejection(binary, home, logs, env, invoke, check_launcher):
    cases = [
        (422, "Unknown field: stream_options", "x"),
        (400, "STREAM_OPTIONS not supported", '雪\n"hi"'),
        (422, "extra field stream_options", "x"),
        (400, "Unrecognized stream_options", "x"),
        (400, "unexpected stream_options", "x"),
        (400, "Unknown field: temperature", "x"),
        (422, "stream_options invalid", "x"),
        (400, "stream not supported", "x"),
        (429, "unknown stream_options", "x"),
    ]
    pair = [("system", "s"), ("user", "x")]
    histories = [
        ("offline", pair),
        ("gpt-5", pair),
        ("org/Codex-mini", [*pair, ("assistant", '雪\n"hi"'), ("user", "next 😊")]),
        ("offline", [("developer", "rules"), ("user", "x"), ("assistant", "a"), ("user", "y")]),
        ("gpt-5", [("user", "first"), ("system", "later"), ("user", "last")]),
        ("offline", [("user", "x")]),
        ("offline", [("user", "a"), ("assistant", "b")] * 31 + [("user", "c"), ("user", "d")]),
        ("offline", [("system", "雪"), ("user", "x" * 65533)]),
    ]
    inputs = [(status, reason, "offline", [dict(role="user", content=text)], None)
              for status, reason, text in cases]
    for model, history in histories:
        inputs.append((422, cases[0][1], model, [dict(role=r, content=t) for r, t in history], None))
    policy_start = len(inputs)
    disabled = {"stream_usage": False}
    enabled = {"stream_usage": True}
    policies = [
        (history, {"custom": {"offline": declaration}}, include)
        for history in ([("user", "x")], pair)
        for declaration, include in ((disabled, False), (enabled, True), ({}, True))
    ]
    policies.extend([
        (pair, {"custom": {"OFFLINE": disabled}}, False),
        (pair, {"custom": {"OFFLINE": disabled, "offline": enabled}}, True),
        (pair, {"custom": {"_default": disabled, "other": disabled}}, True),
        (pair, {"other": {"offline": disabled}}, True),
        (pair, {"custom": {"offline": {"stream_usage": "false"}}}, True),
        (pair, {"custom": {"offline": {**enabled, "unsupported_params": ["stream_options"]}}}, False),
        (pair, {"custom": {"offline": {"unsupported_params": ["stream_options", 1]}}}, True),
    ])
    for history, overrides, _ in policies:
        inputs.append((422, cases[0][1], "offline",
                       [dict(role=r, content=t) for r, t in history], overrides))
    ref = subprocess.run([sys.executable, "-I", "-B", "-c", REFERENCE], input=json.dumps(inputs),
                         text=True, cwd=home, env=env, capture_output=True, timeout=30, check=True)
    captures = json.loads(ref.stdout)
    path = logs / "rejection.http"
    base = ["request", "chat.invalid", "443", "/v1/chat/completions", "offline"]

    def matched(args, expected):
        actual = invoke([binary, *args], native=True)
        if actual != (0, expected.encode(), b""):
            raise AssertionError((args, expected, actual))
        return actual

    def rejected(args):
        rc, out, err = invoke([binary, *args], native=True)
        if rc != 2 or out or not err:
            raise AssertionError((args, rc, out, err))

    def framed(status, body):
        return b"HTTP/1.1 %d Error\r\nContent-Length: %d\r\n\r\n" % (status, len(body)) + body

    fixture = binary.with_name("rejected.http").read_bytes()
    for i, ((status, reason, text), attempts) in enumerate(zip(cases, captures[:len(cases)], strict=True)):
        body = json.dumps({"error": {"message": reason}}, separators=(",", ":")).encode()
        if i == 0 and not fixture.endswith(b"\r\n\r\n" + body):
            raise AssertionError("fixture drift")
        path.write_bytes(fixture if i == 0 else framed(status, body))
        args = [*base, text, "--after-rejection", path]
        if i < 5:
            first, second = attempts
            if i < 2:
                matched([*base, text], first)
            result = matched(args, second)
            if i == 0:
                check_launcher(args, env, result)
        else:
            if len(attempts) != 1:
                raise AssertionError("unexpected SDK retry")
            rejected(args)

    args = [*base, "x", "--after-rejection", path]
    for bad in (b"", fixture[:-1], fixture + b"x", b"x" * 1048577,
                framed(422, b'{"error":{"message":"unknown stream_options"}'),
                framed(400, b'{"error":{"message":true}}'),
                framed(422, b'{"error":{"other":"unknown stream_options"}}')):
        path.write_bytes(bad)
        rejected(args)
    path.write_bytes(fixture)
    for bad_args in (args[:-1], [*args, path], [*args[:-2], "--other", path], [*args[:-1], home]):
        rejected(bad_args)
    print("2 initial and 5 retry wire matches, launcher, 4 non-retries and 11 malformed cases passed")

    prefix = ["request", "--messages", *base[1:-1]]
    for i, ((model, history), (first, second)) in enumerate(
            zip(histories, captures[len(cases):policy_start], strict=True)):
        args = [*prefix, model, *(field for pair in history for field in pair)]
        result = matched(args, first)
        matched([*args, "--after-rejection", path], second)
        if i == 0:
            check_launcher(args, env, result)
    bad_histories = [
        [], ["user"], ["user", "x", "assistant"], ["tool", "x"], ["USER", "x"],
        ["user", "x", "assistant", ""], ["user", "x", "assistant", b"\xff"],
        ["user", "x"] * 65, ["system", "雪", "user", "x" * 65534],
        ["user", "x", "--after-rejection"], ["user", "x", "--other", path],
    ]
    for fields in bad_histories:
        rejected([*prefix, "offline", *fields])
    print(f"{len(histories)} history pairs (initial and retry), launcher and "
          f"{len(bad_histories)} invalid histories passed")

    config = logs / "overrides.json"
    for i, ((history, overrides, include), (first, second)) in enumerate(
            zip(policies, captures[policy_start:], strict=True)):
        if ("stream_options" in first) != include or "stream_options" in second:
            raise AssertionError(("unexpected Hermes policy", overrides))
        config.write_text(json.dumps(overrides))
        if len(history) == 1:
            args = ["request", "--model-overrides", config, *base[1:], history[0][1]]
        else:
            args = ["request", "--messages", "--model-overrides", config, *base[1:],
                    *(value for entry in history for value in entry)]
        result = matched(args, first)
        matched([*args, "--after-rejection", path], second)
        if i == 0:
            check_launcher(args, env, result)
    for bad in (b"", b"{", b"[]", b"\xff", b" " * 65537, b'{"custom":null}',
                b'{"custom":{"offline":false}}', b'{"model_overrides":{}}'):
        config.write_bytes(bad)
        rejected(["request", "--model-overrides", config, *base[1:], "x"])
    config.write_text("{}")
    for bad in ([home], [logs / "missing"], [config, "--model-overrides", config], []):
        rejected(["request", "--model-overrides", *bad, *base[1:], "x"])
    print(f"{len(policies)} stream-policy pairs (initial and retry), launcher and "
          "12 invalid overrides passed")
