"""Compare native CDP JSON-RPC frame serializer against installed cdp_use."""
import asyncio
import json
import subprocess
import sys

from cdp_use.client import CDPClient


class _FakeWS:
    def __init__(self) -> None:
        self.sent: list[str] = []

    async def send(self, payload: str) -> None:
        self.sent.append(payload)


def capture_py(cases: list[tuple[str, dict, str | None]]) -> list[str]:
    client = CDPClient("ws://127.0.0.1:9222/devtools/browser")
    ws = _FakeWS()
    client.ws = ws

    async def run() -> None:
        for method, params, sid in cases:
            task = asyncio.create_task(client.send_raw(method, params, session_id=sid))
            await asyncio.sleep(0)
            fut = client.pending_requests.pop(client.msg_id, None)
            if fut and not fut.done():
                fut.set_result({})
            await task

    asyncio.run(run())
    return [json.dumps(json.loads(s), separators=(",", ":")) for s in ws.sent]


def main(driver: str) -> None:
    cases = [
        ("Page.navigate", {"url": "https://example.invalid"}, None),
        ("Runtime.evaluate", {"expression": "1+1"}, "sess-42"),
        ("Target.getTargets", {}, None),
        ("DOM.getDocument", {"depth": 2}, "s/1"),
    ]
    expected = capture_py(cases)
    args = []
    for idx, (method, params, sid) in enumerate(cases, start=1):
        args.extend([str(idx), method, json.dumps(params, separators=(",", ":")), sid or ""])
    actual = subprocess.check_output([driver, *args], text=True, timeout=10).splitlines()
    if actual != expected:
        raise SystemExit(f"cdp-use mismatch: {actual} != {expected}")
    print(f"cdp-use: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
