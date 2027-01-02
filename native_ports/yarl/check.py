import subprocess
import sys

from yarl._parse import split_netloc

CASES = [
    '', 'example.org', ':', ':80', 'host:', 'host:0', 'host:00042',
    'host:65535', 'host:65536', 'host:999999999999999999999999',
    'host:abc', 'host:12x', 'host:80:90', 'host:999999x',
    '@host', 'user@host', 'user:@host', ':pass@host', ':@',
    'user:pass:more@host:443', 'a@b:c@host', 'user@', 'u:p@:7',
    '[::1]', '[::1]:8080', '[::1]:', 'u:p@[2001:db8::1]:443',
    '[]:0', '[abc', 'x[abc]', '[[abc]]', '[abc]]', '[abc]bad',
    '[abc]:bad', '[abc]:1:2', 'abc]', 'a[b@host:9',
]


def expected(value):
    try:
        fields = split_netloc(value)
    except ValueError as exc:
        return 'E\t' + str(exc)
    return 'O\t' + '\t'.join('-' if x is None else '+' + str(x) for x in fields)


def main():
    proc = subprocess.run([sys.argv[1], *CASES], check=True, capture_output=True, text=True)
    lines = proc.stdout.splitlines()
    if len(lines) != len(CASES):
        raise SystemExit(f'expected {len(CASES)} lines, got {len(lines)}: {proc.stdout!r}')
    for value, got in zip(CASES, lines):
        want = expected(value)
        if got != want:
            raise SystemExit(f'{value!r}: expected {want!r}, got {got!r}')
    print(f'PASS: {len(CASES)} cases')


if __name__ == '__main__':
    main()
