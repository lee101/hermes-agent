import subprocess
import sys
from python_multipart.multipart import _parseparam

cases = [
    '', ';', ';;', '  Bare Token\t', 'text/plain; Charset = UTF-8',
    'form-data; name="file"; filename="a;b.txt"',
    ' A\t=\tOne = Two ; B=; =value; ',
    'attachment; FILENAME="a\\";b"; X=Y',
    'attachment; FILENAME="a;b"; X=Y; next="p;q"; end',
    'a; b="unterminated; c=d', 'x="a;b;c;d"; Z=9',
    'a="one;two"; b="three;four"; c=5',
    'A=1;; B=2;', 'X=""; Flag; Y=a=b=c',
    "filename*=UTF-8''hello%20world.txt", '\t;\t=\t;\t',
]

for case in cases:
    expected = _parseparam(case)
    output = subprocess.run([sys.argv[1], case], check=True,
                            stdout=subprocess.PIPE, text=True).stdout
    wanted = str(len(expected)) + '\n' + ''.join(x + '\n' for x in expected)
    if output != wanted:
        raise SystemExit(f'mismatch for {case!r}: expected {wanted!r}, got {output!r}')
print(f'passed {len(cases)} cases')
