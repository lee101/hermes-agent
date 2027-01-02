import subprocess
import sys
from watchfiles.run import split_cmd

CASES = [
    '', ' \t\r\n', 'python -m app --reload', ' a\tb\nc\rd ',
    "echo 'two words' \"three words\"", "'' \"\" end", "a''b\"c d\"e",
    r'one\ two three\\four', r'echo \"quoted\"', r"'a\b'",
    r'"a\qb \$x \"ok\" \\"', 'a # comment | b && c',
    'echo "line\nbreak"', 'a\\\nb', 'café "東京 🚀"',
    'a\u00a0b', 'a\vb', "'unfinished", '"unfinished', 'tail\\', '"x\\',
]


def expected(cmd):
    try:
        words = split_cmd(cmd)
    except ValueError as exc:
        return f'ERROR {exc}\n'.encode()
    result = f'{len(words)}\n'.encode()
    for word in words:
        data = word.encode('utf-8')
        result += f'{len(data)}\n'.encode() + data + b'\n'
    return result


def main():
    for cmd in CASES:
        want = expected(cmd)
        got = subprocess.run([sys.argv[1], cmd], capture_output=True, timeout=5)
        if got.returncode or got.stdout != want:
            raise SystemExit(f'{cmd!r}: expected {want!r}, got {got.stdout!r}, exit={got.returncode}, stderr={got.stderr!r}')
    print(f'Passed {len(CASES)} cases')


if __name__ == '__main__':
    main()
