"""Compare the compiled driver with installed starlette."""

import itertools
import subprocess
import sys

from starlette._utils import get_route_path


def main(driver: str) -> None:
    roots = ["", "/", "/api", "/api/", "/a", "a", "/caf\u00e9", "/\U0001f680"]
    paths = [root + suffix for root in roots for suffix in ("", "/", "/x", "v2", "//")]
    pairs = list(itertools.product(paths, roots))
    args = list(itertools.chain.from_iterable(pairs))
    expected = [get_route_path({"path": p, "root_path": r}) for p, r in pairs]
    actual = subprocess.check_output([driver, *args], text=True, timeout=10)
    if actual != "".join(value + "\n" for value in expected):
        raise SystemExit("starlette.get_route_path output mismatch")
    print(f"starlette: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
