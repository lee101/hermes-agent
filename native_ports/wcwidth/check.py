import subprocess
import sys

from wcwidth.escape_sequences import strip_sequences


def main():
    cases = [
        '',
        'hello',
        '\x1b[31mred\x1b[0m',
        '\x1b[1m\x1b[31mbold red\x1b[0m text',
        'before\x1b[mafter',
        '\x1b[1;4;32mgreen\x1b[0m',
        '\x1b[38;5;196mindexed\x1b[39m',
        '\x1b[38;2;10;20;30mRGB\x1b[0m',
        '\x1b[0m\x1b[1m',
        '界\x1b[34mé🙂\x1b[0m終',
        'plain [31m and 42;7m',
        'trailing\x1b',
        'unfinished\x1b[31;',
        '\x1b[', '\x1b[1', 'prefix\x1b[;',
    ]
    for case in cases:
        expected = (strip_sequences(case) + '\n').encode('utf-8')
        actual = subprocess.run([sys.argv[1], case], capture_output=True, check=True).stdout
        if actual != expected:
            raise SystemExit(f'mismatch for {case!r}: expected {expected!r}, got {actual!r}')
    print(f'Passed {len(cases)} differential cases')


if __name__ == '__main__':
    main()
