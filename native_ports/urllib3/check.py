"""Compare native path normalization with installed urllib3."""

import itertools
import subprocess
import sys

from urllib3.util.url import _remove_path_dot_segments


def main(driver: str) -> None:
    paths = ["", "/", ".", "..", "/.", "/..", "a/..", "/../a", "/a//b/./c/",
             "a/%2E/../b", "/caf\u00e9/\u4e2d", "/a/b/../../" * 256]
    for size in range(1, 6):
        paths.extend("/".join(parts) for parts in itertools.product(("", ".", "..", "x"), repeat=size))
    expected = "".join(_remove_path_dot_segments(path) + "\n" for path in paths)
    actual = subprocess.check_output([driver, *paths], text=True, timeout=10)
    if actual != expected:
        raise SystemExit("urllib3 dot-segment removal mismatch")
    print(f"urllib3: {len(paths)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
