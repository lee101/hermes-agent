"""Compare the native forced-color renderer to installed termcolor."""

import subprocess
import sys

from termcolor.termcolor import COLORS, colored


def main(driver: str) -> None:
    texts = ["", "Hello", "雪🙂", "\x1b[0m", "a\nb\rc", "x" * 1024]
    cases = [(color, text) for color in COLORS for text in texts]
    args = [item for pair in cases for item in pair]
    actual = subprocess.check_output([driver, *args], timeout=10)
    expected = "".join(colored(text, color, force_color=True) + "\n" for color, text in cases)
    if actual != expected.encode():
        raise AssertionError("native output differs from termcolor")
    for name in ("", "RED", "on_green"):
        result = subprocess.run([driver, name, "text"], capture_output=True, timeout=10)
        if result.returncode == 0 or b"unknown foreground color" not in result.stderr:
            raise AssertionError("unknown colors must fail")
    print(f"termcolor: {len(cases)} cases passed, 3 unknown colors rejected")


if __name__ == "__main__":
    main(sys.argv[1])
