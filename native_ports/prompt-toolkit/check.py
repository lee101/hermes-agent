"""Compare explicit terminal names, without reading TERM."""

import subprocess
import sys
from itertools import product

from prompt_toolkit.utils import is_dumb_terminal


def main(driver: str) -> None:
    cases = ["", "dumb ", " unknown", "xterm", "dumb\n", "dümb", "unKnown", "UNKNOWN"]
    for word in ("dumb", "unknown"):
        cases.extend("".join(x) for x in product(*zip(word, word.upper())))
    actual = subprocess.check_output([driver, *cases], timeout=10)
    expected = "".join(f"{is_dumb_terminal(case)}\n" for case in cases).encode()
    if actual != expected:
        raise AssertionError("native output differs from prompt_toolkit")
    print(f"prompt-toolkit: {len(cases)} cases passed")


if __name__ == "__main__":
    main(sys.argv[1])
