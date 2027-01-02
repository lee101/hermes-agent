import subprocess
import sys

from typing_extensions import _unpack_args


class Descriptor:
    def __init__(self, values):
        self.__typing_unpacked_tuple_args__ = values


def encode(items):
    tokens = []
    for item in items:
        if isinstance(item, int):
            tokens.extend(('s', str(item)))
        else:
            values = item.__typing_unpacked_tuple_args__
            trailing = bool(values) and values[-1] is Ellipsis
            if trailing:
                values = values[:-1]
            tokens.extend(('e' if trailing else 'f', str(len(values))))
            tokens.extend(map(str, values))
    return tokens


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py DRIVER')
    empty = Descriptor(())
    fixed = Descriptor((1, -2, 0))
    repeated = Descriptor((7, ...))
    cases = [
        (),
        (0,),
        (-1, 0, 1, -1),
        (empty,),
        (empty, empty),
        (Descriptor((42,)),),
        (fixed,),
        (fixed, fixed),
        (Descriptor((...,)),),
        (repeated,),
        (Descriptor((-3, 0, 5, ...)),),
        (empty, 8, fixed, repeated, -9, empty),
        (repeated, fixed, empty, repeated),
        (Descriptor((0, 0, -1, -1)), 0),
        (Descriptor((2147483647, -2147483648)),),
    ]
    for index, case in enumerate(cases):
        tokens = encode(case)
        expected = encode(_unpack_args(*case))
        run = subprocess.run([sys.argv[1], *tokens], capture_output=True, text=True)
        actual = run.stdout.splitlines()
        if run.returncode or actual != expected:
            raise SystemExit(
                f'case {index} input={tokens!r} expected={expected!r} '
                f'actual={actual!r} exit={run.returncode} stderr={run.stderr!r}'
            )
    print(f'passed {len(cases)} cases')


if __name__ == '__main__':
    main()
