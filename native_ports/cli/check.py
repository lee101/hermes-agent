"""Compare Hermes logs and provider events with a locked-down Jojo ELF."""
import json
import os
import random
import re
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIN = Path(__file__).with_name("jojo-native").resolve()
GUARD = ROOT.parent / "games/tools/autodev/landlock_exec.py"
REFERENCE = """
from hermes_cli.logs import tail_log
import sys
tail_log(sys.argv[1], num_lines=int(sys.argv[2]))
"""
PROFILE_REFERENCE = """
from argparse import Namespace
from hermes_cli.main import cmd_logs
cmd_logs(Namespace(log_name="errors", lines=1))
"""
EVENT_REFERENCE = """
import json, sys
from agent import chat_completion_helpers as chat
from agent.jojo_stream import native
native._kernel = lambda: None
json.dump([chat._parse_provider_sse_events(text) for text in json.load(sys.stdin)], sys.stdout)
"""


def replay_cases() -> list[list[bytes]]:
    # Neither CRLF nor a UTF-8 scalar is guaranteed to fit in one provider chunk.
    edge = ("event:\r\n\r\n: HTTP_STATUS/429\r\nstatus: 503\nstatus: 401\n"
            "data:\ndata:  🚀\u2028\u2028data:").encode()
    split = edge.index(b"\r") + 1
    rocket = edge.index("🚀".encode()) + 2
    cases = [
        [edge[:split], edge[split:rocket], edge[rocket:]],
        [b"data: a\r", b"\ndata: b"],
        [Path(__file__).with_name("provider.sse").read_bytes()],
        [b""], [b"event:"], [b"event: x\nevent:\ndata:"],
        [b"event: error\n: x401 y500_ 599!\nstatus: 400\n\n"],
        [b"status_code: 503\nhttp_status: 400\nSTATUS: 404\nstatus: 302"],
        [b"data: \x00\t\"\\\nfoo\nfoo:  next\n:\n\n\n"],
        [b"\n" * 8191 + b"data: last"],
        [b"data: " + b"x" * (262144 - 6)],
    ]
    rng = random.Random(941)
    for _ in range(30):
        lines = ["", ": hint", ": HTTP_STATUS/503", "data: é", "DATA:  x:y",
                 "event: error", "event:", "data:", "id: 42", "status: 404", "foo"]
        raw = "".join(rng.choice(lines) + rng.choice(["\r", "\n", "\r\n", "\u0085", "\u2029"])
                      for _ in range(40)).encode()
        cut = rng.randrange(len(raw))
        cases.append([raw[:cut], raw[cut:]])
    return cases


def runtime_files(executable: Path) -> list[Path]:
    output = subprocess.check_output(["ldd", executable], text=True, timeout=10)
    if "not found" in output or re.search(r"lib(python|node)", output):
        raise RuntimeError(output)
    return [Path(s) for s in re.findall(r"(/[^ \n]+) \(0x", output)]


