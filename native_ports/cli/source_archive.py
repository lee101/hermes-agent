"""Build a deterministic source-only distribution of the offline Jojo CLI."""
import gzip
import hashlib
import io
import json
import runpy
import sys
import tarfile
import tempfile
from pathlib import Path

CLI = Path(__file__).resolve().parent
PORTS = CLI.parent
ROOT = PORTS.parent
UJSON = ROOT.parent / "mojo-ujson"
PIN = {
    "src/ujson.mojo": "a99d8d8b42015197e3c1cbe2a0c1e2399796f14fd7978f60026069bbe5ef3d2c",
    "LICENSE": "a0286331ef925a71d87d042684393632ada3fbe872f05a91131c19347e4faf43",
}


def sources() -> dict[str, bytes]:
    files = {
        "LICENSE": (ROOT / "LICENSE").read_bytes(),
        "README.md": (CLI / "SOURCE.md").read_bytes(),
        "sse.mojo": (ROOT / "agent/jojo_stream/sse.mojo").read_bytes(),
    }
    for name in ("completion", "main", "payload", "provider", "replay", "request",
                 "response", "retry", "wire"):
        files[f"{name}.mojo"] = (CLI / f"{name}.mojo").read_bytes()
    for name in ("completion_cases.py", "completion.sse", "provider.http", "rejected.http"):
        files[name] = (CLI / name).read_bytes()
    for package in ("httpcore", "httpx", "websockets"):
        for module in ("__init__.mojo", "port.mojo"):
            files[f"{package}/{module}"] = (PORTS / package / module).read_bytes()
        notice = "LICENSE" if package == "websockets" else "LICENSE.md"
        files[f"{package}/{notice}"] = (PORTS / "notices" / package / notice).read_bytes()
    for name, digest in PIN.items():
        data = (UJSON / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"unexpected mojo-ujson {name}")
        files["ujson.mojo" if name.endswith(".mojo") else "LICENSE.ujson"] = data
    tests = runpy.run_path(str(CLI / "completion_cases.py"))
    with tempfile.TemporaryDirectory() as tmp:
        env = {"HOME": tmp, "HERMES_HOME": tmp, "PATH": "/nonexistent"}
        expected = tests["reference"](tests["cases"](), Path(tmp), env)
        files["expected.json"] = json.dumps(expected, separators=(",", ":")).encode()
    return files


def archive(target: Path) -> None:
    files = sources()
    with target.open("xb") as output, gzip.GzipFile(filename="", mode="wb", fileobj=output, mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w") as tar:
            for name, data in sorted(files.items()):
                info = tarfile.TarInfo("jojo-native/" + name)
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: source_archive.py OUTPUT.tar.gz")
    archive(Path(sys.argv[1]))
