import subprocess
import sys

from pycparser.c_ast import _repr


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py PATH_TO_DRIVER')
    cases = [
        [],
        [[]],
        [[], []],
        [[0]],
        [[-1, 0, 1]],
        [[1], [2]],
        [[1, 2], [3, 4]],
        [[], [1, -2], [], [0], []],
        [[-2147483648, 2147483647]],
        [[10, -100, 1000], [42], [-7, 8]],
        [list(range(-20, 21)), [], list(range(10))],
    ]
    for rows in cases:
        args = [sys.argv[1]]
        for row in rows:
            args.append(str(len(row)))
            args.extend(map(str, row))
        result = subprocess.run(args, capture_output=True)
        expected = (_repr(rows) + '\n').encode('utf-8')
        if result.returncode != 0:
            raise SystemExit(
                f'driver failed for {rows!r} with exit {result.returncode}: '
                f'{result.stderr!r}'
            )
        if result.stdout != expected:
            raise SystemExit(
                f'mismatch for {rows!r}\nexpected {expected!r}\n'
                f'actual   {result.stdout!r}'
            )
    print(f'PASS ({len(cases)} cases)')


if __name__ == '__main__':
    main()
