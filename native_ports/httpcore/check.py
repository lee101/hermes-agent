import subprocess
import sys

from httpcore._models import enforce_bytes


def accepted(value):
    try:
        enforce_bytes(value, name='header')
    except TypeError:
        return '0'
    return '1'


cases = ['', 'Host', 'X-Test: 123', '\t', '\r\n', '\x01', '\x7f',
         '\x80', 'café', '中文', '🙂', 'a\u0301', 'a' * 256 + 'é']
expected = [accepted(value) for value in cases]
actual = subprocess.run([sys.argv[1], *cases], check=True,
                        capture_output=True, text=True).stdout.splitlines()
if len(actual) != len(expected):
    raise SystemExit(f'Expected {len(expected)} results, got {len(actual)}')
for value, want, got in zip(cases, expected, actual):
    if got != want:
        raise SystemExit(f'{value!r}: expected {want!r}, got {got!r}')
print(f'Passed {len(cases)} cases')
