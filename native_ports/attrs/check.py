import subprocess
import sys

from attr._make import _default_init_alias_for

cases = [
    '', '_', '__', '___', 'name', '_name', '__name', '___name__',
    'a_b', 'name_', '_a_b_', '__123', ' _name', '_ name',
    '_\tvalue', '__café', '_東京', '＿name', '__🙂_x', '_' * 4096 + 'end',
]
expected = ''.join(_default_init_alias_for(s) + '\n' for s in cases).encode('utf-8')
actual = subprocess.run([sys.argv[1], *cases], check=True, stdout=subprocess.PIPE).stdout
if actual != expected:
    raise SystemExit(f'alias mismatch: expected {expected!r}, got {actual!r}')
print(f'Passed {len(cases)} differential cases')
