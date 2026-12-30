"""Build or inspect Jojo's local Mojo extensions. Never invoked during a turn."""
import argparse
import ctypes
import subprocess
import tempfile
from pathlib import Path

from agent.jojo_compression import native as compression
from agent.jojo_loop import native as turn
from agent.jojo_stream import native as stream
from tools.jojo import native as catalog

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    "agent/jojo_loop/turn_v1.so": ("overlap.mojo", "policy.mojo"),
    "agent/jojo_stream/sse_v1.so": ("sse.mojo",),
    "agent/jojo_compression/budgets_v1.so": ("budgets.mojo",),
    "tools/jojo/catalog_v1.so": ("catalog.mojo",),
}


def build():
    # Stage on the target filesystem. A compiler failure leaves every working
    # library untouched; rename instead of truncating a live mmap.
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".jojo-build-") as scratch:
        ready = []
        for target, parts in TARGETS.items():
            dest = ROOT / target
            code = "\n".join((dest.parent / part).read_text() for part in parts)
            source = Path(scratch) / dest.with_suffix(".mojo").name
            source.write_text(code)
            library = Path(scratch) / dest.name
            subprocess.run(
                ["mojo", "build", "--emit", "shared-lib", str(source), "-o", str(library)],
                check=True, timeout=120,
            )
            ctypes.CDLL(str(library))
            ready.append((library, dest))
        for library, dest in ready:
            library.replace(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--require-native", action="store_true")
    args = parser.parse_args()
    if args.build:
        build()
    kernels = catalog._kernels()
    checks = {
        "turn graph and overlap": turn.kernels() is not None,
        "provider SSE": stream._kernel() is not None,
        "compaction budgets": compression.available(),
        "catalog": kernels is not None,
        "catalog scoring": kernels is not None and kernels[3] is not None,
    }
    for name, ready in checks.items():
        print(f"Jojo {name}: {'Mojo v1' if ready else 'Python fallback'}")
    return int((args.build or args.require_native) and not all(checks.values()))


if __name__ == "__main__":
    raise SystemExit(main())
