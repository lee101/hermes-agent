import subprocess
import sys

from multidict._multidict_py import estimate_log2_keysize


def main():
    cases = set(range(65))
    for k in range(3, 31):
        boundary = (2 ** (k + 1)) // 3
        cases.update(boundary + d for d in range(-2, 3))
    cases.update((1000, 1000000, 999999999, 1000000000))
    cases = sorted(cases)
    result = subprocess.run(
        [sys.argv[1], *map(str, cases)],
        check=True, capture_output=True, text=True,
    )
    lines = result.stdout.splitlines()
    if len(lines) != len(cases):
        raise SystemExit(f'expected {len(cases)} lines, got {len(lines)}')
    for n, line in zip(cases, lines):
        expected = estimate_log2_keysize(n)
        if line != str(expected):
            raise SystemExit(f'n={n}: expected {expected}, got {line!r}')
    print(f'PASS {len(cases)} cases')


if __name__ == '__main__':
    main()
