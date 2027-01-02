import subprocess
import sys

sys.dont_write_bytecode = True
from cffi.cffi_opcode import format_four_bytes


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py DRIVER')
    cases = [
        0, 1, 9, 10, 15, 16, 127, 128, 254, 255, 256, 257,
        0xFFFF, 0x10000, 0xFFFFFF, 0x1000000, 0x01020304,
        0x0A0B0C0D, 0x12345678, 0x7FFFFFFF, 0x80000000,
        0x89ABCDEF, 0xFFFFFFFF, 0x100000000, 0x100000001,
        -1, -2, -128, -255, -256, -257, -0x80000000,
        -0x100000000, -0x100000001, -(1 << 63), (1 << 63) - 1,
    ]
    result = subprocess.run(
        [sys.argv[1], *map(str, cases)], capture_output=True, text=True
    )
    if result.returncode != 0:
        raise SystemExit(f'driver exited {result.returncode}: {result.stderr}')
    expected = [format_four_bytes(n) for n in cases]
    actual = result.stdout.splitlines()
    if len(actual) != len(expected):
        raise SystemExit(f'expected {len(expected)} lines, got {len(actual)}')
    for n, want, got in zip(cases, expected, actual):
        if got != want:
            raise SystemExit(f'{n}: expected {want!r}, got {got!r}')
    print(f'PASS: {len(cases)} cases')


if __name__ == '__main__':
    main()
