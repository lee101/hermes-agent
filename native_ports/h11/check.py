import subprocess
import sys

from h11._headers import Headers, get_comma_header

CASES = [
    ('connection', []),
    ('connection', [('host', 'example.org')]),
    ('connection', [('connection', 'Keep-Alive, CLOSE')]),
    ('connection', [('connection', ''), ('connection', ', ,\t,,')]),
    ('connection', [('connection', ' A,\tB ,,'), ('other', 'skip'), ('connection', 'a, C')]),
    ('connection', [('connection', 'UP Grade, Foo\tBar, x-Y')]),
    ('content-length', [('content-length', '42, 42')]),
    ('expect', [('expect', '100-CONTINUE')]),
    ('transfer-encoding', [('transfer-encoding', 'Foo; options="1,2", CHUNKED')]),
    ('Connection', [('connection', 'close')]),
]


def main():
    driver, = sys.argv[1:]
    for index, (name, pairs) in enumerate(CASES):
        headers = Headers([(k.title().encode('ascii'), k.encode('ascii'), v.encode('ascii')) for k, v in pairs])
        expected = get_comma_header(headers, name.encode('ascii'))
        args = [driver, name, *(s for pair in pairs for s in pair)]
        actual = subprocess.run(args, check=True, stdout=subprocess.PIPE).stdout
        wanted = b''.join(token + b'\n' for token in expected)
        if actual != wanted:
            raise SystemExit(f'case {index} {name!r} {pairs!r}: expected {wanted!r}, got {actual!r}')
    print(f'{len(CASES)} cases passed')


if __name__ == '__main__':
    main()
