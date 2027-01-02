"""Compare a retryable streamed 429 with Hermes, without sleeping or sending."""
import json
import subprocess
import sys


REFERENCE = """
import json, sys
from types import SimpleNamespace
from unittest.mock import Mock
from httpx import Headers
from agent.jojo_stream import native
native._kernel = lambda: None
from agent.chat_completion_helpers import _provider_stream_error_from_text
from agent.turn_recovery import compute_error_backoff
from agent.retry_utils import provider_retry_after_seconds

answers = []
for header, text in json.load(sys.stdin):
    headers = Headers([line.split(':', 1) for line in header.splitlines() if line])
    exc = _provider_stream_error_from_text(text, 'error', response=SimpleNamespace(headers=headers))
    if exc.status_code != 429:
        raise RuntimeError('fixture did not trigger rate limit')
    if provider_retry_after_seconds(exc) is None:
        answers.append(None)  # adaptive delay is deliberately outside native scope
        continue
    delay = compute_error_backoff(Mock(), exc, retry_count=1, max_retries=3,
        is_rate_limited=True, is_zai_coding_overload=False,
        base_url='https://example.invalid', model='offline')
    answers.append(dict(status_code=exc.status_code, wait_seconds=delay))
json.dump(answers, sys.stdout)
"""


def check_retry(binary, home, env, invoke, check_launcher):
    headers = home / "captures" / "headers"
    capture = home / "captures" / "rate-limit"
    example = binary.with_name("provider.sse").read_text()
    nested = 'status: 429\ndata: {"error":{"retry_after":"7"},"retry_after":42}'
    cases = [(binary.with_name("provider.headers").read_text(), example)]
    for millis in ("20", "1500", "0", "-1", "bad", "NaN", "inf", "1e4"):
        cases.append((f"Retry-After: 31\r\nrEtRy-AfTeR-Ms: {millis}\r\n", nested))
    for seconds in ("0", "-1", "0.125", "600", "9999", "oops", "12oops", "nan", "inf"):
        cases.append((f"RETRY-AFTER:\t{seconds}", nested))
    cases.extend([
        ("", nested), ("", nested.replace('"7"', '0')),
        ("Retry-After: 0", example), ("", example),
        ("", 'status: 429\ndata: {"message":"lost","retry_after":123}'),
    ])
    ref = subprocess.run([sys.executable, "-I", "-c", REFERENCE], input=json.dumps(cases),
                         cwd=home, env=env, text=True, capture_output=True, timeout=30, check=True)
    args = ["replay", "--finish-reason", "error", "--retry-headers", headers, capture]
    for index, ((header, text), expected) in enumerate(zip(cases, json.loads(ref.stdout), strict=True)):
        headers.write_text(header)
        capture.write_text(text)
        actual = invoke([binary, *args], native=True)
        rc, out, err = actual
        if expected is None:
            if rc != 2 or out or b"adaptive backoff" not in err:
                raise AssertionError((index, actual))
        elif rc or err or json.loads(out) != expected:
            raise AssertionError((index, expected, actual))
        if index == 0:
            check_launcher(args, env, actual)
    for bad in ("broken", "Retry-After: 1\nretry-after: 2", "Retry-After: 2\x00",
                "X-Test: é\nRetry-After: 2", "X:" + "a" * 65535,
                "Retry-After: Thu, 31 Dec 2037 01:00:00 GMT"):
        headers.write_text(bad)
        capture.write_text(example)
        rc, out, err = invoke([binary, *args], native=True)
        if rc != 2 or out or not err:
            raise AssertionError(("invalid headers", rc, out, err))
    print(f"{len(cases)} Hermes cooldown cases, launcher and 6 header rejections passed")
