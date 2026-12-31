"""Paired local terminal timings, including wrapper, spawn and output handling."""
import argparse
import os
from pathlib import Path
from statistics import median
import tempfile
from time import perf_counter_ns


CASES = (
    "sed -n '1,4p' rows | cut -d: -f3 | tr a-z A-Z | uniq",
    "ls entries | head -n 2 && pwd",
    "grep missing rows | wc -l",
    "awk -F: '{print $3}' rows | sort -u",
    "test -s rows && sed -n '1p;3,4p' rows",
    "rg -n '^a|tea$' rows | head -4",
    "wc -l < rows",
    r"printf '%s\n' tea coffee | sort | head -1",
    "seq 100000 | tail -5",
    "grep -q missing rows",
)

FALLBACKS = (
    "echo once; sort -n rows | head -1",
    "echo once && sed -n '/^z/p' rows | head -2",
    "awk 'BEGIN {print 7}'",
    'echo "$PWD" | wc -l',
    "cat rows | command head -1",
)


def benchmark(root: Path, binary: Path, runs: int) -> None:
    # Use a disposable home/profile before importing the terminal backend.
    os.environ.update(HOME=str(root), HERMES_HOME=str(root / "profile"),
                      HERMES_RUNTIME_DIR=str(root / "runtime"), TERMINAL_CWD=str(root),
                      TERMINAL_TEMP_DIR=str(root), TERMINAL_ENV="local", LC_ALL="C")
    os.environ.pop("JOJO_MASH", None)
    from terminal_backends.local import LocalEnvironment

    (root / "rows").write_text("a:b:coffee\nz:y:tea\n" * 300)
    entries = root / "entries"
    entries.mkdir()
    for n in range(512):
        (entries / f"entry-{n:03d}").touch()
    env = LocalEnvironment(cwd=str(root), timeout=15)
    try:
        if not env._snapshot_ready:
            raise RuntimeError("benchmark requires a local session snapshot")
        snapshot = Path(env._snapshot_path)

        def sample(command, enabled):
            if enabled:
                os.environ["JOJO_MASH"] = str(binary)
            else:
                os.environ.pop("JOJO_MASH", None)
            before = snapshot.stat().st_ino
            start = perf_counter_ns()
            result = env.execute(command, bounded_capture=True)
            ms = (perf_counter_ns() - start) / 1e6
            native = enabled and command in CASES
            if native != (snapshot.stat().st_ino == before):
                raise RuntimeError(f"unexpected execution route: {command}")
            expected_status = int(command == "grep -q missing rows")
            if result["returncode"] != expected_status or not result.get("pipeline_status"):
                raise RuntimeError(f"invalid result: {command}")
            return ms, (result["output"], result["returncode"], result["pipeline_status"], result["cwd"])

        print(f"{runs} pairs, median ms | Bash | Bash + Mash | speedup")
        for command in CASES + FALLBACKS:
            _, expected = sample(command, False)
            samples = ([], [])
            for i in range(runs + 1):
                for native in (i % 2, 1 - i % 2):
                    ms, observed = sample(command, native)
                    if observed != expected:
                        raise RuntimeError(f"output, status or cwd mismatch: {command}")
                    if i:
                        samples[native].append(ms)
            bash, mash = map(median, samples)
            route = "native" if command in CASES else "fallback"
            print(f"{route}: {command} | {bash:.2f} | {mash:.2f} | {bash / mash:.2f}x")
    finally:
        env.cleanup()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mash", type=Path)
    parser.add_argument("--runs", type=int, default=10)
    args = parser.parse_args()
    if args.runs < 1 or not args.mash.is_file() or not os.access(args.mash, os.X_OK):
        parser.error("provide a trusted Mash executable and a positive run count")
    with tempfile.TemporaryDirectory(prefix="jojo-mash-") as home:
        benchmark(Path(home), args.mash.resolve(), args.runs)
