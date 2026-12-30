"""Compare Jojo with this checkout's installed Hermes, without inherited user credentials."""
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

from fixture import ANSWER, CONTENTS, PROMPT, provider

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HERMES = ROOT / ".venv/bin/hermes"
JOJO = ROOT / "jojo"
BASE = "a3c846e88d970f95681a106d940b61f36d0730fe"
COMMANDS = [
    ["--help"], ["--version"], ["chat", "--help"], ["tools", "--help"],
    ["gateway", "--help"], ["--jojo-invalid-option"],
]


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def execute(program, args, cwd):
    bindir = HERMES.parent if program == JOJO else program.parent
    env = {
        "PATH": f"{bindir}:/usr/bin:/bin", "HOME": str(cwd),
        "HERMES_HOME": str(cwd / ".hermes"), "HERMES_PYTHON": str(bindir / "python"),
        "NO_PROXY": "127.0.0.1", "LANG": "C.UTF-8", "TERM": "dumb", "NO_COLOR": "1",
    }
    res = subprocess.run([program, *args], cwd=cwd, env=env, capture_output=True, timeout=90, check=False)
    return res.returncode, res.stdout, res.stderr


def task(program):
    with tempfile.TemporaryDirectory() as work, provider() as server:
        cwd = Path(work)
        profile = cwd / ".hermes"
        profile.mkdir()
        (profile / "config.yaml").write_text(json.dumps({
            "model": {"default": "jojo-fixture", "provider": "custom",
                      "base_url": f"http://127.0.0.1:{server.server_port}/v1"},
            "gateway": {"unmanaged_idle_exit_seconds": 2},
        }))
        (cwd / "release.txt").write_text(CONTENTS)
        try:
            result = execute(program, ["--ignore-rules", "-m", "jojo-fixture", "-t", "file",
                                       "--usage-file", "usage.json", "-z", PROMPT], cwd)
            check(result[0] == 0 and result[1].decode().strip() == ANSWER,
                  f"{program.name}: one-shot failed ({result[0]}); steps={server.steps}")
            check(server.steps == ["read_file", "answer"] and not server.errors, "unexpected model calls")
            usage = json.loads((cwd / "usage.json").read_text())
            check(usage["completed"] and usage["api_calls"] == 2 and not usage["failed"], "bad usage report")
            usage.pop("session_id")
            return result, usage
        finally:
            for _ in range(120):
                if not (profile / "gateway.pid").exists():
                    break
                time.sleep(0.25)
            check(not (profile / "gateway.pid").exists(), "temporary gateway did not exit")


def compare_upstream(checkout, result, usage):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=checkout).strip()

    check(git("rev-parse", "HEAD").decode() == BASE, "expected the pinned upstream commit")
    check(not git("status", "--porcelain"), "upstream worktree is not clean")
    program = checkout.resolve() / ".venv/bin/hermes"
    with tempfile.TemporaryDirectory() as tmp:
        for args in COMMANDS:
            if args == ["--version"]:
                continue  # embeds the checkout path and git revision
            check(execute(program, args, Path(tmp)) == execute(JOJO, args, Path(tmp)),
                  f"upstream differed: {args}")
    check(task(program) == (result, usage), "upstream task or usage differed")
    return {"revision": BASE, "commands_except_version": True, "file_task": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream-dir", type=Path, help="clean upstream checkout with its own .venv")
    args = parser.parse_args()
    baseline = args.upstream_dir
    upstream = subprocess.check_output(["git", "show", BASE + ":hermes"], cwd=ROOT)
    check(upstream == (ROOT / "hermes").read_bytes(), "upstream launcher changed")
    report = {"base": BASE, "hermes_sha256": hashlib.sha256(upstream).hexdigest(), "commands": []}
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp)
        code, stdout, _ = execute(JOJO, ["--jojo-status", "--require-native"], cwd)
        check(code == 0, "build the native overlay first")
        report["native"] = stdout.decode().splitlines()
        for args in COMMANDS:
            reference = execute(HERMES, args, cwd)
            actual = execute(JOJO, args, cwd)
            check(reference == actual, f"stdout/stderr/exit mismatch: {args}")
            check((actual[0] != 0) == (args == COMMANDS[-1]), f"unexpected exit: {args}")
            report["commands"].append({"args": args, "exit": actual[0]})
            print("matched", *args, flush=True)
    original = task(HERMES)
    result, usage = task(JOJO)
    check(original == (result, usage), "one-shot output or usage differed")
    report["task"] = {"question": PROMPT, "file": CONTENTS, "answer": result[1].decode().strip(),
                      "exit": result[0], "usage": {key: usage[key] for key in (
                          "model", "api_calls", "input_tokens", "output_tokens", "completed")}}
    if baseline:
        report["upstream"] = compare_upstream(baseline, result, usage)
    (HERE / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    print("matched read_file, final answer, exit, stderr and usage except session_id")


if __name__ == "__main__":
    main()
