import subprocess
import sys

sys.dont_write_bytecode = True

from browser_harness.video import words


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python check.py DRIVER')
    cases = [
        '', ' ', '   ', 'word', 'two words', '  one  two  ',
        '\t\n\r\v\f', 'a\tb\nc\rd\ve\ff', 'a\r\nb',
        '\x1c\x1d\x1e\x1f', 'a\x1cb\x1dc\x1ed\x1fe',
        'hello,world!', "don't-stop", '0', '123 456', '--help',
        'a' * 4096, ' x ' * 1000,
    ]
    cases.extend('a' + chr(c) + 'b' for c in range(1, 128))
    result = subprocess.run(
        [sys.argv[1], *cases], capture_output=True, text=True, check=True
    )
    lines = result.stdout.splitlines()
    if len(lines) != len(cases):
        raise SystemExit(f'Expected {len(cases)} lines, got {len(lines)}')
    for value, actual in zip(cases, lines):
        expected = words(value)
        if actual != str(expected):
            raise SystemExit(f'{value!r}: expected {expected}, got {actual!r}')
    print(f'PASS: {len(cases)} cases')


if __name__ == '__main__':
    main()
