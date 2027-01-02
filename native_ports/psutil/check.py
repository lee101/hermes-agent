import math
import subprocess
import sys

from psutil._common import usage_percent

CASES = [
    (0, 0), (42, 0), (-7, 0), (0, 100), (1, 4),
    (1, 3), (2, 3), (100, 100), (150, 100),
    (-1, 4), (1, -4), (-3, -8), (7, 13),
    (123456789, 987654321), (2**40, 2**41),
]


def main():
    args = [str(x) for pair in CASES for x in pair]
    result = subprocess.run([sys.argv[1], *args], check=True,
                            capture_output=True, text=True)
    lines = result.stdout.splitlines()
    if len(lines) != len(CASES):
        raise SystemExit(f'expected {len(CASES)} results, got {len(lines)}')
    for pair, line in zip(CASES, lines):
        expected = usage_percent(*pair, round_=None)
        actual = float(line)
        if not math.isclose(actual, expected, rel_tol=1e-12, abs_tol=0.0):
            raise SystemExit(f'{pair}: expected {expected!r}, got {actual!r}')
    print(f'PASS: {len(CASES)} cases')


if __name__ == '__main__':
    main()
