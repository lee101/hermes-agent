"""Offline HTTP replay: Python h11 framing, Hermes decisions, locked native runs."""
import json
import subprocess
import sys

import h11


def decode(parts):
    conn = h11.Connection(h11.CLIENT)
    conn.send(h11.Request(method="POST", target="/", headers=[("Host", "example.invalid")]))
    conn.send(h11.EndOfMessage())
    body = bytearray()
    head = None
    for part in parts:
        conn.receive_data(part)
        while True:
            event = conn.next_event()
            if event is h11.NEED_DATA:
                break
            if isinstance(event, h11.Response):
                head = event
            elif isinstance(event, h11.Data):
                body.extend(event.data)
            elif isinstance(event, h11.EndOfMessage):
                if head is None or conn.trailing_data[0]:
                    raise AssertionError("bad reference fixture")
                headers = b"".join(k + b": " + v + b"\r\n" for k, v in head.headers)
                return head.status_code, headers, bytes(body)
            else:
                raise AssertionError(event)
    raise AssertionError("incomplete reference response")


def check_http(binary, home, env, invoke, check_launcher, event_ref, retry_ref):
    root = home / "captures"
    raw = root / "raw"
    headers = root / "split-headers"
    body = root / "split-body"
    fixture = binary.with_name("provider.http").read_bytes()
    prefix = b"HTTP/1.1 429 Too Many Requests\r\nRetry-After: 37\r\n"
    chunked = b"Transfer-Encoding: Chunked\r\n\r\n"
    payload = 'status: 429\r\ndata: {"error":{"message":"雪","retry_after":7}}\r\n\r\n'.encode()
    cut = payload.index("雪".encode()) + 1
    chunks = (payload[:cut], payload[cut:])
    wire = b"".join(b"%X\r\n" % len(c) + c + b"\r\n" for c in chunks) + b"0\r\n\r\n"
    transfer = prefix + chunked + wire
    ok = b"HTTP/1.1 200 OK\r\nRetry-After-Ms: 1500\r\nContent-Encoding: identity\r\n"
    cases = [
        [fixture],
        [fixture[:10], fixture[10:32], fixture[32:]],
        [transfer[:7], transfer[7:transfer.index(b"\r\n\r\n") + 3],
         transfer[transfer.index(b"\r\n\r\n") + 3:-1], transfer[-1:]],
        [ok + chunked + wire],
        [b"HTTP/1.1 429 Busy\r\n" + chunked + wire],
    ]
    parsed = [decode(parts) for parts in cases]
    if parsed[0][2] != binary.with_name("provider.sse").read_bytes():
        raise AssertionError("fixture differs from split capture")

    def oracle(source, inputs):
        run = subprocess.run([sys.executable, "-I", "-c", source], cwd=home, env=env,
                             text=True, input=json.dumps(inputs), capture_output=True,
                             timeout=30, check=True)
        return json.loads(run.stdout)

    events = oracle(event_ref, [data.decode() for _, _, data in parsed])
    delays = oracle(retry_ref, [(h.decode(), data.decode()) for _, h, data in parsed])
    if delays[0] != {"status_code": 429, "wait_seconds": 37}:
        raise AssertionError(delays[0])

    def matched(args, expected):
        result = invoke([binary, *args], native=True)
        if result[0] or result[2] or json.loads(result[1]) != expected:
            raise AssertionError((args, expected, result))
        return result

    finish = ["--finish-reason", "error"]
    retry = ["replay", "--http", *finish, "--retry"]
    for i, (parts, (code, fields, data)) in enumerate(zip(cases, parsed, strict=True)):
        paths = [root / f"part-{j}" for j in range(len(parts))]
        for path, part in zip(paths, parts):
            path.write_bytes(part)
        headers.write_bytes(fields)
        body.write_bytes(data)
        matched(["replay", "--http", *paths], {"http_status": code, "events": events[i]})
        matched(["replay", body], events[i])
        split = matched(["replay", *finish, "--retry-headers", headers, body], delays[i])
        result = matched([*retry, *paths], delays[i])
        if result != split:
            raise AssertionError("raw/split output differs")
        if i == 0:
            check_launcher([*retry, *paths], env, result)
            matched(["replay", "--http", "--finish-reason", "stop", *paths], None)
            if invoke([binary, "replay", "--http", *finish, *paths], native=True) != invoke(
                    [binary, "replay", *finish, body], native=True):
                raise AssertionError("raw/split error differs")

    # Transport-only 429 is a local policy; never silently override a conflict.
    raw.write_bytes(prefix + b"Content-Length: 0\r\n\r\n")
    matched([*retry, raw], delays[0])
    invalid = [
        b"", fixture[:50], fixture[:-1], fixture + b"x", fixture.replace(b"429", b"42x", 1),
        fixture.replace(b"1.1", b"2.0", 1), fixture.replace(b"429", b"204", 1),
        fixture.replace(b"\r\n", b"\n"), prefix + b"\r\n",
        prefix + b"Content-Length: -1\r\n\r\n", prefix + b"Content-Length: 0,0\r\n\r\n",
        prefix + b"Content-Length: " + b"9" * 30 + b"\r\n\r\n",
        prefix + b"Content-Length: 0\r\ncontent-length: 0\r\n\r\n",
        prefix + b"Content-Length: 1\r\n\r\n\xff",
        prefix + b"Content-Length: 0\r\n" + chunked + wire,
        prefix + b"Retry-After: 12\r\n" + chunked + wire,
        prefix + b" Bad: x\r\n" + chunked + wire,
        prefix + b"X: " + b"x" * 65536 + b"\r\n" + chunked + wire,
        transfer[:-1], transfer[:-5], transfer + b"x", transfer[:-2] + b"X: 1\r\n\r\n",
        prefix + chunked + b"1\r\nxXX0\r\n\r\n", prefix + chunked + b"1\r\n",
        prefix + chunked + b"g\r\nx\r\n0\r\n\r\n", prefix + chunked + b"0;x\r\n\r\n",
    ]
    for malformed in invalid:
        raw.write_bytes(malformed)
        rc, out, err = invoke([binary, "replay", "--http", raw], native=True)
        if rc != 2 or out or not err:
            raise AssertionError((malformed[:100], rc, out, err))
    for name, value in [(b"Content", b"gzip"), (b"Content", b"br"), (b"Transfer", b"gzip"),
                        (b"Transfer", b"gzip, chunked"), (b"Transfer", b",chunked")]:
        field = name + b"-Encoding"
        framing = chunked if name == b"Content" else b"\r\n"
        raw.write_bytes(prefix + field + b": " + value + b"\r\n" + framing + wire)
        rc, out, err = invoke([binary, *retry, raw], native=True)
        if rc != 2 or out or b"unsupported " + field not in err:
            raise AssertionError((field, value, rc, out, err))
    for conflict in (fixture.replace(b"429", b"503", 1), fixture.replace(b"/429", b"/503")):
        raw.write_bytes(conflict)
        rc, out, err = invoke([binary, *retry, raw], native=True)
        if rc != 2 or out or not err:
            raise AssertionError((rc, out, err))
    print(f"{len(cases)} h11/Hermes and split comparisons, launcher, transport-only 429, "
          f"{len(invalid)} framing, 5 encoding and 2 conflict rejections passed")
