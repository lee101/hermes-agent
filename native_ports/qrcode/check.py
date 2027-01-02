import subprocess
import sys

from qrcode.util import BCH_type_info


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: check.py COMPILED_DRIVER')
    driver = sys.argv[1]
    for data in range(32):
        expected = BCH_type_info(data)
        result = subprocess.run(
            [driver, str(data)], capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0 or result.stdout.strip() != str(expected):
            raise SystemExit(
                f'data={data}: expected {expected}, got {result.stdout!r}, '
                f'exit={result.returncode}, stderr={result.stderr!r}'
            )
    for value in ('-1', '32', 'invalid'):
        result = subprocess.run(
            [driver, value], capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            raise SystemExit(f'expected rejection of {value!r}')
    print('PASS: all 32 QR format inputs and 3 invalid inputs')


if __name__ == '__main__':
    main()
