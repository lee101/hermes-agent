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

        def sample(command, native):
            if native:
                os.environ["JOJO_MASH"] = str(binary)
            else:
                os.environ.pop("JOJO_MASH", None)
            before = snapshot.stat().st_ino
            start = perf_counter_ns()
            result = env.execute(command, bounded_capture=True)
            ms = (perf_counter_ns() - start) / 1e6
            if native and snapshot.stat().st_ino != before:
                raise RuntimeError(f"unexpected Bash fallback: {command}")
            if result["returncode"] or not result.get("pipeline_status") or not result.get("output"):
                raise RuntimeError(f"invalid result: {command}")
            return ms, (result["output"], result["pipeline_status"], result["cwd"])

        print(f"{runs} pairs, median ms | Bash | Bash + Mash | speedup")
        for command in CASES:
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
            print(f"{command} | {bash:.2f} | {mash:.2f} | {bash / mash:.2f}x")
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