def check(home: Path) -> None:
    root = home / "sample profile"
    logs = root / "logs"
    logs.mkdir(parents=True)
    env = {"HOME": str(home), "HERMES_HOME": str(root), "PATH": "/nonexistent"}
    restrict = runpy.run_path(str(GUARD))["restrict"]
    runtime = [BIN, *runtime_files(BIN), Path("/proc/cpuinfo")]
    allowed = [*runtime, logs]
    launcher = [ROOT / "jojo"]
    for tool in map(Path, ("/bin/sh", "/usr/bin/dirname", "/usr/bin/realpath")):
        launcher.extend([tool, *runtime_files(tool)])

    def lock() -> None:
        restrict(allowed, [])

    def lock_launcher() -> None:
        restrict(allowed + launcher, [])

    def invoke(command: list, *, native: bool = False, environment: dict | None = None) -> tuple:
        proc = subprocess.run(command, env=env if environment is None else environment,
                              cwd=home, capture_output=True, timeout=15,
                              preexec_fn=lock if native else None)
        return proc.returncode, proc.stdout, proc.stderr

    def check_launcher(args: list[str], environment: dict, expected: tuple) -> None:
        wrapped = subprocess.run([ROOT / "jojo", "--jojo-native", *args],
                                 env={**environment, "PATH": "/usr/bin:/bin"}, cwd=home,
                                 preexec_fn=lock_launcher, capture_output=True, timeout=10)
        if (wrapped.returncode, wrapped.stdout, wrapped.stderr) != expected:
            raise AssertionError(("launcher mismatch", wrapped.stderr[:200]))

    for interpreter in (sys.executable, "/usr/bin/python3", "/usr/bin/node"):
        if Path(interpreter).exists():
            try:
                invoke([interpreter, "--version"], native=True)
            except PermissionError:
                continue
            raise AssertionError(f"Landlock allowed {interpreter}")

    if sys.argv[1:] != ["--rejection-only"]:
        runpy.run_path(str(BIN.with_name("completion_cases.py")))["check_completion"](
            BIN, home, logs, env, invoke, check_launcher)
        if sys.argv[1:] == ["--completion-only"]:
            return
    runpy.run_path(str(BIN.with_name("rejection_cases.py")))["check_rejection"](
        BIN, home, logs, env, invoke, check_launcher)
    if sys.argv[1:] == ["--rejection-only"]:
        return
    runpy.run_path(str(BIN.with_name("request_cases.py")))["check_request"](
        BIN, home, env, invoke, check_launcher)

    cases = [
        ("errors", 2, b"zero\none\ntwo\n"),
        ("agent", 50, b""),
        ("gui", 2, "first\nsnow \u2603\nlast".encode()),
        ("gateway", 3, b"\xef\xbb\xbfabc\r\n\r\nbad\xff\r"),
        ("desktop", 1, b"one\ntwo\n\n"),
        ("mcp", 1, b"last without LF"),
        ("errors", 1, b"a" * 1_048_575 + b"\n"),
        ("errors", 3, b"x\n" * 530000 + b" \n\nok\r\nend"),
        ("errors", 2, b"x\n" * 530000 + b"b" * 18000 + b"\nlast\n"),
        ("errors", 2, None),
    ]
    for name, n, payload in cases:
        path = logs / ("mcp-stderr.log" if name == "mcp" else name + ".log")
        if payload is None:
            path.unlink()
        else:
            path.write_bytes(payload)
        ref = invoke([sys.executable, "-I", "-c", REFERENCE, name, str(n)])
        args = ["logs"] if name == "agent" else ["logs", name, "-n", str(n)]
        actual = invoke([BIN, *args], native=True)
        if ref[0] != int(payload is None) or ref != actual:
            raise AssertionError((name, n, ref[0], ref[1][:100], ref[2][:200],
                                  actual[0], actual[1][:100], actual[2][:200]))
        if payload == b"zero\none\ntwo\n":
            check_launcher(args, env, ref)
    for args in (["chat"], ["logs", "../agent"], ["logs", "-f"], ["logs", "-n", "0"],
                 ["logs", "-n", "9" * 100], ["logs", "update"]):
        if invoke([BIN, *args], native=True)[0] != 2:
            raise AssertionError(args)
    print(f"{len(cases)} Hermes comparisons, launcher and rejection checks passed under Linux", flush=True)

    # Import Hermes' real CLI with logs argv: tail_log alone bypasses sticky selection.
    args = ["logs", "errors", "-n", "1"]
    profiles = [
        # selector, explicit home relative to HOME, suffix, expected log
        (None, None, "", "default"),
        (b"  \n", None, "", "default"),
        (b"default\n", None, "", "default"),
        (b"\xef\xbb\xbf Work_2-A \r\n", None, "", "named"),
        (b"work_2-a", None, "-dev", "named"),
        (b"work_2-a", "", "", "named"),
        (b"work_2-a", "custom", "", "custom"),
        (b"missing", ".hermes/profiles/pinned", "", "pinned"),
        (b"missing", None, "", None),
        (b"ghost", None, "", None),
        (b"deleted", None, "", None),
        (b"../custom", None, "", None),
        (b"sudo", None, "", None),
        (b"a" * 65, None, "", None),
    ]
    for index, (selector, override, suffix, expected) in enumerate(profiles):
        allowed = runtime.copy()
        base = home / f"fixture-{index}"
        default = base / (".hermes" + suffix)
        named = default / "profiles"
        fixture = {"HOME": str(base), "PATH": "/nonexistent"}
        if suffix:
            fixture["HERMES_DATA_DIR_SUFFIX"] = suffix
        if override is not None:
            fixture["HERMES_HOME"] = str(base / override) if override else ""
        for folder, tag in ((default, "default"), (named / "work_2-a", "named"),
                            (base / "custom", "custom"), (named / "pinned", "pinned"),
                            (named / "ghost", "ghost"), (named / "deleted", "deleted")):
            folder_logs = folder / "logs"
            folder_logs.mkdir(parents=True)
            (folder_logs / "errors.log").write_text(f"old\n{tag}\n")
            allowed.append(folder_logs)
            if folder.parent == named and tag != "ghost":
                (folder / "SOUL.md").touch()
        (named / ".deleted").mkdir()
        (named / ".deleted/deleted").touch()
        if selector is not None:
            marker = default / "active_profile"
            marker.write_bytes(selector)
            allowed.append(marker)
        actual = invoke([BIN, *args], native=True, environment=fixture)
        if override is None and expected == "named":
            check_launcher(args, fixture, actual)
        ref = invoke([sys.executable, "-I", "-c", PROFILE_REFERENCE, *args], environment=fixture)
        # Hermes may emit a pre-resolution fallback warning. Compare payload and exit,
        # not that warning or the wording of profile-manager diagnostics.
        if ref[:2] != actual[:2] or ref[0] != int(expected is None):
            raise AssertionError((index, ref, actual))
        if expected is None:
            if actual[1] or not actual[2].startswith(b"Error:") or b"Error:" not in ref[2]:
                raise AssertionError((index, ref, actual))
        elif actual[2] or not actual[1].endswith(f"\n{expected}\n".encode()):
            raise AssertionError((index, actual))

    # A malformed selector must never reveal the otherwise readable default log.
    default = home / ".hermes"
    (default / "logs").mkdir(parents=True)
    (default / "logs/errors.log").write_text("pinned\n")
    marker = default / "active_profile"
    allowed = [*runtime, default / "logs", marker]
    for invalid_selector in (b"\xff", b" " * 4097):
        marker.write_bytes(invalid_selector)
        rc, out, err = invoke([BIN, *args], native=True, environment={"HOME": str(home)})
        if rc != 1 or out or not err:
            raise AssertionError((rc, out, err))
    pinned = {"HOME": str(home), "HERMES_HOME": str(default)}
    if invoke([BIN, *args], native=True, environment=pinned) != (
            0, b"--- ~/.hermes/logs/errors.log (last 1) ---\npinned\n", b""):
        raise AssertionError("explicit home must bypass even its own selector")

    bad_envs = [{}, {"HOME": "relative"}, {"HOME": str(home), "HERMES_HOME": "../x"},
                {"HOME": str(home), "HERMES_HOME": "/tmp/../x"},
                {"HOME": str(home), "HERMES_DATA_DIR_SUFFIX": "/../../x"}]
    for invalid in bad_envs:
        rc, out, err = invoke([BIN, *args], native=True, environment=invalid)
        if rc != 1 or out or not err:
            raise AssertionError((invalid, rc, out, err))
    print(f"{len(profiles)} Hermes profile comparisons, sticky launcher, explicit pin, "
          f"2 malformed selectors and {len(bad_envs)} invalid environments passed")

    captures = home / "captures"
    captures.mkdir()
    allowed = [*runtime, captures]
    chunks = replay_cases()
    texts = [b"".join(parts).decode() for parts in chunks]
    oracle = subprocess.run([sys.executable, "-I", "-c", EVENT_REFERENCE], cwd=home, env=env,
                            input=json.dumps(texts).encode(), capture_output=True, timeout=30, check=True)
    events = json.loads(oracle.stdout)
    if len(events) != len(chunks) or events[1][0]["data"] != "a\nb" or len(events[1]) != 1:
        raise AssertionError("split CRLF must not introduce an event boundary")
    for index, parts in enumerate(chunks):
        files = []
        for j, payload in enumerate(parts):
            file = captures / f"part {j}"
            file.write_bytes(payload)
            files.append(str(file))
        args = ["replay", *files]
        actual = invoke([BIN, *args], native=True)
        if actual[0] or actual[2] or json.loads(actual[1]) != events[index]:
            raise AssertionError((index, actual[0], actual[1][:240], actual[2][:200]))
        if index in (0, 2):
            check_launcher(args, env, actual)
    invalid_file = captures / "invalid"
    for invalid in (b"\xff", b"\n" * 8193, b"x" * 262145, b"x" * 1048577,
                    "ΔΣ: x".encode(), "status: 4４４".encode()):
        invalid_file.write_bytes(invalid)
        rc, out, err = invoke([BIN, "replay", invalid_file], native=True)
        if rc != 2 or out or not err:
            raise AssertionError((rc, out[:100], err[:100]))
    print(f"{len(chunks)} Python provider comparisons, 2 replay launcher checks and 6 rejections passed")

    errors = runpy.run_path(str(BIN.with_name("error_cases.py")))
    samples = errors["cases"]()
    sample_file = BIN.with_name("provider.sse").read_bytes()
    samples.extend((reason, [sample_file]) for reason in ("error", "stop"))
    inputs = [[reason, b"".join(parts).decode()] for reason, parts in samples]
    oracle = subprocess.run([sys.executable, "-I", "-c", errors["REFERENCE"]],
                            cwd=home, env=env, input=json.dumps(inputs).encode(),
                            capture_output=True, timeout=30, check=True)
    expected = json.loads(oracle.stdout)
    for index, (reason, parts) in enumerate(samples):
        args = ["replay", "--finish-reason", reason]
        for number, part in enumerate(parts):
            path = captures / f"error {number}"
            path.write_bytes(part)
            args.append(str(path))
        actual = invoke([BIN, *args], native=True)
        if actual[0] or actual[2] or json.loads(actual[1]) != expected[index]:
            raise AssertionError((index, reason, expected[index], actual))
        if index >= len(samples) - 2:
            check_launcher(args, env, actual)
    print(f"{len(samples)} provider error comparisons and 2 launcher checks passed")
    retry = runpy.run_path(str(BIN.with_name("retry_cases.py")))
    retry["check_retry"](BIN, home, env, invoke, check_launcher)
    runpy.run_path(str(BIN.with_name("http_cases.py")))["check_http"](
        BIN, home, env, invoke, check_launcher, EVENT_REFERENCE, retry["REFERENCE"])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(Path(tmp))
