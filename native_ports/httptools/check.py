"""Compare native HTTP URL parser against installed httptools.parse_url."""
import subprocess
import sys

import httptools


def fmt(val) -> str:
    if val is None:
        return ""
    if isinstance(val, bytes):
        return val.decode("ascii")
    return str(val)


def main(driver: str) -> None:
    urls = [
        "http://example.com/",
        "https://example.com:8443/v1/chat/completions?stream=true#top",
        "https://user:pass@api.example.org/path/to/res?a=1&b=2",
        "http://127.0.0.1:8080/health",
        "http://[::1]:9000/v1/models?x=1",
        "http://[2001:db8::1]/test",
        "/v1/chat/completions",
        "/search?q=mojo+agent&page=2#results",
        "/only-path#frag",
        "http://localhost",
        "ws://127.0.0.1:8642/ws?token=abc",
        "https://openrouter.ai/api/v1/chat/completions",
        "",
        "http://bad host/",
        "http://example.com:99999/",
        "http://[::1/bad",
    ]
    expected = []
    for u in urls:
        try:
            p = httptools.parse_url(u.encode("ascii"))
            port = "None" if p.port is None else str(p.port)
            expected.append(f"{fmt(p.schema)}|{fmt(p.userinfo)}|{fmt(p.host)}|{port}|{fmt(p.path)}|{fmt(p.query)}|{fmt(p.fragment)}")
        except httptools.HttpParserInvalidURLError:
            expected.append("ERR")
    actual = subprocess.check_output([driver, *urls], text=True, timeout=10).splitlines()
    if actual != expected:
        for idx, (a, e) in enumerate(zip(actual, expected)):
            if a != e:
                raise SystemExit(f"httptools mismatch for {urls[idx]!r}: {a!r} != {e!r}")
        raise SystemExit("httptools count mismatch")
    print(f"httptools: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
