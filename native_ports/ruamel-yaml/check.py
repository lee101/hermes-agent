import subprocess
import sys

from ruamel.yaml.scalarstring import preserve_literal


def main():
    cases = [
        '', 'plain', '\n', '\r', '\r\n', 'a\rb', 'a\r\nb',
        '\r\r\n', '\r\n\r', '\n\r\n', 'a\r\nb\rc\nd',
        '\rstart\r\nend\r', '  indented\r\n\tline  ',
        'café\r\n東京\r🐍', 'a\u0085b\u2028c\u2029d',
        '\r\n' * 100, 'x' * 4096 + '\ry',
    ]
    for s in cases:
        expected = preserve_literal(s).encode('utf-8') + b'\n'
        actual = subprocess.check_output([sys.argv[1], s])
        if actual != expected:
            raise SystemExit(f'mismatch for {s!r}: expected {expected!r}, got {actual!r}')
    print(f'PASS: {len(cases)} cases')


if __name__ == '__main__':
    main()
