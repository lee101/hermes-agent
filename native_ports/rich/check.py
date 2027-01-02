"""Compare native markup escaping against installed Rich."""

import subprocess
import sys

from rich.markup import escape


def main(driver: str) -> None:
    cases = [
        "", "雪🙂", "[red]a[/red]", "[a[b]", "[[red]]", "[x\ny]", "[á]",
        "字[bold]🙂[/]", "[x" * 2048, "\\" * 2048 + "[a]", "[a]\\[b]\\",
    ]
    for count in range(7):
        prefix = "\\" * count
        cases.append(prefix)
        cases.extend(f"{prefix}[{chr(i)}]" for i in range(1, 129))
    actual = subprocess.check_output([driver, *cases], timeout=10)
    expected = "".join(escape(case) + "\n" for case in cases).encode()
    if actual != expected:
        raise AssertionError("native output differs from Rich")
    print(f"rich: {len(cases)} cases passed")


if __name__ == "__main__":
    main(sys.argv[1])
