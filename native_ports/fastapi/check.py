"""Compare integral HTTP status behavior with the installed FastAPI."""

import subprocess
import sys

from fastapi.utils import is_body_allowed_for_status_code


def main(driver: str) -> None:
    cases = [-100, -1, *range(1001), 2**31]
    expected = "".join(f"{is_body_allowed_for_status_code(n)}\n" for n in cases)
    actual = subprocess.check_output([driver, *map(str, cases)], timeout=10)
    if actual != expected.encode():
        raise SystemExit("FastAPI status decision mismatch")
    print(f"fastapi: {len(cases)} cases passed")


if __name__ == "__main__":
    main(sys.argv[1])
