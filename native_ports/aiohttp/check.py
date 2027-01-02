import subprocess
import sys
from aiohttp.helpers import parse_mimetype

CASES = [
    '', '   ', '*', ' */* ', 'text', 'TEXT/HTML',
    'text/html; charset=utf-8',
    ' Application/Problem+JSON ; Charset="UTF-8" ',
    'application/vnd.api+json+extra', 'a/b/c+d',
    'text/plain;; ; flag; empty=; =value;',
    'text/plain; X=One; x=Two; X=Three',
    'multipart/form-data; boundary="abc=DEF=="',
    'text/plain; a=  " Mixed Case "  ; b=""',
    'text/plain; a="one;two"', '; a=b', '/+suffix',
    'text/; key = value ', '*/json; q=0.9',
]


def expected(value):
    mime = parse_mimetype(value)
    fields = [mime.type, mime.subtype, mime.suffix]
    for key, val in mime.parameters.items():
        fields.extend((key, val))
    return '|'.join(fields)


def main():
    run = subprocess.run([sys.argv[1], *CASES], capture_output=True,
                         text=True, check=True)
    rows = run.stdout.splitlines()
    if len(rows) != len(CASES):
        raise SystemExit(f'Expected {len(CASES)} rows, got {len(rows)}: {run.stdout!r}')
    for case, actual in zip(CASES, rows):
        want = expected(case)
        if actual != want:
            raise SystemExit(f'{case!r}: expected {want!r}, got {actual!r}')
    print(f'Passed {len(CASES)} differential cases')


if __name__ == '__main__':
    main()
