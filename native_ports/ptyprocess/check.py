"""Compare native POSIX which against installed ptyprocess.util.which."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from ptyprocess.util import which


def main(driver: str) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d1 = Path(tmp) / "bin1"
        d2 = Path(tmp) / "bin2"
        d1.mkdir()
        d2.mkdir()
        exec1 = d1 / "tool_a"
        exec1.write_text("#!/bin/sh\n")
        exec1.chmod(0o755)
        noexec = d1 / "tool_b"
        noexec.write_text("not exec")
        noexec.chmod(0o644)
        exec2 = d2 / "tool_b"
        exec2.write_text("#!/bin/sh\n")
        exec2.chmod(0o755)
        sub = d1 / "subdir"
        sub.mkdir()
        path_val = f"{d1}:{d2}:/usr/bin:/bin"
        cases = [
            ("tool_a", path_val),
            ("tool_b", path_val),
            ("subdir", path_val),
            ("nonexistent_jojo_bin_xyz", path_val),
            ("sh", path_val),
            (str(exec1), path_val),
            (str(noexec), path_val),
            (str(sub), path_val),
            ("tool_a", ""),
            ("", path_val),
        ]
        args = []
        expected = []
        for cmd, p in cases:
            args.extend([cmd, p])
            r = which(cmd, path=p)
            expected.append(r if r is not None else "NONE")
        actual = subprocess.check_output([driver, *args], text=True, timeout=10).splitlines()
        if actual != expected:
            for idx, (a, e) in enumerate(zip(actual, expected)):
                if a != e:
                    raise SystemExit(f"ptyprocess mismatch at {idx} ({cases[idx]}): {a!r} != {e!r}")
            raise SystemExit("ptyprocess count mismatch")
        print(f"ptyprocess: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
