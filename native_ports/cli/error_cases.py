"""Synthetic provider failure replays and the isolated Python Hermes oracle."""

REFERENCE = """
import json, sys
from agent.jojo_stream import native
native._kernel = lambda: None
from agent.chat_completion_helpers import _provider_stream_error_from_text

results = []
for reason, text in json.load(sys.stdin):
    exc = _provider_stream_error_from_text(text, reason)
    results.append(None if exc is None else {"status_code": exc.status_code, "body": exc.body})
json.dump(results, sys.stdout, allow_nan=False)
"""


def cases() -> list[tuple[str, list[bytes]]]:
    failed = b'event: error\ndata: {"code":429,"message":"busy"}\n\n'
    samples = [
        (reason, [failed])
        for reason in ("stop", "length", "content_filter", "tool_calls", "error ",
                       "ERROR", "error_finish", "Network_Error")
    ]
    samples.extend((reason, [empty]) for reason in ("error", "ERROR_FINISH", "network_error")
                   for empty in (b"", b"\t \r\n"))

    # Cut inside CRLF, the multibyte message, a JSON escape and a field name.
    frame = ('event: ERROR \r\n: HTTP_STATUS/503\r\ndata: {"message":"雪🚀",\r\n'
             'data: "code":"\\u0062usy"}\r\n\r\n').encode()
    cuts = [0, 2, frame.index(b"\r") + 1, frame.index("雪".encode()) + 1,
            frame.index("🚀".encode()) + 2, frame.index(b"\\u") + 3, len(frame)]
    samples.append(("error", [frame[a:b] for a, b in zip(cuts, cuts[1:])]))

    texts = [
        # Object fallback and normalization, including nested body preservation.
        "ordinary output", "{}", "  {\"message\":\"retry\"}  ",
        '{"原因":"x","error":"失败"}', '{"code":0.0,"message":"x"}',
        '{"code":true,"message":"x"}',
        'data: {"code":-0.0,"message":"x"}\n\nstatus: 503',
        '{"status_code":422,"status":400,"http_status":503,"error":{"code":429},"code":502}',
        '{"status_code":600,"status":"ok","http_status":"HTTP_STATUS/403","code":400}',
        '{"error":{"status_code":401,"status":402,"http_status":403,"code":404},"code":405}',
        '{"error":{"code":"HTTP_STATUS/502","message":"down"},"meta":[true,null,1,{"x":2}]}',
        '{"error":{},"request_id":"r1"}', '{"error":"fallback","type":"blocked","param":"p"}',
        '{"code":"","error_code":"Q","message":"","error_description":"retry","request_id":"r2"}',
        '{"status":400,"status":503}', '{"code":0,"message":"zero","status":599}',
        '{"code":"x404 502_ 413!","message":"large"}', '{"code":99}', '{"code":100}',
        r'{"mess\u0061ge":"quote \" slash \/ backslash \\ \n\r\t\b\f \u2603 \ud83d\ude80"}',
        # Malformed JSON and non-object top levels must not leak partial matches.
        '{"code":401', '{"status":404,}', '{"message":"x"}extra', '[{"code":503}]',
        r'{"message":"\q"}', '{"status":0404}', 'event: error\ndata: {broken',
        # First qualifying event wins, not the first payload or highest status.
        'data: {"message":"skip"}\n\ndata: {"error":"first"}\n\nstatus: 503',
        'status: 399\n\nstatus: 400\n\nstatus: 599',
        'event: ping\ndata: {"message":"oops","error_code":"busy"}\n\nstatus: 503',
        'data: {"status":200,"message":"note"}\n\nstatus: 502',
        'event: error\nstatus: 200\ndata: {"status":503,"message":"conflict"}',
        'event: error\nevent: ping\ndata: {"status":204}\n\nevent: error\nstatus: 404',
        'data: [DONE]\n\nevent: error\ndata: {"error":{"message":"later"}}',
        'data: {"error":""}\n\nstatus: 503', 'data: {"message":"only"}',
        # Comments precede fields; field precedence differs from JSON precedence.
        ': not a status\n: 429\n: 502\nstatus: 409\ndata: {"status":500}',
        ': ignored x401 503_ 502!\nstatus_code: 429',
        'status: 401\nstatus: 402\nstatus_code: 403\nhttp_status: 404',
        'http_status: 410\nstatus_code: 411\nstatus: bad',
        'event: error\n: 200\nstatus: 503\ndata: {"error":"failed"}',
        'event: error\rdata: {"message":"CR"}\r\rstatus: 404',
        'data: {"message":"split",\ndata: "status":429}\n\nstatus: 500',
    ]
    samples.extend(("error", [text.encode()]) for text in texts)
    return samples
