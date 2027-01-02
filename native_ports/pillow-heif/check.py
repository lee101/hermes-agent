import subprocess
import sys

from pillow_heif.as_plugin import _crop


def check(driver, transformations):
    args = [driver]
    for tag, *values in transformations:
        args.extend((tag, str(len(values)), *map(str, values)))
    expected = _crop(transformations)
    lines = [str(len(expected))]
    for row in expected:
        lines.extend((str(len(row)), *map(str, row)))
    proc = subprocess.run(args, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f'{transformations!r}: driver exited {proc.returncode}: {proc.stderr}')
    if proc.stdout.splitlines() != lines:
        raise SystemExit(f'{transformations!r}: expected {lines!r}, got {proc.stdout!r}')


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py DRIVER')
    cases = [
        (),
        (('irot',), ('imir', 1), ('CLAP', 1, 2, 64, 64)),
        (('clap', 0, 0, 0, 0),),
        (('clap', 0, 0, 63, 63),),
        (('clap', 0, 0, 64, 0),),
        (('clap', 0, 0, 0, 64),),
        (('clap', 0, 0, 65, 65),),
        (('clap', 0, 0, -1, -64),),
        (('clap', -1, 0, 0, 0), ('clap', 0, -1, 0, 0)),
        (('clap', 1, 0, 0, 0), ('clap', 0, 1, 0, 0)),
        (('clap', 0, 0, 63, 63, 999), ('clap', 0, 0, 64, 63, -7, 9)),
        (('irot', 90), ('clap', 1, 2, 3, 4), ('clap', 0, 0, 1, 1),
         ('other', 1, 2, 100, 100), ('clap', 0, 0, 0, 64), ('clap', 1, 2, 3, 4)),
    ]
    for case in cases:
        check(sys.argv[1], case)
    print(f'Passed {len(cases)} cases')


if __name__ == '__main__':
    main()
