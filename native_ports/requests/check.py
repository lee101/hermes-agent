"""Compare an already-built native driver against Requests."""

import subprocess
import sys

from requests.utils import requote_uri


def main(driver: str) -> None:
    cases = [
        "", "https://example.org/a b?q=雪🙂#part", "x%41%ZZ%20", "%", "%%",
        "%A", "%A%41", "%A!", "%_a", "%~@", "%3d", "%aB", "a\tb\nc",
        "a%7E" * 2048,
    ]
    cases.extend(chr(i) for i in range(1, 128))
    cases.extend(f"%{i:02x}" for i in range(256))
    cases.extend(f"%{i:02X}" for i in range(256))
    actual = subprocess.check_output([driver, *cases], timeout=10)
    expected = "".join(requote_uri(case) + "\n" for case in cases).encode()
    if actual != expected:
        raise AssertionError("requote_uri output differs from Requests")
    for unsupported in ("%雪x", "%Aé"):
        result = subprocess.run([driver, unsupported], capture_output=True, timeout=10)
        if result.returncode == 0 or b"non-ASCII percent escape" not in result.stderr:
            raise AssertionError("ambiguous escape must be rejected explicitly")
    print(f"requests: {len(cases)} cases passed, 2 unsupported cases rejected")


if __name__ == "__main__":
    main(sys.argv[1])
