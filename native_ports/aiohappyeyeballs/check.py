import subprocess
import sys

from aiohappyeyeballs.utils import pop_addr_infos_interleave


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py DRIVER')
    cases = [
        [],
        [2],
        [2, 2, 2, 2],
        [2, 10, 2, 10, 2, 10],
        [10, 10, 2, 2, 10, 2, 10],
        [1, 2, 3, 4],
        [0, -1, 0, 7, -1, 7, 0, 7],
        [2, 10, 17, 10, 2, 17, 17, 2, 10, 2],
    ]
    total = 0
    for families in cases:
        for interleave in (None, -3, -1, 0, 1, 2, 3, 10):
            infos = [(family, 1, 0, '', ('127.0.0.1', i))
                     for i, family in enumerate(families)]
            pop_addr_infos_interleave(infos, interleave)
            expected = [info[0] for info in infos]
            result = subprocess.run(
                [sys.argv[1], str(interleave), *map(str, families)],
                capture_output=True, text=True, timeout=10,
            )
            if result.returncode != 0:
                raise SystemExit(
                    f'driver failed for {families=}, {interleave=}: '
                    f'exit {result.returncode}, stderr={result.stderr!r}'
                )
            actual = result.stdout.splitlines()
            if actual != list(map(str, expected)):
                raise SystemExit(
                    f'mismatch for {families=}, {interleave=}: '
                    f'{expected=}, stdout={result.stdout!r}'
                )
            total += 1
    print(f'Passed {total} differential cases')


if __name__ == '__main__':
    main()
