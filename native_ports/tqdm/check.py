"""Check the string branch of tqdm's _is_ascii."""

import subprocess
import sys

from tqdm.utils import _is_ascii


def main(driver: str) -> None:
    cases = ["", "abc", "éÿ", "e\u0301", "🙂", "ø" * 2048 + "雪"]
    cases.extend(chr(i) for i in range(1, 513))
    actual = subprocess.check_output([driver, *cases], timeout=10)
    expected = "".join(f"{_is_ascii(case)}\n" for case in cases).encode()
    if actual != expected:
        raise AssertionError("native output differs from tqdm")
    print(f"tqdm: {len(cases)} cases passed")


if __name__ == "__main__":
    main(sys.argv[1])
