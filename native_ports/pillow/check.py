import subprocess
import sys
from PIL import Image

cases = [
    '1', 'L', 'P', 'I', 'F', 'I;16', 'I;16L', 'I;16B', 'I;16N',
    'LA', 'La', 'PA', 'RGB', 'YCbCr', 'LAB', 'HSV',
    'RGBA', 'RGBa', 'RGBX', 'CMYK',
    '', 'rgb', 'RGB ', 'XYZ', 'LAA', 'invalid',
]


def reference(mode):
    try:
        return str(Image.getmodebands(mode))
    except KeyError:
        return 'KeyError'


expected = [reference(mode) for mode in cases]
result = subprocess.run([sys.argv[1], *cases], capture_output=True, text=True, check=True)
actual = result.stdout.splitlines()
if len(actual) != len(expected):
    raise SystemExit(f'Expected {len(expected)} lines, got {len(actual)}: {actual!r}')
for mode, want, got in zip(cases, expected, actual):
    if got != want:
        raise SystemExit(f'{mode!r}: expected {want!r}, got {got!r}')
print(f'PASS: {len(cases)} cases')
