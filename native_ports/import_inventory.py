"""Offline import snapshot, not evidence of package use, replacement or removability."""

import json
import runpy
import subprocess
import sys
import tempfile
from importlib.metadata import distribution
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Keep reporting tools, metadata imports and the graph audit out of the measured process.
PROBE = r'''
import sys

def offline(event, args):
    if event in {"socket.connect", "socket.bind", "socket.getaddrinfo", "socket.sendto",
                 "socket.gethostbyname", "subprocess.Popen", "os.system"}:
        raise PermissionError("offline import probe: " + event)

def origins():
    return {m.__file__ for m in sys.modules.copy().values() if getattr(m, "__file__", None)}

sys.addaudithook(offline)
sys.path.insert(0, sys.argv[1])
baseline = origins()
from agent import chat_completion_helpers as chat
loaded = origins()
event = 'event: error\ndata: {"error":{"status":429,"message":"probe"}}\n\n'
error = chat._provider_stream_error_from_text(event, "error")
if not error or error.status_code != 429 or error.body["error"]["message"] != "probe":
    raise RuntimeError("provider error JSON probe failed")
exercised = origins()
import json
print(json.dumps({"baseline": sorted(baseline), "import": sorted(loaded - baseline),
                  "call": sorted(exercised - loaded - baseline),
                  "loads": chat.json.loads.__module__ + "." + chat.json.loads.__name__,
                  "scanner": type(chat.json._default_decoder.scan_once).__module__}))
'''


def main() -> None:
    with tempfile.TemporaryDirectory() as home:
        env = {"HOME": home, "HERMES_HOME": home + "/profile", "PATH": "/usr/bin:/bin"}

        def isolated(*args: str) -> dict:
            output = subprocess.check_output(
                [sys.executable, "-I", "-B", *args], cwd=home, env=env, timeout=60
            )
            return json.loads(output)

        core = isolated(str(ROOT / "scripts/jojo_deps.py"), "--json")["python_core"]
        probe = isolated("-c", PROBE, str(ROOT))
    targets = runpy.run_path(str(ROOT / "native_ports/wave.py"))["TARGETS"]
    phases = {phase: set(probe[phase]) for phase in ("baseline", "import", "call")}
    groups = {}
    hints = []
    for name in sorted(core["packages"]):
        stage = "missing"
        if name not in core["missing"]:
            # Exact file ownership avoids false positives for shared namespaces.
            records = distribution(name).files
            if records:
                files = {str(record.locate()) for record in records}
                stage = next((p for p, paths in phases.items() if files & paths), "not observed")
            else:
                stage = "no file manifest"
        scope = "direct" if name in core["direct"] else "transitive"
        slice_state = "registered" if name in targets else "remaining"
        groups.setdefault((stage, slice_state, scope), []).append(name)
        sibling = ROOT.parent / ("mojo-" + name) / "src"
        if any(sibling.rglob("*.mojo")):
            hints.append(name)

    print(f"Python {core['python']} ({core['platform']}), {len(core['packages'])} core distributions")
    print(f"Provider SSE 429: {probe['loads']}, scanner module {probe['scanner']}")
    print("First observed file per distribution:")
    for phase in phases:
        count = sum(len(names) for key, names in groups.items() if key[0] == phase)
        print(f"  {phase}: {count}")
    for key, names in sorted(groups.items()):
        print(f"{' / '.join(key)} ({len(names)}): {', '.join(names)}")
    print(f"../mojo-<name>/src Mojo source hints ({len(hints)}): {', '.join(hints)}")
    print("One offline path only. Imports do not prove helper use; absence does not justify removal.")


if __name__ == "__main__":
    main()
