import sys

sys.dont_write_bytecode = True

import subprocess
from datetime import datetime, timedelta, timezone
from importlib import import_module

_is_successor = import_module('croniter.croniter')._is_successor
EPOCH = datetime(1, 1, 1)
US = timedelta(microseconds=1)


def encode(dt):
    offset = dt.utcoffset()
    if offset is None:
        raise ValueError('expected an aware datetime')
    return (dt.replace(tzinfo=None) - EPOCH) // US, offset // US


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check.py DRIVER')
    base = datetime(2024, 11, 3, 1, 30, tzinfo=timezone.utc)
    cases = [
        (base, base),
        (base + US, base),
        (base - US, base),
        (base.astimezone(timezone(timedelta(hours=5, minutes=45))), base),
        (base.replace(tzinfo=timezone(timedelta(hours=-5))),
         base.replace(tzinfo=timezone(timedelta(hours=-4)))),
        (base.replace(hour=2, tzinfo=timezone(timedelta(hours=3))), base),
        (base.replace(hour=0, tzinfo=timezone(timedelta(hours=-3))), base),
        (base.replace(tzinfo=timezone(US)), base),
        (base.replace(tzinfo=timezone(-US)), base),
        (base.replace(tzinfo=timezone(timedelta(days=1) - US)),
         base.replace(tzinfo=timezone(-timedelta(days=1) + US))),
        (datetime(2024, 3, 1, tzinfo=timezone.utc),
         datetime(2024, 2, 29, 23, 59, 59, 999999, tzinfo=timezone.utc)),
        (datetime.min.replace(tzinfo=timezone.utc) + US,
         datetime.min.replace(tzinfo=timezone.utc)),
        (datetime.max.replace(tzinfo=timezone.utc),
         datetime.max.replace(tzinfo=timezone.utc) - US),
    ]
    count = 0
    for date, previous in cases:
        for is_prev in (False, True):
            expected = str(int(_is_successor(date, previous, is_prev)))
            values = (*encode(date), *encode(previous), int(is_prev))
            result = subprocess.run(
                [sys.argv[1], *map(str, values)], capture_output=True, text=True, timeout=10
            )
            if result.returncode != 0 or result.stdout.strip() != expected:
                raise SystemExit(
                    f'FAIL {date!r} {previous!r} is_prev={is_prev}: '
                    f'expected {expected}, got {result.stdout!r}, '
                    f'exit={result.returncode}, stderr={result.stderr!r}'
                )
            count += 1
    print(f'PASS {count} comparisons')


if __name__ == '__main__':
    main()
