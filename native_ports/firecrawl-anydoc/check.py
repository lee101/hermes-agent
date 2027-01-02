import subprocess
import sys

import anydoc


def reference(mode: str) -> bool:
    try:
        anydoc._check_parse_mode(mode)
    except anydoc.HostedError:
        return False
    return True


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py DRIVER')
    cases = (
        'auto', 'fast', 'ocr', '', ' ', 'AUTO', 'Fast', 'OCR',
        ' auto', 'auto ', 'fast\n', '\tocr', 'a', 'aut', 'automatic',
        'faster', 'ocr-only', 'auto,fast', 'none', '0', 'öcr',
        'ａｕｔｏ', 'auto\u200b', 'x' * 1024,
    )
    for mode in cases:
        expected = '1\n' if reference(mode) else '0\n'
        result = subprocess.run(
            [sys.argv[1], mode], capture_output=True, text=True, check=True
        )
        if result.stdout != expected:
            raise SystemExit(
                f'{mode!r}: expected {expected!r}, got {result.stdout!r}'
            )
    print(f'Passed {len(cases)} cases')


if __name__ == '__main__':
    main()
