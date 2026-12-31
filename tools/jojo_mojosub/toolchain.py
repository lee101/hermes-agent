"""Jojo's session-scoped adapter for a local Mojo installation."""
import functools
import os
from pathlib import Path
import subprocess
import threading


class ToolchainError(RuntimeError):
    pass


_build_lock = threading.Lock()
_remaining = 16


def _run(*args: str, timeout: int) -> str:
    from ._config import COMPILER

    prefix = Path(COMPILER).parent.parent
    work = Path(__file__).resolve().parent / "_compiler"
    work.mkdir(exist_ok=True)
    # Stay in the supervised kernel process group. Don't pass RPC credentials,
    # project search paths, or the operator's compiler cache to this subprocess.
    env = {
        "HOME": str(work), "TMPDIR": str(work), "LANG": "C.UTF-8",
        "PATH": str(prefix / "bin") + os.pathsep + os.defpath,
        "MODULAR_HOME": str(prefix / "share/max"),
    }
    try:
        result = subprocess.run(
            [COMPILER, *args], cwd=work, env=env, timeout=timeout,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, errors="replace",
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ToolchainError(str(exc)) from exc
    if result.returncode:
        raise ToolchainError(result.stdout[:2000] or f"mojo exited {result.returncode}")
    return result.stdout.strip()


@functools.lru_cache(maxsize=1)
def mojo_version() -> str:
    return _run("--version", timeout=5)


def build_shared_lib(src_path: str, out_path: str, opt: int = 3) -> None:
    global _remaining
    with _build_lock:
        if not _remaining or os.path.getsize(src_path) > 256 * 1024:
            raise ToolchainError("session build limit or source size exceeded")
        _remaining -= 1
        _run("build", "--emit", "shared-lib", f"--optimization-level={opt}",
             src_path, "-o", out_path, timeout=60)
