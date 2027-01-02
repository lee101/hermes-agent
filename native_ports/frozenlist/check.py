import subprocess
import sys

from frozenlist import FrozenList


def main():
    driver = sys.argv[1]
    count = 0
    for values in ([], [7], [1, -2, 3], [4, 4, 0, -9]):
        n = len(values)
        for pos in sorted({-sys.maxsize - 1, -n - 1, -n, -1, 0, 1, n - 1, n, n + 1, sys.maxsize}):
            for frozen in (False, True):
                for item in (-17, 0, 42):
                    ref = FrozenList(values)
                    if frozen:
                        ref.freeze()
                    try:
                        ref.insert(pos, item)
                        status = 'OK'
                    except RuntimeError as exc:
                        status = f'RuntimeError: {exc}'
                    expected = [status, *map(str, ref)]
                    cmd = [driver, str(int(frozen)), str(pos), str(item), *map(str, values)]
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    actual = result.stdout.splitlines()
                    if result.returncode or actual != expected:
                        raise SystemExit(f'{cmd!r}: expected {expected!r}, got {actual!r}, exit {result.returncode}, stderr {result.stderr!r}')
                    count += 1
    print(f'Passed {count} cases')


if __name__ == '__main__':
    main()
