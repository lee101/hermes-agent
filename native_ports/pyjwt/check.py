"""Compare native base64url encode/decode against installed PyJWT."""
import subprocess
import sys

from jwt.utils import base64url_decode, base64url_encode


def main(driver: str) -> None:
    payloads = [
        b"", b"a", b"ab", b"abc", b"abcd",
        b'{"alg":"HS256","typ":"JWT"}',
        b'{"sub":"1234567890","name":"Jojo","iat":1700000000}',
        bytes(range(256)),
        b"\xff\xfe\xfd\xfc\xfb",
    ]
    args = []
    expected = []
    for p in payloads:
        enc = base64url_encode(p).decode("ascii")
        args.extend(["enc", p.hex()])
        expected.append(enc)
        args.extend(["dec", enc])
        expected.append("OK:" + base64url_decode(enc).hex())
    actual = subprocess.check_output([driver, *args], text=True, timeout=10).splitlines()
    if actual != expected:
        for idx, (a, e) in enumerate(zip(actual, expected)):
            if a != e:
                raise SystemExit(f"pyjwt mismatch at {idx}: {a!r} != {e!r}")
        raise SystemExit("pyjwt count mismatch")
    print(f"pyjwt: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
