"""Compare native RFC 8259 JSON validator against installed jiter.from_json."""
import json
import subprocess
import sys

import jiter


def main(driver: str) -> None:
    samples = [
        '{"a": 1, "b": [true, false, null, "hi"]}',
        '[]',
        '{}',
        '0',
        '-42',
        '3.14',
        '"hello\\nworld"',
        '{"nested": {"x": [1, 2, 3]}}',
        '01',
        '{"trailing": 1,}',
        '[1, 2',
        '"unterminated',
        '{"bad": NaN}',
        '1.',
        'true false',
        '',
    ]
    expected = []
    for s in samples:
        try:
            val = jiter.from_json(s.encode("utf-8"), allow_inf_nan=False)
            expected.append("OK:" + json.dumps(val, separators=(",", ":")))
        except ValueError:
            expected.append("ERR")
    actual = subprocess.check_output([driver, *samples], text=True, timeout=10).splitlines()
    if actual != expected:
        for idx, (a, e) in enumerate(zip(actual, expected)):
            if a != e:
                raise SystemExit(f"jiter mismatch for {samples[idx]!r}: {a!r} != {e!r}")
        raise SystemExit("jiter count mismatch")
    print(f"jiter: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
