import subprocess
import sys

from aiosignal import Signal


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: check.py COMPILED_DRIVER')
    cases = [
        ('', []),
        ('owner', [0]),
        ('simple owner', [1, -2, 3]),
        ('  padded  ', [7, 7, 7]),
        ('a,b=[]<>', [-1, 0, 1]),
        ('{owner!r}', [2147483647, -2147483648]),
        ('quoted "owner"', [42]),
        ('café 🐍', [10, -10]),
        ('line\nbreak', []),
    ]
    for owner, listeners in cases:
        for frozen in (False, True):
            signal = Signal(owner)
            signal.extend(listeners)
            if frozen:
                signal.freeze()
            expected = (repr(signal) + '\n').encode('utf-8')
            command = [sys.argv[1], owner, str(int(frozen)), *map(str, listeners)]
            result = subprocess.run(command, capture_output=True)
            if result.returncode != 0 or result.stdout != expected:
                raise SystemExit(
                    f'FAIL {command!r}\nexit={result.returncode}\n'
                    f'expected={expected!r}\nactual={result.stdout!r}\n'
                    f'stderr={result.stderr!r}'
                )
    print(f'PASS: {len(cases) * 2} cases')


if __name__ == '__main__':
    main()
