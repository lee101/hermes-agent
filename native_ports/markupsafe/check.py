"""Compare the prebuilt driver byte-for-byte with MarkupSafe."""

from itertools import product
import subprocess
import sys

from markupsafe._native import _escape_inner


def main(driver: str) -> None:
    cases = ["", "plain", "&amp;", "a\r\nb", "🥝<日>e\u0301", ">&" * 4096]
    cases.extend("".join(row) for row in product("""<>&'"aé""", repeat=3))
    expected = "".join(_escape_inner(s) + "\n" for s in cases).encode()
    actual = subprocess.check_output([driver, *cases], timeout=10)
    if actual != expected:
        raise SystemExit("MarkupSafe escape output mismatch")
    print(f"markupsafe: {len(cases)} cases passed")


if __name__ == "__main__":
    main(sys.argv[1])
