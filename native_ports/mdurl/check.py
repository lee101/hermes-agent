"""Compare native default encoding with installed mdurl."""

import itertools
import subprocess
import sys

from mdurl import encode


def main(driver: str) -> None:
    values = ["", "%", "%a", "%0g", "%%fF", "%2F%ff", "a b", "https://x/?q=a+b#frag",
              "caf\u00e9", "\u4e2d\u6587/\U0001f600", "\u0301" * 512]
    values.extend(chr(i) for i in range(1, 128))
    values.extend("%" + a + b for a, b in itertools.product("0aA9fFgG@% /", repeat=2))
    expected = "".join(encode(value) + "\n" for value in values)
    actual = subprocess.check_output([driver, *values], text=True, timeout=10)
    if actual != expected:
        raise SystemExit("mdurl.encode output mismatch")
    print(f"mdurl: {len(values)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
