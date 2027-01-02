import sys
sys.dont_write_bytecode = True

import subprocess
from fetch_use.client import _validate_method


def reference(method):
    try:
        return _validate_method(method)
    except ValueError:
        return 'INVALID'


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python check.py DRIVER')
    methods = ('GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS')
    cases = [form for m in methods for form in (m, m.lower(), m.title(), m.swapcase(), m[::2].lower())]
    cases += ['gEt', 'pOsT', 'PuT', 'paTCh', 'DeLeTe', 'hEaD', 'oPtIoNs',
              '', ' ', ' GET', 'GET ', '\tPOST', 'PUT\n', 'HEAD\r', 'GET POST',
              'GE T', 'GETS', 'POS', 'PATCHED', 'OPTION', 'TRACE', 'CONNECT',
              'COPY', 'get1', 'GET!', 'get/post', '--help', '123', 'a' * 1024]
    expected = [reference(m) for m in cases]
    run = subprocess.run([sys.argv[1], *cases], capture_output=True, text=True, check=True)
    actual = run.stdout.splitlines()
    if len(actual) != len(expected):
        raise SystemExit(f'Expected {len(expected)} results, got {len(actual)}: {run.stdout!r}')
    for method, want, got in zip(cases, expected, actual):
        if got != want:
            raise SystemExit(f'{method!r}: expected {want!r}, got {got!r}')
    print(f'Passed {len(cases)} cases')


if __name__ == '__main__':
    main()
