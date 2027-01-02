"""Byte parity for the unauthenticated, single-message streaming request."""
import json
import subprocess
import sys

import h11
import httpx


SDK_REFERENCE = r"""
import json, sys
from types import SimpleNamespace

def offline(event, args):
    if event.startswith("socket."):
        raise RuntimeError("unexpected socket operation")

sys.addaudithook(offline)
import httpx, openai
from agent.request_compat import apply_stream_policy
from agent.sdk_transform_bypass import bypass_chat_sdk_request_transform

results = []
def capture(request):
    if "authorization" in request.headers:
        raise AssertionError("unexpected authorization")
    names = ("host", "accept", "content-type", "content-length")
    results.append([request.url.raw_path.decode(), {k: request.headers[k] for k in names},
                    request.content.decode()])
    return httpx.Response(200, headers={"content-type": "text/event-stream"},
                          content=b"data: [DONE]\n\n")

for base, model, message in json.load(sys.stdin):
    with openai.OpenAI(base_url=base, api_key="", _enforce_credentials=False, max_retries=0,
                       http_client=httpx.Client(transport=httpx.MockTransport(capture),
                                                trust_env=False)) as client:
        kwargs = dict(model=model, messages=[dict(role="user", content=message)], stream=True,
                      extra_headers={"Authorization": openai.Omit()})
        apply_stream_policy(kwargs, SimpleNamespace(provider="custom", model=model, base_url=base))
        client.chat.completions.create(**bypass_chat_sdk_request_transform(kwargs, client)).close()
json.dump(results, sys.stdout)
"""


def reference(host, port, path, model, message):
    authority = f"[{host}]" if ":" in host else host
    url = f"https://{authority}:{port}{path}"
    req = httpx.Request(
        "POST", url, headers={"Accept": "application/json", "Content-Type": "application/json"},
        json={"messages": [{"role": "user", "content": message}], "model": model,
              "stream": True, "stream_options": {"include_usage": True}},
    )
    client = h11.Connection(h11.CLIENT)
    wire = b"".join(client.send(event) for event in (
        h11.Request(method=req.method, target=req.url.raw_path, headers=req.headers.raw),
        h11.Data(data=req.content), h11.EndOfMessage(),
    ))
    return req, wire, [url.removesuffix("chat/completions"), model, message]


def check_request(binary, home, env, invoke, check_launcher):
    path = "/v1/chat/completions"
    sample = ("chat.invalid", "443", path, "offline", "hello")
    cases = [
        sample,
        ("CHAT.invalid", "8443", "/old/../v1/./chat/completions", "org/test:1", "雪\n😊"),
        ("2001:db8::1", "443", path, "offline", 'quote " backslash \\'),
        ("2001:DB8::A", "443", path, "offline", "preserve IPv6 spelling"),
        ("2001:db8::a", "8080", path, "v2", "X: one\r\nInjected: two\r\n\r\n"),
        ("a-b.c.invalid", "65535", "/../chat/completions", "model_v1.2", "café"),
        ("a.invalid", "1", "/~user/v1/chat/completions", "a", "".join(map(chr, range(1, 32)))),
        ("chat.invalid", "443", path, "x" * 128, "雪" * 21845 + "a"),
    ]
    refs = [reference(*case) for case in cases]
    sdk = subprocess.run([sys.executable, "-I", "-B", "-c", SDK_REFERENCE], cwd=home, env=env,
                         input=json.dumps([ref[2] for ref in refs]), text=True, capture_output=True,
                         check=True, timeout=30)
    for i, (case, (req, expected, _), captured) in enumerate(
            zip(cases, refs, json.loads(sdk.stdout), strict=True)):
        if captured != [req.url.raw_path.decode(), dict(req.headers), req.content.decode()]:
            raise AssertionError(("Hermes SDK profile differs", i))
        args = ["request", *case]
        actual = invoke([binary, *args], native=True)
        rc, wire, err = actual
        if rc or err or wire != expected:
            raise AssertionError(("HTTPX/h11 mismatch", i, rc, err[:100], wire[:180], expected[:180]))
        head, body = wire.split(b"\r\n\r\n", 1)
        lengths = [v for v in head.split(b"\r\n") if v.lower().startswith(b"content-length:")]
        if lengths != [f"Content-Length: {len(body)}".encode()] or body != req.content:
            raise AssertionError(("body framing", i))
        if i == 0:
            check_launcher(args, env, actual)

    invalid = [sample[:-1], (*sample, "extra")]
    for index, values in enumerate([
        ["", "real.example", "user@chat.invalid", "a..invalid", "-bad.invalid", "x-.invalid",
         "x" * 64 + ".invalid", "雪.invalid", "a\r\nX:y.invalid", "[2001:db8::1]",
         "2001:db8:::1", "::1", "chat.invalid:443"],
        ["", "0", "0443", "-1", "65536", "9" * 100, "443\r\n"],
        ["", "chat/completions", "//chat/completions", "/other", path + "?x=1", path + "#id",
         "/%0d/chat/completions", "/a b/chat/completions", "/a\r\n/chat/completions",
         "/a\\b/chat/completions", "/雪/chat/completions", "/" + "x" * 2048 + path],
        ["", "a\r\n", 'model"', "x" * 129], ["", "x" * 65537, b"\xff", b"a\xf0\x9f"],
    ]):
        invalid.extend((*sample[:index], value, *sample[index + 1:]) for value in values)
    for i, bad in enumerate(invalid):
        rc, out, err = invoke([binary, "request", *bad], native=True)
        if rc != 2 or out or not err:
            raise AssertionError(("invalid request", i, rc, out[:100], err[:100]))
    print(f"{len(cases)} HTTPX/h11 wire and Hermes SDK comparisons, launcher and "
          f"{len(invalid)} request rejections passed")
