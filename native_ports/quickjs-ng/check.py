"""Compare native integer JS expression evaluator against installed quickjs-ng."""
import subprocess
import sys

import quickjs


def main(driver: str) -> None:
    exprs = [
        "0",
        "42",
        "2 + 3 * 4",
        "(2 + 3) * 4",
        "-7 + 10",
        "100 - 30 - 20",
        "17 % 5",
        "-17 % 5",
        "((1 + 2) * (3 + 4)) - 5",
        "+9 * -2",
        "1 +",
        "(2 + 3",
    ]
    ctx = quickjs.Context()
    expected = []
    for e in exprs:
        try:
            expected.append("OK:" + str(ctx.eval(e)))
        except quickjs.JSException:
            expected.append("ERR")
    actual = subprocess.check_output([driver, *exprs], text=True, timeout=10).splitlines()
    if actual != expected:
        raise SystemExit(f"quickjs-ng mismatch: {actual} != {expected}")
    print(f"quickjs-ng: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
