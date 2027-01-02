import subprocess
import sys

from socksio.utils import split_address_port_from_string


CASES = [
    'localhost:8080', '127.0.0.1:3080', 'example.org:443',
    'a-b.example:00080', 'host:0', 'host:65535', 'host:65536',
    'host:123456789', ':42', 'bad host:17',
    '[0:0:0:0:0:0:0:1]:3080', '[::1]:8080',
    '', 'localhost', 'host:', ':', 'host:abc', 'host:12x',
    'host:1:2', '::1:8080', '[::1]', '[::1]:',
]


def reference(value):
    try:
        host, port = split_address_port_from_string(value)
    except ValueError:
        return 'ERR'
    return f'OK\t{host}\t{port}'


def main():
    expected = [reference(value) for value in CASES]
    run = subprocess.run([sys.argv[1], *CASES], capture_output=True,
                         text=True, check=True)
    actual = run.stdout.splitlines()
    if len(actual) != len(expected):
        raise SystemExit(f'Expected {len(expected)} lines, got {len(actual)}: {run.stdout!r}')
    for value, want, got in zip(CASES, expected, actual):
        if got != want:
            raise SystemExit(f'{value!r}: expected {want!r}, got {got!r}')
    print(f'Passed {len(CASES)} differential cases')


if __name__ == '__main__':
    main()
