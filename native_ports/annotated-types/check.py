import subprocess
import sys
from itertools import product

from annotated_types import Interval


def check(driver, values):
    kwargs = dict(zip(('gt', 'ge', 'lt', 'le'), values))
    expected = [
        f'{type(bound).__name__}:{getattr(bound, type(bound).__name__.lower())}'
        for bound in Interval(**kwargs)
    ]
    args = ['_' if value is None else str(value) for value in values]
    result = subprocess.run([driver, *args], capture_output=True, text=True)
    actual = result.stdout.splitlines()
    if result.returncode != 0 or actual != expected:
        raise SystemExit(
            f'{kwargs!r}: expected {expected!r}, got {actual!r}, '
            f'exit={result.returncode}, stderr={result.stderr!r}'
        )


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py PATH_TO_DRIVER')
    cases = list(product((None, -7, 0, 9), repeat=4))
    cases.extend([
        (-2147483648, -1, 1, 2147483647),
        (2147483647, 42, -42, -2147483648),
        (5, 5, 5, 5),
    ])
    for values in cases:
        check(sys.argv[1], values)
    print(f'Passed {len(cases)} cases')


if __name__ == '__main__':
    main()
