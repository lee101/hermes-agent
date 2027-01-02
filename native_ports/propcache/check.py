"""Compare native PropCache against installed propcache.under_cached_property."""
import subprocess
import sys

from propcache.api import under_cached_property


class Holder:
    def __init__(self) -> None:
        self._cache: dict[str, object] = {}
        self.calls = 0

    @under_cached_property
    def alpha(self) -> str:
        self.calls += 1
        return f"v{self.calls}"

    @under_cached_property
    def beta(self) -> str:
        self.calls += 1
        return f"b{self.calls}"


def main(driver: str) -> None:
    h = Holder()
    expected = [
        h.alpha,  # miss -> v1
        h.alpha,  # hit -> v1
        h.beta,   # miss -> b2
    ]
    h._cache.clear()
    expected.append(h.alpha)  # miss -> v3
    expected.append("1")  # del alpha
    h._cache.pop("alpha", None)
    expected.append("0")  # del missing
    expected.append(h.alpha)  # miss -> v4
    expected.append("1 4")  # hits=1, misses=4

    ops = [
        "get", "alpha", "v1",
        "get", "alpha", "v99",
        "get", "beta", "b2",
        "clear",
        "get", "alpha", "v3",
        "del", "alpha",
        "del", "alpha",
        "get", "alpha", "v4",
        "stats",
    ]
    actual = subprocess.check_output([driver, *ops], text=True, timeout=10).splitlines()
    if actual != expected:
        raise SystemExit(f"propcache mismatch: {actual} != {expected}")
    print(f"propcache: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
