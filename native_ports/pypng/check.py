import itertools
import subprocess
import sys

import png


def reference(depth, color):
    try:
        result = png.check_bitdepth_colortype(depth, color)
    except png.FormatError as exc:
        return 'FormatError: ' + exc.args[0]
    if result is not None:
        raise AssertionError(f'unexpected reference result: {result!r}')
    return 'None'


def main():
    cases = list(itertools.product(
        (-1, 0, 1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 255),
        (-1, 0, 1, 2, 3, 4, 5, 6, 7, 255),
    ))
    expected = [reference(*case) for case in cases]
    args = [str(value) for case in cases for value in case]
    run = subprocess.run([sys.argv[1], *args], check=True,
                         stdout=subprocess.PIPE, text=True, timeout=15)
    actual = run.stdout.splitlines()
    if len(actual) != len(expected):
        raise AssertionError(f'expected {len(expected)} lines, got {len(actual)}')
    for case, want, got in zip(cases, expected, actual):
        if got != want:
            raise AssertionError(f'{case}: expected {want!r}, got {got!r}')
    print(f'PASS: {len(cases)} cases')


if __name__ == '__main__':
    main()
