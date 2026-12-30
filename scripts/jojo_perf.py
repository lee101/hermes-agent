"""Offline native build comparison and optional per-host SIMD tuning."""
import argparse
import importlib.util
import json
import random
import re
import statistics
import subprocess
import tempfile
import time
import tracemalloc
from pathlib import Path

from jojo_native import ROOT, TARGETS, compile_library

BASE = "a04a9ab778dd827fb613d241ab551402af78809b"
KNOBS = {"catalog_v1.so": "WORD_WIDTH", "sse_v1.so": "WIDTH", "cells_v1.so": "WIDTH"}


def workloads(name):
    if name == "cells_v1.so":
        plain = "text " * 512
        colored = "\x1b[38;5;42m" + "x" * 89 + "\x1b[0m"
        panel = "item\tvalue " * 48
        body = "some longer words " * 64
        return {
            "cells/plain": lambda m: m.width(plain),
            "cells/ansi": lambda m: m.width(colored, 1),
            "cells/panel": lambda m: m.width(panel, 2),
            "cells/wrap": lambda m: m.wrap_ascii(body, 52, 48),
        }
    if name == "catalog_v1.so":
        prose = "search all files in a workspace and return matching results " * 96
        mixed = "loadHTTPServer2Data.id next_page? " * 96
        return {
            "words/short": lambda m: m.normalize(prose[:96], sentence=False),
            "words/prose": lambda m: m.normalize(prose, sentence=False),
            "words/identifiers": lambda m: m.normalize(mixed, sentence=False),
            "sentence/long": lambda m: m.normalize(prose + "! next", sentence=True),
            "sentence/early": lambda m: m.normalize(mixed, sentence=True),
        }
    if name == "sse_v1.so":
        event = 'event: message\ndata: {"content":"hello world"}\n\n'
        chunk = "data: " + "x" * 16384 + "\n\n"
        return {
            "sse/event": lambda m: list(m.scan(event)),
            "sse/long": lambda m: list(m.scan(chunk)),
            "sse/batch": lambda m: list(m.scan(event * 128)),
            "sse/probe": lambda m: m.probe(chunk),
        }
    if name == "turn_v1.so":
        repeated = "abcDEF" * 4096
        unicode_text = "ab🌲xyz" * 2048
        mismatch = "!" + repeated
        periodic = repeated[:-1] + "!"
        return {
            "turn/transition": lambda m: m.transition()(9, 0),
            "overlap/full": lambda m: m.overlap_length(repeated, repeated, 32),
            "overlap/no_match": lambda m: m.overlap_length(repeated, mismatch, 32),
            "overlap/unicode": lambda m: m.overlap_length(unicode_text, unicode_text, 32),
            "overlap/periodic": lambda m: m.overlap_length(repeated, periodic, 32),
        }
    rng = random.Random(17)

    def images(n):
        lengths = [rng.randint(1, 5000000) for _ in range(n)]
        total = sum(lengths)
        return lambda m: m.image_target(lengths, total, total + 1000, 8388608, False,
                                        262144, 131072, 4194304, 1572864, 4194304)
    return {f"images/{n}": images(n) for n in (1, 16, 256, 4096)}


def variant(target, parts, scratch, label):
    dest = Path(target)
    folder = scratch / dest.stem / label
    folder.mkdir(parents=True)

    def read(name):
        rel = dest.parent / name
        if label == "base" and dest.name != "cells_v1.so":
            return subprocess.check_output(["git", "show", f"{BASE}:{rel}"], cwd=ROOT, text=True)
        return (ROOT / rel).read_text()

    # The original catalog predates the separate stemming source.
    sources = ("catalog.mojo",) if label == "base" and dest.name == "catalog_v1.so" else parts
    code = "\n".join(read(part) for part in sources)
    if label == "base" and dest.name == "cells_v1.so":
        label = "1"  # No terminal scanner in v0.1; compare with scalar lanes.
    if label.isdecimal():
        key = KNOBS[dest.name]
        code, changed = re.subn(rf"^comptime {key} = .+$", f"comptime {key} = {label}", code, flags=re.MULTILINE)
        if changed != 1:
            raise RuntimeError(f"missing tuning knob {key}")
    library = compile_library(target, parts, folder, portable=False, code=code)
    bridge = folder / "native.py"
    bridge.write_text(read("native.py"))
    spec = importlib.util.spec_from_file_location(f"{dest.stem}_{label}", bridge)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return library, module


