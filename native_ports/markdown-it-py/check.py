import subprocess
import sys

from markdown_it.common.utils import isValidEntityCode


def main():
    cases = [-65537, -65536, -3, -2, -1, 0x41, 0x1F600, 0x110000, 0x110001]
    for edge in (0, 8, 11, 14, 31, 127, 159, 0xD800, 0xDFFF, 0xFDD0, 0xFDEF):
        cases.extend((edge - 1, edge, edge + 1))
    for plane in range(17):
        cases.extend((plane << 16) + low for low in (0xFFFD, 0xFFFE, 0xFFFF))
    cases = sorted(set(cases))
    result = subprocess.run([sys.argv[1], *map(str, cases)], capture_output=True, text=True, check=True)
    lines = result.stdout.splitlines()
    if len(lines) != len(cases):
        raise SystemExit(f'Expected {len(cases)} results, got {len(lines)}')
    for c, actual in zip(cases, lines):
        expected = str(int(isValidEntityCode(c)))
        if actual != expected:
            raise SystemExit(f'Mismatch for {c:#x}: expected {expected}, got {actual!r}')
    print(f'Passed {len(cases)} differential cases')


if __name__ == '__main__':
    main()
