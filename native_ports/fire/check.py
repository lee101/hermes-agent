import sys

sys.dont_write_bytecode = True

import subprocess
from itertools import product

from fire.parser import SeparateFlagArgs


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python check.py /path/to/compiled-driver')
    cases = [
        [], ['--'], ['a'], ['--', 'a'], ['a', '--'],
        ['a', '--', 'b', '--', 'c'], ['--', '--'],
        ['--', 'x', '--'], ['a', '--', '--', 'b'],
        ['-', '---', '--help', '--x=1', 'a--b'],
        [' --', '-- ', '', '--', '', 'two words'],
        ['café', '東京', '--', '🚀', '–', '—'],
        ['a\nb', '--', '\t', '\r\n', ''],
        ['--', '--flag', '-1', '--', '--other=value'],
    ]
    for size in range(5):
        cases.extend(map(list, product(('a', '--', ''), repeat=size)))
    for args in cases:
        fire_args, flag_args = SeparateFlagArgs(args.copy())
        lines = [str(len(fire_args)), str(len(flag_args)), *fire_args, *flag_args]
        expected = (''.join(line + '\n' for line in lines)).encode('utf-8')
        proc = subprocess.run([sys.argv[1], *args], capture_output=True, timeout=10)
        if proc.returncode or proc.stdout != expected:
            raise SystemExit(
                f'FAIL args={args!r}\nexit={proc.returncode}\n'
                f'expected={expected!r}\nactual={proc.stdout!r}\n'
                f'stderr={proc.stderr!r}'
            )
    print(f'PASS {len(cases)} cases')


if __name__ == '__main__':
    main()
