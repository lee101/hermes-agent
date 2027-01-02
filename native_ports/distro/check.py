import subprocess
import sys

sys.dont_write_bytecode = True
from distro.distro import LinuxDistribution


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py DRIVER')
    cases = [
        '', '\n', 'missing colon', 'No LSB modules are available.\n',
        ':', ': value', 'Key:', 'Key:   ', 'Distributor ID:\tUbuntu\n',
        'Description:  Example OS 24.04 LTS  \r\n', 'Release: 1:2:3',
        'Codename:\tstable\t', '  Mixed  CASE :  a  b  ',
        'A\tB: x\ty', 'ABC_123-X: !@#$%', '\n\nKey: value\n\n',
        '\rKey\r: \rvalue\r', 'K:\v\fvalue\f\v',
        'K:\x1c\x1d\x1e\x1fvalue\x1f', 'K: \x7f ',
        ' : : ', 'KEY::', 'A: --option',
    ]
    for line in cases:
        expected = LinuxDistribution._parse_lsb_release_content([line])
        fields = [item for pair in expected.items() for item in pair]
        wanted = ('\n'.join([str(len(fields)), *fields]) + '\n').encode('ascii')
        run = subprocess.run([sys.argv[1], line], capture_output=True)
        if run.returncode != 0 or run.stdout != wanted:
            raise SystemExit(
                f'FAIL {line!r}: expected {wanted!r}, got {run.stdout!r}, '
                f'exit={run.returncode}, stderr={run.stderr!r}'
            )
    print(f'PASS {len(cases)} cases')


if __name__ == '__main__':
    main()
