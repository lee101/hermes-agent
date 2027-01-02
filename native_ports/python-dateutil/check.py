import subprocess
import sys
from datetime import datetime, timedelta
from itertools import product

from dateutil.utils import within_delta


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: check.py COMPILED_DRIVER')
    driver = sys.argv[1]
    lo, hi = -(1 << 63), (1 << 63) - 1
    day = 86_400_000_000
    cases = [
        (0, 0, 0), (1, 0, 0), (0, 1, 0),
        (10, 7, 3), (7, 10, 3), (10, 7, -3), (7, 10, -3),
        (10, 7, 2), (7, 10, -2), (10, 7, 4),
        (-5, -5, 0), (-5, -8, -3), (-5, 5, 10), (5, -5, -9),
        (day, day - 1, 1), (-day, 1, day), (1, -day, -day - 1),
        (lo, lo, 0), (hi, hi, 0), (lo, hi, hi), (hi, lo, lo),
        (lo, 0, lo), (0, lo, lo), (lo, 0, hi), (hi, 0, -hi),
        (hi, -1, lo), (hi, -2, lo), (lo, lo + 1, -1),
    ]
    cases.extend(product((-11, -1, 0, 1, 11), repeat=3))
    epoch = datetime(2000, 1, 1)
    for a, b, d in cases:
        x, y, delta = (timedelta(microseconds=v) for v in (a, b, d))
        try:
            left, right = epoch + x, epoch + y
        except OverflowError:
            left, right = x, y
        expected = str(int(within_delta(left, right, delta)))
        result = subprocess.run(
            [driver, str(a), str(b), str(d)],
            capture_output=True, text=True, check=False,
        )
        if result.returncode != 0 or result.stdout.strip() != expected:
            raise SystemExit(
                f'FAIL {(a, b, d)} expected={expected} '
                f'exit={result.returncode} stdout={result.stdout!r} '
                f'stderr={result.stderr!r}'
            )
    print(f'PASS {len(cases)} cases')


if __name__ == '__main__':
    main()
