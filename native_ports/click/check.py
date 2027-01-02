"""Compare the compiled CLI to the installed Click implementation."""

import subprocess
import sys

from click._compat import strip_ansi


def main(driver: str) -> None:
    cases = [
        "", "plain", "\x1b", "\x1b[", "\x1b[123", "\x1b[1 9m", "\x1b[3\x1b[0m",
        "\x1b[31mred\x1b[0m", "雪\x1b[?25l🙂", "\x1b]0;title\a", "\x9b31m",
        "\x1b[31m" * 1024, "\x1b[" + "?" * 4096, "a\nb\r\x1b[2K",
    ]
    for prefix in ("", "0?", " /", "0? /"):
        cases.extend(f"x\x1b[{prefix}{chr(i)}y" for i in range(1, 129))
    expected = "".join(strip_ansi(case) + "\n" for case in cases).encode()
    actual = subprocess.check_output([driver, *cases], timeout=10)
    if actual != expected:
        raise AssertionError("strip_ansi output differs from Click")
    print(f"click: {len(cases)} cases passed")


if __name__ == "__main__":
    main(sys.argv[1])
