import subprocess
import sys

import six


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py DRIVER')
    driver = sys.argv[1]
    cases = [
        '', 'ASCII', 'hello world', ' \t\n', 'café', 'e\u0301',
        '中文', 'Ελληνικά', 'مرحبا', '😀', 'a😀中é', '\ufeff',
        '\u007f\u0080\u07ff\u0800\uffff\U00010000\U0010ffff',
        b'', b'ASCII', b'\x00', b'a\x00b', b'\xff\xfe\x80',
        b'\xc0\xaf', b'\xed\xa0\x80', b'\xf0\x9f',
        '😀'.encode('utf-8'), bytes(range(256)),
    ]
    for value in cases:
        expected = six.ensure_binary(value)
        args = (['str', value] if isinstance(value, str)
                else ['bytes', *map(str, value)])
        proc = subprocess.run([driver, *args], capture_output=True, check=False)
        if proc.returncode:
            raise SystemExit(f'{value!r}: exit {proc.returncode}, stderr={proc.stderr!r}')
        try:
            actual = bytes(int(line) for line in proc.stdout.splitlines())
        except ValueError as exc:
            raise SystemExit(f'{value!r}: invalid output {proc.stdout!r}') from exc
        if actual != expected:
            raise SystemExit(f'{value!r}: expected {expected!r}, got {actual!r}')
    print(f'PASS: {len(cases)} cases against six {six.__version__}')


if __name__ == '__main__':
    main()
