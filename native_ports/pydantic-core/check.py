import subprocess
import sys

from pydantic_core.core_schema import _dict_not_none


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: check.py COMPILED_DRIVER')
    cases = [
        [],
        [('a', None)],
        [('a', None), ('b', None)],
        [('zero', 0)],
        [('a', 1), ('b', None), ('c', -2)],
        [('z', None), ('y', 0), ('x', None), ('w', 42), ('v', None)],
        [('', 7), ('None', None), ('0', -1)],
        [('a b', 3), ('a:b', 4), ('a\nb', 5), ('\t', 6)],
        [('A', 1), ('a', 2), ('--flag', -3), ('!', 0)],
        [('low', -2147483648), ('high', 2147483647)],
        [('k' * 1024, 123), ('drop', None)],
        [(f'key{i}', None if i % 3 == 0 else i - 50) for i in range(100)],
    ]
    for index, pairs in enumerate(cases):
        expected = _dict_not_none(**dict(pairs))
        want = b''.join(
            f'{len(key.encode("ascii"))}\n{key}\n{value}\n'.encode('ascii')
            for key, value in expected.items()
        )
        args = [sys.argv[1]]
        for key, value in pairs:
            args.extend((key, str(value)))
        run = subprocess.run(args, capture_output=True)
        if run.returncode or run.stdout != want:
            raise SystemExit(
                f'case {index} failed: {pairs!r}\n'
                f'exit={run.returncode}, stderr={run.stderr!r}\n'
                f'expected={want!r}\nactual={run.stdout!r}'
            )
    print(f'PASS: {len(cases)} cases')


if __name__ == '__main__':
    main()
