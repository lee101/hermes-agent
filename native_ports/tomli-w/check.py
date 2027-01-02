"""Check a prebuilt format_key_part driver against Tomli-W."""

import subprocess
import sys

from tomli_w._writer import format_key_part


def main(driver: str) -> None:
    cases = ["", "-_aZ09", "a.b", "🥝日", "e\u0301", "a\r\nb", "x" * 4096 + " "]
    cases.extend(chr(i) for i in range(1, 128))
    cases.extend(f"x{chr(i)}y" for i in range(1, 128))
    expected = "".join(format_key_part(s) + "\n" for s in cases).encode()
    actual = subprocess.check_output([driver, *cases], timeout=10)
    if actual != expected:
        raise SystemExit("Tomli-W key output mismatch")
    print(f"tomli-w: {len(cases)} cases passed")


if __name__ == "__main__":
    main(sys.argv[1])
