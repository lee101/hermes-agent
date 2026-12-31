"""Mash executes only approved foreground work inside the normal shell session."""
import os
from pathlib import Path

import pytest

from terminal_backends.local import LocalEnvironment
from tests.tools._child_env_fixtures import child_env as _isolated_child_env


pytestmark = pytest.mark.platforms("linux")
_REAL_MASH = os.environ.get("JOJO_TEST_MASH")


@pytest.fixture
def shell(_isolated_child_env, monkeypatch):
    root = _isolated_child_env
    monkeypatch.setenv("TERMINAL_TEMP_DIR", str(root))
    env = LocalEnvironment(cwd=str(root), timeout=15)
    try:
        yield env
    finally:
        env.cleanup()


def _install(root, monkeypatch, script):
    exe = root / "mash 'test'"
    exe.write_text("#!/usr/bin/env bash\n" + script, encoding="utf-8")
    exe.chmod(0o700)
    monkeypatch.setenv("JOJO_MASH", str(exe))
    return exe


def test_only_local_foreground_candidates(shell, monkeypatch):
    root = Path(shell.cwd)
    (root / "data").write_text("original\n")
    _install(root, monkeypatch, """
[[ $# == 1 && $1 == --session-v1 && $MASH_EXPRESSION == "cat data | head -1" ]] || exit 42
printf 'native\\n\\n%s0 0%s\\n' "$MASH_PIPE_MARKER" "$MASH_PIPE_MARKER"
""")
    command = "cat data | head -1"
    result = shell.execute(command, bounded_capture=True)
    assert result["output"] == "native\n"
    assert result["pipeline_status"] == [0, 0]
    assert result["cwd"] == str(root)
    assert shell.execute(command)["output"] == "original\n"
    assert shell.execute(command, bounded_capture=True, stdin_data="ignored")["output"] == "original\n"
    assert shell.execute("cat data > saved", bounded_capture=True)["returncode"] == 0
    assert (root / "saved").read_text() == "original\n"
    assert shell.execute("echo hi && cat $PWD/data", bounded_capture=True)["output"] == "hi\noriginal\n"
    for command in (
        'cat "$(printf data)"', "cat d*ta", "cat data | command head -1",
        "cat data | (head -1)", "cat data 2>/dev/null", "cat data # comment",
        "cat data && : > saved", 'cat "$PWD/data"', "cat data\ntrue",
    ):
        got = shell.execute(command, bounded_capture=True)
        assert (got["returncode"], got["output"]) == (0, "original\n"), command
    for path in ("", "mash", str(root / "missing")):
        monkeypatch.setenv("JOJO_MASH", path)
        assert shell.execute(command, bounded_capture=True)["output"] == "original\n"


def test_native_miss_uses_existing_shell_and_never_replays_failures(shell, monkeypatch):
    root = Path(shell.cwd)
    (root / "data").write_text("foo\n")
    _install(root, monkeypatch, "exit 125\n")
    got = shell.execute("echo once && grep '^foo' data", bounded_capture=True)
    assert (got["returncode"], got["output"]) == (0, "once\nfoo\n")
    _install(root, monkeypatch, "echo attempted; exit 1\n")
    failed = shell.execute("cat data", bounded_capture=True)
    assert failed["output"] == "attempted\n"
    assert failed["returncode"] == 1
    for status in (2, 126, 127, 137):
        _install(root, monkeypatch, f"echo attempted; exit {status}\n")
        got = shell.execute("cat data", bounded_capture=True)
        assert (got["returncode"], got["output"]) == (status, "attempted\n")


@pytest.mark.parametrize(("setup", "command", "output", "status"), [
    ("cat() { echo from-function; }", "cat data", "from-function\n", 0),
    ("shopt -s expand_aliases; alias cat='echo alias'", "cat data", "alias data\n", 0),
    ("set -o pipefail", "grep absent data | wc -l", "0\n", 1),
    ("sort() { echo custom; }", "cat data | sort", "custom\n", 0),
    ("export MASH_EXPRESSION=reserved", "cat data", "original\n", 0),
    ("export __hermes_mash_rc=reserved", "cat data", "original\n", 0),
])
def test_shell_overrides_stay_in_bash(shell, monkeypatch, setup, command, output, status):
    root = Path(shell.cwd)
    (root / "data").write_text("original\n")
    _install(root, monkeypatch, "echo unexpected; exit 42\n")
    with Path(shell._snapshot_path).open("a") as snapshot:
        snapshot.write(f"\n{setup}\n")
    got = shell.execute(command, bounded_capture=True)
    assert (got["returncode"], got["output"]) == (status, output)


@pytest.mark.skipif(not _REAL_MASH, reason="set JOJO_TEST_MASH to a Mash session-v1 executable")
def test_real_mash_session(shell, monkeypatch):
    root = Path(shell.cwd)
    sub = root / "next"
    sub.mkdir()
    (sub / "rows").write_text("1:tea\n1:tea\n2:coffee\n")
    monkeypatch.setenv("JOJO_MASH", _REAL_MASH)

    def run(command):
        return shell.execute(command, bounded_capture=True)

    assert run("cd next && export JOJO_TEST_VALUE=retained")["returncode"] == 0
    snapshot = Path(shell._snapshot_path)
    before = snapshot.stat().st_ino
    got = run("sed -n '1,3p' rows | cut -d: -f2 | tr a-z A-Z | uniq")
    assert (got["returncode"], got["output"]) == (0, "TEA\nCOFFEE\n")
    assert got["pipeline_status"] == [0, 0, 0, 0]
    assert got["cwd"] == str(sub)
    assert run("grep missing rows | wc -l")["pipeline_status"] == [1, 0]
    assert run("cat rows | grep missing")["returncode"] == 1
    assert run("false | cat")["pipeline_status"] == [1, 0]
    assert snapshot.stat().st_ino == before
    for command, expected in (
        ("awk -F: '{print $2}' rows | sort -u", "coffee\ntea\n"),
        (r"printf '%s\n' dog cat | sort | head -1", "cat\n"),
        ("[ -s rows ] && rg -n '^1|coffee$' rows | tail -1", "3:2:coffee\n"),
        ("test -f rows && sed -n '1p;3p' rows", "1:tea\n2:coffee\n"),
        ("wc -l < rows", "3\n"),
        ("seq 100 | tail -2", "99\n100\n"),
        ("basename src/file.py .py; dirname src/file.py", "file\nsrc\n"),
        ("! grep -q missing rows && echo ok", "ok\n"),
        ("echo 'a; b && c | d' | grep -F '&&'", "a; b && c | d\n"),
    ):
        got = run(command)
        assert (got["returncode"], got["output"]) == (0, expected), command
        assert snapshot.stat().st_ino == before, command
    assert run("echo once && sed -n '/^2/p' rows")["output"] == "once\n2:coffee\n"
    assert run("echo once; sort -n rows | head -1")["output"] == "once\n1:tea\n"
    assert run("echo once; awk 'BEGIN {print 7}'")["output"] == "once\n7\n"
    assert run("printf '%s' retained > saved")["returncode"] == 0
    assert run("cat saved")["output"] == "retained"
    assert run('echo "$JOJO_TEST_VALUE"')["output"] == "retained\n"
