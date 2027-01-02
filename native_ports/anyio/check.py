import subprocess
import sys

from anyio._core._sockets import convert_ipv6_sockaddr

CASES = [
    ('127.0.0.1', 80),
    ('::1', 443),
    ('fe80::1%eth0', 22),
    ('::', 0, 0, 0),
    ('2001:db8::1', 65535, 12345, 0),
    ('fe80::1%eth0', 8080, 7, 0),
    ('fe80::1', 53, 0, 3),
    ('fe80::1%eth0', 443, 42, 12),
    ('fe80::1%99', 1234, 0, 5),
    ('fe80::1%foo%bar', 1, 9, 17),
    ('::1%', 0, 0, 1),
    ('ff02::1', 5353, 0, 4294967295),
]


def main():
    driver = sys.argv[1]
    for case in CASES:
        expected = convert_ipv6_sockaddr(case)
        output = subprocess.check_output([driver, *map(str, case)], text=True)
        lines = output.splitlines()
        if len(lines) != 2:
            raise AssertionError(f'{case!r}: malformed output {output!r}')
        actual = (lines[0], int(lines[1]))
        if actual != expected:
            raise AssertionError(f'{case!r}: expected {expected!r}, got {actual!r}')
    print(f'Passed {len(CASES)} differential cases')


if __name__ == '__main__':
    main()
