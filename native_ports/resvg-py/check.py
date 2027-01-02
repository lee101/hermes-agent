"""Compare native SVG dimension extractor against installed resvg_py PNG IHDR output."""
import subprocess
import sys

import resvg_py


def main(driver: str) -> None:
    svgs = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="4" height="3"></svg>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="64px" height="32px"><rect width="64" height="32"/></svg>',
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80"><circle cx="60" cy="40" r="20"/></svg>',
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0,0,16,24"></svg>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"></svg>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="50" viewBox="0 0 10 5"></svg>',
    ]
    expected = []
    for s in svgs:
        png = resvg_py.svg_to_bytes(s)
        assert png[:8] == b"\x89PNG\r\n\x1a\n"
        w = int.from_bytes(png[16:20], "big")
        h = int.from_bytes(png[20:24], "big")
        expected.append(f"{w}x{h}")
    actual = subprocess.check_output([driver, *svgs], text=True, timeout=10).splitlines()
    if actual != expected:
        raise SystemExit(f"resvg-py mismatch: {actual} != {expected}")
    print(f"resvg-py: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