def check_boundaries(name, variants):
    """Check unaligned and terminal blocks before timing any width."""
    if name == "catalog_v1.so":
        for label, (_, module) in variants.items():
            if label != "base" and [module.english(s) for s in ("skies", "filing", "ties")] != [
                "sky", "file", "tie"
            ]:
                raise RuntimeError(f"{name}: English stemming mismatch for {label}")
    for n in range(1, 132):
        if name == "sse_v1.so":
            text = "data: " + ("x" * n) + "\r\n\nevent: done\n"
            outputs = [(m.probe(text), list(m.scan(text))) for _, m in variants.values()]
        elif name == "cells_v1.so":
            text = "x" * n
            outputs = [(n, n + 1, n, None)] + [
                (m.width(text), m.width(text + "\x1b[31m!", 1),
                 m.width(text + "\t", 2), m.width(text + "\x1b[", 1))
                for _, m in variants.values()
            ]
        elif name == "catalog_v1.so":
            text = ("a" * n) + "  parseHTTP2Server_v3. Next\tstep"
            outputs = [(m.normalize(text, sentence=False), m.normalize(text, sentence=True))
                       for _, m in variants.values()]
        else:
            return
        if any(item != outputs[0] for item in outputs):
            raise RuntimeError(f"{name}: mismatch at prefix length {n}")


def peak_bytes(call, module):
    # Track Python/ctypes allocations separately; never time with tracing on.
    tracemalloc.start()
    try:
        call(module)
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def measure(call, variants):
    expected = call(variants["base"][1])
    for name, (_, module) in variants.items():
        if expected is None or call(module) != expected:
            raise RuntimeError(f"output mismatch for {name}")

    def bench(module, count):
        start = time.perf_counter_ns()
        for _ in range(count):
            call(module)
        return (time.perf_counter_ns() - start) / count

    samples = {name: [] for name in variants}
    counts = {name: min(10000, max(5, int(5_000_000 / max(1, bench(m, 5)))))
              for name, (_, m) in variants.items()}
    order = list(variants)
    rng = random.Random(83)
    for _ in range(9):
        rng.shuffle(order)
        for name in order:
            samples[name].append(bench(variants[name][1], counts[name]))
    return {name: round(statistics.median(series)) for name, series in samples.items()}


def select(rows, labels):
    # Balance short and long calls. Keep the default within a 5% noise band.
    ratios = {label: statistics.geometric_mean(row[label] / row["default"] for row in rows.values())
              for label in labels}
    eligible = [label for label in labels
                if all(row[label] <= 1.2 * row["default"] for row in rows.values())]
    best = min(eligible, key=ratios.get)
    return best if ratios[best] < 0.95 else "default"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tune", action="store_true", help="also compile 8/16/32/64 byte scan widths")
    parser.add_argument("--install", action="store_true", help="install winners locally after all checks")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.install and not args.tune:
        parser.error("--install requires --tune")
    results = {"base": BASE, "mojo": subprocess.check_output(["mojo", "--version"], text=True).strip(),
               "base_overrides": {"cells_v1.so": "current source, WIDTH=1"},
               "median_ns": {}, "python_peak_bytes": {}, "selected": {}}
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".jojo-build-") as scratch:
        ready = []
        for target, parts in TARGETS.items():
            name = Path(target).name
            labels = ["default"]
            if args.tune and name in KNOBS:
                labels.extend(["8", "16", "32", "64"])
            variants = {label: variant(target, parts, Path(scratch), label) for label in ["base", *labels]}
            check_boundaries(name, variants)
            cases = workloads(name)
            rows = {case: measure(call, variants) for case, call in cases.items()}
            best = select(rows, labels)
            results["python_peak_bytes"][name] = {
                case: {key: peak_bytes(call, variants[key][1]) for key in ("base", best)}
                for case, call in cases.items()
            }
            ready.append((variants[best][0], ROOT / target))
            results["median_ns"][name] = rows
            results["selected"][name] = best
            print(f"{name} selected={best}", flush=True)
            for case, row in rows.items():
                print(f"  {case:22s} {row['base']:8d} -> {row[best]:8d} ns  {row['base']/row[best]:.2f}x", flush=True)
        if args.report:
            args.report.write_text(json.dumps(results, indent=2) + "\n")
        if args.install:
            for src, dest in ready:
                src.replace(dest)


if __name__ == "__main__":
    main()
