"""Regenerate the numeric phase graph using the standalone py2mojo fork."""
from pathlib import Path

from py2mojo._backend.transpile import PRELUDE
from py2mojo.kernels import emit_kernel


if __name__ == "__main__":
    source = Path(__file__).with_name("policy.py")
    generated = emit_kernel(source.read_text(), "advance").removeprefix(PRELUDE)
    source.with_suffix(".mojo").write_text(
        "# Generated from policy.py by generate.py; do not edit.\n" + generated
    )
