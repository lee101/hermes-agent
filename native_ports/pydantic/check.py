import subprocess
import sys
from itertools import product
from pydantic.alias_generators import to_snake

cases = [
    '', 'a', 'ABC', 'PascalCase', 'camelCase', 'kebab-case',
    'HTTPServer', 'XMLHttpRequest', 'ABcDEf', 'foo123Bar',
    'JSON2XMLParser', 'A1b2C3', 'already_snake_case',
    '__Some--Name__', 'a.B+C 42Z', ' leadingAndTrailing ',
    ''.join(map(chr, range(32, 127))), 'aB' * 32768,
]
cases.extend(''.join(p) for p in product('aA0-_', repeat=4))
run = subprocess.run([sys.argv[1], *cases], capture_output=True, check=True)
actual = run.stdout.decode('ascii').split('\n')
if actual.pop() != '' or len(actual) != len(cases):
    raise SystemExit(f'Invalid output framing for {len(cases)} cases')
for case, got in zip(cases, actual):
    expected = to_snake(case)
    if got != expected:
        raise SystemExit(f'{case[:100]!r}: expected {expected[:150]!r}, got {got[:150]!r} (lengths {len(expected)}, {len(got)})')
print(f'Passed {len(cases)} differential cases')
