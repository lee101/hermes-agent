"""Differential checks for whole-word wrapping in the transcript."""
import random

import pytest

from hermes_cli import cli_modern_layout as layout
from hermes_cli.jojo_ui import native


def test_no_kernel_and_unsupported_rows(monkeypatch):
    for text in ("", " leading", "a\tb", "x\x00y", "\x1b[0m", "x\x7f", "wide 字", "x" * 1048577):
        assert native.wrap_ascii(text, 3, 4) is None
    monkeypatch.setattr(native, "_wrap_kernel", lambda: None)
    assert layout.wrap_prose("- " + "word " * 30, 6) == ["- word"] + ["  word"] * 29


def test_native_and_reference_rows_agree(monkeypatch):
    if not native.available():
        pytest.skip("build cells_v1.so for native comparison")
    assert native.wrap_ascii("abc    def  ghi jkl   ", 10, 6) == ["abc    def", "ghi", "jkl"]
    rng = random.Random(719)
    rows = []
    for prefix in ("", "> ", "- ", "  1. ", "> > - "):
        for width in (1, 8, 16, 31, 64, 129, 512):
            text = prefix + "".join(
                "x" * rng.randint(1, 33) + " " * rng.randint(1, 5) for _ in range(32)
            )
            rows.append((text, width, layout.wrap_prose(text, width)))
    monkeypatch.setattr(native, "_wrap_kernel", lambda: None)
    for text, width, actual in rows:
        assert actual == layout.wrap_prose(text, width)
