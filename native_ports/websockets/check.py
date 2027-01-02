import subprocess
import sys
from websockets.headers import build_host

cases = [
    ('example.com', 80, False, False),
    ('example.com', 443, True, False),
    ('example.com', 80, True, False),
    ('localhost', 443, False, False),
    ('localhost', 80, False, True),
    ('127.0.0.1', 8080, False, False),
    ('192.0.2.1', 443, True, True),
    ('::', 80, False, False),
    ('::1', 443, True, True),
    ('2001:db8::', 8443, True, False),
    ('2001:DB8::AbCd', 443, True, False),
    ('1:2:3:4:5:6:7:8', 80, False, False),
    ('[::1]', 8080, False, False),
    ('bad:host', 80, False, False),
    ('1::2::3', 443, True, False),
    (':::1', 80, False, False),
    ('1:2:3:4:5:6:7', 80, False, False),
    ('1:2:3:4:5:6:7::8', 80, False, False),
    ('12345::1', 65535, True, False),
    ('', 80, False, False),
]
args = [sys.argv[1]]
expected = []
for host, port, secure, force in cases:
    args.extend([host, str(port), str(int(secure)), str(int(force))])
    expected.append(build_host(host, port, secure, always_include_port=force))
actual = subprocess.run(args, check=True, capture_output=True, text=True).stdout.splitlines()
if len(actual) != len(expected):
    raise SystemExit(f'Expected {len(expected)} lines, got {len(actual)}: {actual!r}')
for case, want, got in zip(cases, expected, actual):
    if got != want:
        raise SystemExit(f'{case!r}: expected {want!r}, got {got!r}')
print(f'Passed {len(cases)} differential cases')
