import subprocess
import sys

from snowballstemmer.basestemmer import BaseStemmer


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py DRIVER')
    cases = [
        ('', 0, 0, ''),
        ('', 0, 0, 'a'),
        ('a', 0, 1, ''),
        ('a', 0, 1, 'a'),
        ('a', 0, 1, 'b'),
        ('a', 1, 1, 'a'),
        ('abc', 0, 0, 'abc'),
        ('abc', 1, 1, 'b'),
        ('abc', 2, 1, 'c'),
        ('abc', 1, 2, 'xyzb'),
        ('abc', 1, 3, 'ac'),
        ('abc', 2, 3, 'ccc'),
        ('A', 0, 1, 'a'),
        ('a b', 1, 3, ' \t'),
        ('\t\n', 1, 2, '\n'),
        ('!9-', 2, 3, '-!'),
        ('\x7f', 0, 1, '\x7f'),
    ]
    for current, cursor, limit, group in cases:
        reference = BaseStemmer()
        reference.current = current
        reference.cursor = cursor
        reference.limit = limit
        matched = reference.in_grouping(group)
        expected = f'{int(matched)} {reference.cursor}'
        command = [sys.argv[1], current, str(cursor), str(limit), group]
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode or result.stdout.strip() != expected:
            raise SystemExit(
                f'FAIL {command[1:]!r}: expected {expected!r}, '
                f'got {result.stdout!r}, exit={result.returncode}, '
                f'stderr={result.stderr!r}'
            )
    print(f'PASS {len(cases)} cases')


if __name__ == '__main__':
    main()
