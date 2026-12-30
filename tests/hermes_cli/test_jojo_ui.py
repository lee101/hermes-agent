"""The accelerated classic UI must agree with prompt_toolkit's display policy."""
import random
import string

import pytest
from prompt_toolkit.formatted_text import ANSI, fragment_list_width, to_formatted_text
from prompt_toolkit.utils import get_cwidth

from hermes_cli import cli_render as render
from hermes_cli.jojo_ui import native


def test_control_sequences_and_unicode_fall_back(monkeypatch):
    for line in ("\x1b[3Ctab", "\x01\x1b[31m\x02foo", "\x1b]link\x07", "a\x00b", "x\x1b[", "中é🙂"):
        assert native.width(line, 1) is None
        width = fragment_list_width(to_formatted_text(ANSI(line)))
        assert render._line_rows(line, 2) == max(1, (width + 1) // 2)
    monkeypatch.setattr(native, "_kernel", lambda: None)
    assert render._line_rows("\x1b[31m" + "x" * 130 + "\x1b[m", 60) == 3
    assert render._clip_cells("A中🙂B", 4) == "A中…"
    assert render._clip_cells("abc", 0) == "…"
    assert render._wrap_panel_text("a" * 200, 80) == ["a" * 200]


def test_native_cell_scan():
    if not native.available():
        pytest.skip("build cells_v1.so for native comparison")
    rng = random.Random(441)
    palette = ["\x1b[0m", "\x1b[38;2;91;49;183m", "\x1b[1;4;31m", "\x1b[m"]
    for n in [0, 1, 7, 8, 15, 16, 17, 31, 32, 33, 63, 64, 65, 127, 128, 129, 512, 4096]:
        raw = "".join(rng.choices(string.ascii_letters + string.digits + " /.", k=n))
        line = raw + rng.choice(palette) + raw + rng.choice(palette) + raw
        expected = fragment_list_width(to_formatted_text(ANSI(line)))
        assert native.width(raw) == get_cwidth(raw)
        assert native.width(line, 1) == expected
        assert render._line_rows(line, 41) == max(1, (expected + 40) // 41)
        assert native.width(raw + "\r\n\t" + raw, 2) == 2 * n
        for ch in ("\x00", "\x1b", "\x7f", "中"):
            text = raw + ch + raw
            assert native.width(text, 2) is None
            assert render._needs_cell_wrap(text) == (get_cwidth(ch) != 1)
    assert native.width("a" * ((1 << 20) + 1)) is None
