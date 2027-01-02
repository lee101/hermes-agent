"""Compare the compiled driver with installed packaging."""

import itertools
import subprocess
import sys

from packaging.utils import canonicalize_name


def main(driver: str) -> None:
    names = ["", "Django", "oslo.concurrency", "._A_-", "B" + "-_." * 4096 + "Z"]
    names.extend(chr(i) for i in range(32, 127))
    names.extend("".join(chars) for chars in itertools.product("Az9._-", repeat=4))
    expected = "".join(canonicalize_name(name) + "\n" for name in names)
    actual = subprocess.check_output([driver, *names], text=True, timeout=10)
    if actual != expected:
        raise SystemExit("canonicalize_name output mismatch")
    rejected = subprocess.run([driver, "caf\u00e9"], capture_output=True, timeout=10)
    if rejected.returncode == 0 or b"expected an ASCII" not in rejected.stderr:
        raise SystemExit("non-ASCII input was not explicitly rejected")
    print(f"packaging: {len(names)} matches; non-ASCII guard passed")


if __name__ == "__main__":
    main(sys.argv[1])
