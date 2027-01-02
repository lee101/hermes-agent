import codecs
import subprocess
import sys

from charset_normalizer.utils import identify_sig_or_bom

marks = [codecs.BOM_UTF8, codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE,
         codecs.BOM_UTF32_LE, codecs.BOM_UTF32_BE]
cases = [b'', b'plain', b'\x00' * 4, b'\xff\xfe\x00', b'\xff\xfe\x00\x01',
         b'\xef\xbb\x00', b'\x00\x00\xfe\xfe', b'A' * 4096]
for mark in marks:
    cases.extend([mark, mark + b'abc\x00\xff', b'x' + mark, mark + mark])
    cases.extend(mark[:i] for i in range(1, len(mark)))

run = subprocess.run([sys.argv[1], *(x.hex() for x in cases)],
                     check=True, capture_output=True, text=True)
lines = run.stdout.splitlines()
if len(lines) != len(cases):
    raise SystemExit(f'expected {len(cases)} lines, got {len(lines)}')
for data, line in zip(cases, lines):
    expected = identify_sig_or_bom(data)
    fields = line.split()
    actual = (None, b'') if line == '-' else (fields[0], bytes(map(int, fields[1:])))
    if actual != expected:
        raise SystemExit(f'{data.hex()}: expected {expected!r}, got {actual!r}')
print(f'OK: {len(cases)} differential cases')
