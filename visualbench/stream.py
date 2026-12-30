"""Offline stream-dispatch microbenchmarks. Use the matching Jojo checkout and overlay."""
from statistics import median
from timeit import repeat
import tracemalloc

from agent.jojo_loop import native as turn
from agent.jojo_stream import events, native


def measure(label, call, count):
    samples = repeat(call, number=count, repeat=7)
    print(f"{label:22} {median(samples) * 1e6 / count:9.2f} us")


def main():
    if not native._kernel() or not turn.kernels():
        raise SystemExit("Build Jojo's turn and stream libraries first.")
    measure("probe ordinary", lambda: native.probe(" Hello"), 5000)
    for label, text in (
        ("Unicode event", "data: café💬\n\n"),
        ("long payload", "data: " + "x" * 16384 + "\n\n"),
        ("batch", "event: m\ndata: h\n\n" * 128),
    ):
        measure(label, lambda s=text: list(events.records(s)), max(12, min(5000, 150000 // len(text))))
    for label, left, right, expected in (
        ("exact", "abc" * 8192, "abc" * 8192, 24576),
        ("periodic", "a" * 24576, "a" * 12288 + "!" + "a" * 12287, 12288),
    ):
        if turn.overlap_length(left, right, 32) != expected:
            raise RuntimeError(f"Unexpected overlap: {label}")
        measure(label, lambda a=left, b=right: turn.overlap_length(a, b, 32),
                40 if label == "periodic" else 500)
    sparse = ("data: " + "x" * 6000 + "\n") * 9
    tracemalloc.start()
    try:
        records = native.scan(sparse)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    if records is None or len(list(records)) != 9:
        raise RuntimeError("Unexpected sparse scan")
    print(f"sparse scan peak: {peak} bytes")


if __name__ == "__main__":
    main()
