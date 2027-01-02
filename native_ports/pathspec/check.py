"""Compare the compiled driver with installed pathspec."""

import itertools
import subprocess
import sys

from pathspec.util import normalize_file


def main(driver: str) -> None:
    args = ["", "./", "//", "/a/..", "/../a", "a/.", "a/./", "/a/b/../../" * 256,
            "./caf\u00e9/\U0001f680", "/%2e/../b", ".\\a\\b", "./././a", "x.txt"]
    for size in range(1, 6):
        for parts in itertools.product(("", ".", "..", "x"), repeat=size):
            args.append("/".join(parts))
    expected = [normalize_file(path) for path in args]
    actual = subprocess.check_output([driver, *args], text=True, timeout=10)
    if actual != "".join(value + "\n" for value in expected):
        raise SystemExit("pathspec.normalize_file output mismatch")
    print(f"pathspec: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
