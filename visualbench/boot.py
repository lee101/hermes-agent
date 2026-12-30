"""Fresh-process command and pre-chat latency. Does not launch a renderer."""
import argparse
import json
import os
from pathlib import Path
import statistics
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
PYTHON = str(ROOT / ".venv/bin/python")
DISPATCH = """
import sys
sys.argv[0] = "hermes"
from hermes_cli import main as cli
cli.cmd_chat = lambda args: print("dispatch", args.command, getattr(args, "tui", False))
cli.main()
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=3, choices=range(1, 21))
    runs = parser.parse_args().runs
    cases = {
        "tui_dispatch": [PYTHON, "-c", DISPATCH, "--tui"],
        "cli_dispatch": [PYTHON, "-c", DISPATCH, "--cli"],
        "help": ["./jojo", "--help"],
        "chat_help": ["./jojo", "chat", "--help"],
        "tui_help": ["./jojo", "--tui", "--help"],
        "version": ["./jojo", "--version"],
    }
    results = {}
    with tempfile.TemporaryDirectory() as home:
        env = dict(HOME=home, HERMES_HOME=home + "/.hermes", HERMES_PYTHON=PYTHON,
                   PATH=os.defpath, OPENBLAS_NUM_THREADS="1", CUDA_VISIBLE_DEVICES="")
        for name, argv in cases.items():
            samples = []
            for _ in range(runs):
                start = time.perf_counter()
                proc = subprocess.run(argv, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                      capture_output=True, check=True, timeout=45)
                samples.append(round((time.perf_counter() - start) * 1000, 2))
                if name.endswith("_dispatch"):
                    expected = b"dispatch None True" if name == "tui_dispatch" else b"dispatch None False"
                    if expected not in proc.stdout.splitlines():
                        raise RuntimeError(f"{name}: did not reach expected chat handler")
            results[name] = {"samples_ms": samples, "median_ms": statistics.median(samples)}
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
