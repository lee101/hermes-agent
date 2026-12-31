"""Build or inspect Jojo's local Mojo extensions. Never invoked during a turn."""
import argparse
import ctypes
import gzip
import hashlib
import io
import re
import subprocess
import tarfile
import tempfile
from pathlib import Path

from agent.jojo_compression import native as compression
from agent.jojo_loop import native as turn
from agent.jojo_stream import native as stream
from hermes_cli.jojo_ui import native as ui
from terminal_backends.jojo_mash import configured_binary
from tools.jojo import native as catalog

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    "hermes_cli/jojo_ui/cells_v1.so": ("cells.mojo", "wrap.mojo"),
    "agent/jojo_loop/turn_v1.so": ("overlap.mojo", "policy.mojo"),
    "agent/jojo_stream/sse_v1.so": ("sse.mojo",),
    "agent/jojo_compression/budgets_v1.so": ("budgets.mojo",),
    "tools/jojo/catalog_v1.so": ("catalog.mojo", "english.mojo"),
}


def compile_library(target, parts, scratch, *, portable, code=None):
    dest = ROOT / target
    source = scratch / dest.with_suffix(".mojo").name
    if code is None:
        code = "\n".join((dest.parent / part).read_text(encoding="utf-8-sig") for part in parts)
    source.write_text(code, encoding="utf-8")
    library = scratch / dest.name
    flags = ["--target-triple", "x86_64-unknown-linux-gnu", "--target-cpu", "x86-64",
             "--target-features", "+sse2"] if portable else []
    subprocess.run(["mojo", "build", *flags, "--emit", "shared-lib", str(source),
                    "-o", str(library)], check=True, timeout=120)
    if portable:
        subprocess.run(["patchelf", "--remove-rpath", str(library)], check=True)
        # The linker ID covers compiler-local paths that were just stripped.
        subprocess.run(["objcopy", "--remove-section=.note.gnu.build-id", "--strip-debug",
                        str(library)], check=True)
        dynamic = subprocess.check_output(["readelf", "-d", str(library)])
        if any(field in dynamic for field in (b"(NEEDED)", b"(RUNPATH)", b"(RPATH)")):
            raise RuntimeError(f"Unexpected external dependency or loader path in {target}")
    handle = ctypes.CDLL(str(library))
    for name in re.findall(r'@export\("([a-z0-9_]+)"\)', code):
        getattr(handle, name)
    return library


def package(output: Path):
    """Build a reproducible Linux x86-64 overlay, never replacing the running libraries."""
    files = {name: (ROOT / name).read_bytes() for name in (
        "jojo", "hermes", "LICENSE", "tools/jojo/SNOWBALL-LICENSE"
    )}
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        for name, parts in TARGETS.items():
            files[name] = compile_library(name, parts, Path(scratch), portable=True).read_bytes()
        files["SHA256SUMS"] = "".join(
            f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
        ).encode()
        archive = Path(scratch) / "jojo.tar.gz"
        with gzip.GzipFile(archive, "wb", mtime=0) as gz, tarfile.open(fileobj=gz, mode="w") as tar:
            for name, data in sorted(files.items()):
                info = tarfile.TarInfo(name)
                info.size = len(data)
                info.mode = 0o755 if name in ("jojo", "hermes") else 0o644
                tar.addfile(info, io.BytesIO(data))
        with tarfile.open(archive, "r:gz") as tar:
            for name, data in files.items():
                member = tar.extractfile(name)
                if member is None or member.read() != data:
                    raise RuntimeError(f"Packaged bytes differ: {name}")
        archive.replace(output)
    print(hashlib.sha256(output.read_bytes()).hexdigest(), output)


def build():
    # Stage on the target filesystem. A compiler failure leaves every working
    # library untouched; rename instead of truncating a live mmap.
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".jojo-build-") as scratch:
        ready = [(compile_library(target, parts, Path(scratch), portable=False), ROOT / target)
                 for target, parts in TARGETS.items()]
        for library, dest in ready:
            library.replace(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--build", action="store_true")
    mode.add_argument("--package", type=Path, metavar="FILE.tar.gz",
                      help="build a Linux x86-64 overlay with patchelf and GNU binutils")
    parser.add_argument("--require-native", action="store_true")
    args = parser.parse_args()
    if args.package:
        if args.require_native:
            parser.error("--require-native checks the active checkout, not a release archive")
        package(args.package)
        return 0
    if args.build:
        build()
    kernels = catalog._kernels()
    checks = {
        "turn graph and overlap": turn.kernels() is not None,
        "provider SSE": stream._kernel() is not None,
        "Unicode SSE": stream._kernel() is not None and stream._kernel().wide is not None,
        "compaction budgets": compression.available(),
        "terminal cells": ui.available(),
        "catalog": kernels is not None,
        "catalog scoring": kernels is not None and kernels[3] is not None,
        "English stemming": kernels is not None and kernels[4] is not None,
    }
    for name, ready in checks.items():
        print(f"Jojo {name}: {'Mojo v1' if ready else 'Python fallback'}")
    print("Jojo local terminal: " + ("Mash configured + Bash fallback" if configured_binary() else "Bash"))
    return int((args.build or args.require_native) and not all(checks.values()))


if __name__ == "__main__":
    raise SystemExit(main())
