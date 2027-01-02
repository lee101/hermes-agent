"""Compare both escaping modes with the installed Pygments."""

from itertools import product
import subprocess
import sys

from pygments.util import html_escape


def main(driver: str) -> None:
    cases = ["", "abc", "&amp;", "a\r\nb", "🥝<日>e\u0301", ">&" * 4096]
    cases.extend("".join(row) for row in product("""<>&'"aé""", repeat=3))
    expected = "".join(
        html_escape(s, quote=quote) + "\n" for s in cases for quote in (True, False)
    )
    actual = subprocess.check_output([driver, *cases], timeout=10)
    if actual != expected.encode():
        raise SystemExit("Pygments escape mismatch")
    print(f"pygments: {len(cases) * 2} cases passed")


if __name__ == "__main__":
    main(sys.argv[1])
