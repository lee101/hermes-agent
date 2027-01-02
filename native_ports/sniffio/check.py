"""Compare native sniffio runtime precedence against installed sniffio."""
import asyncio
import subprocess
import sys

import sniffio
from sniffio._impl import current_async_library_cvar, thread_local


def probe_py(tl: str, cv: str, in_asyncio: bool) -> str:
    def run() -> str:
        prev_tl = thread_local.name
        tok = current_async_library_cvar.set(cv or None)
        thread_local.name = tl or None
        try:
            return "OK:" + sniffio.current_async_library()
        except sniffio.AsyncLibraryNotFoundError:
            return "ERR"
        finally:
            thread_local.name = prev_tl
            current_async_library_cvar.reset(tok)

    if in_asyncio:
        async def coro() -> str:
            return run()
        return asyncio.run(coro())
    return run()


def main(driver: str) -> None:
    cases = [
        ("", "", False),
        ("", "", True),
        ("trio", "", False),
        ("trio", "curio", True),
        ("", "trio", False),
        ("", "trio", True),
        ("curio", "", True),
    ]
    args = []
    expected = []
    for tl, cv, run_ai in cases:
        args.extend([tl, cv, "1" if run_ai else "0"])
        expected.append(probe_py(tl, cv, run_ai))
    actual = subprocess.check_output([driver, *args], text=True, timeout=10).splitlines()
    if actual != expected:
        raise SystemExit(f"sniffio mismatch: {actual} != {expected}")
    print(f"sniffio: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
