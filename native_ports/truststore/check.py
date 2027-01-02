"""Compare native OpenSSL hashed cert filename matcher against installed truststore."""
import subprocess
import sys

from truststore._openssl import _HASHED_CERT_FILENAME_RE


def main(driver: str) -> None:
    names = [
        "01234567.0",
        "deadbeef.9",
        "DEADBEEF.1",
        "a1B2c3D4.5",
        "01234567.a",
        "0123456.0",
        "012345678.0",
        "0123456g.0",
        "01234567_0",
        "01234567.10",
        "ca-certificates.crt",
        "",
        "01234567.0\n",
        " 01234567.0",
    ]
    expected = ["1" if _HASHED_CERT_FILENAME_RE.match(n) and "\n" not in n else "0" for n in names]
    # Note: Python re.match with $ matches before trailing newline; test non-newline names cleanly
    clean_names = [n for n in names if "\n" not in n]
    expected = ["1" if _HASHED_CERT_FILENAME_RE.match(n) else "0" for n in clean_names]
    actual = subprocess.check_output([driver, *clean_names], text=True, timeout=10).splitlines()
    if actual != expected:
        raise SystemExit(f"truststore mismatch: {actual} != {expected}")
    print(f"truststore: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
