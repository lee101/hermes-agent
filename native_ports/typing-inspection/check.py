import enum
import subprocess
import sys

from typing_inspection.introspection import _literal_type_check


class Color(enum.Enum):
    RED = 'red'


class Number(enum.IntEnum):
    ONE = 1


class Ratio(float, enum.Enum):
    HALF = 0.5


class CustomInt(int):
    pass


class CustomStr(str):
    pass


class CustomBytes(bytes):
    pass


CASES = [
    ('int', 0), ('int', -1), ('int', 2**200),
    ('int', CustomInt(7)),
    ('bool', True), ('bool', False),
    ('bytes', b''), ('bytes', b'\x00\xff'),
    ('bytes', CustomBytes(b'x')),
    ('str', ''), ('str', 'héllo'), ('str', CustomStr('x')),
    ('Enum', Color.RED), ('Enum', Number.ONE), ('Enum', Ratio.HALF),
    ('None', None), ('NoneType', type(None)),
    ('float', 0.0), ('float', -1.5), ('float', float('nan')),
    ('float', float('inf')), ('complex', 1+0j),
    ('list', []), ('list', [1]), ('tuple', (1,)),
    ('dict', {}), ('set', set()), ('frozenset', frozenset()),
    ('bytearray', bytearray(b'x')), ('memoryview', memoryview(b'x')),
    ('Ellipsis', ...), ('NotImplemented', NotImplemented),
    ('type', int), ('type', bool), ('type', Color),
    ('object', object()), ('unknown', object()), ('', object()),
]


def classify(value):
    try:
        _literal_type_check(value)
    except TypeError:
        return 'TypeError'
    return 'ok'


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py PATH_TO_DRIVER')
    expected = [classify(value) for _, value in CASES]
    result = subprocess.run(
        [sys.argv[1], *(tag for tag, _ in CASES)],
        capture_output=True, text=True, check=True,
    )
    actual = result.stdout.splitlines()
    if len(actual) != len(expected):
        raise SystemExit(f'expected {len(expected)} lines, got {len(actual)}: {actual!r}')
    for (tag, value), want, got in zip(CASES, expected, actual):
        if got != want:
            raise SystemExit(f'{tag!r} {value!r}: expected {want!r}, got {got!r}')
    print(f'PASS: {len(CASES)} cases')


if __name__ == '__main__':
    main()
