import subprocess
import sys

from idna.core import IDNAError, check_hyphen_ok


def expected(label):
    try:
        return str(check_hyphen_ok(label))
    except IDNAError as exc:
        return exc.code


def main():
    labels = [
        '', 'a', 'ab', 'abc', '-', '--', '---', '----', '-abc', 'abc-',
        'a-b', 'ab-c', 'a--b', 'ab--', 'ab--c', 'abc--d', 'xn--test',
        '-a--b', 'ab--c-', 'éa--b', 'é--b', '中文--名', '😀a--z',
        'e\u0301--x', '‐abc', 'ab——c', '例子-', 'a' * 100,
    ]
    result = subprocess.run([sys.argv[1], *labels], check=True,
                            capture_output=True, text=True, encoding='utf-8')
    actual = result.stdout.splitlines()
    if len(actual) != len(labels):
        raise SystemExit(f'Expected {len(labels)} results, got {len(actual)}')
    for label, got in zip(labels, actual):
        want = expected(label)
        if got != want:
            raise SystemExit(f'{label!r}: expected {want!r}, got {got!r}')
    print(f'Passed {len(labels)} differential cases')


if __name__ == '__main__':
    main()
