"""Submitted-message previews must render exactly as with Rich alone."""
import ctypes
import random

import pytest
from rich.markup import escape

from hermes_cli.jojo_ui import markup, native


def test_markup_opt_in_and_fallback(monkeypatch):
    sample = "[red]literal[/]\\"
    monkeypatch.delenv("JOJO_NATIVE_MARKUP", raising=False)
    monkeypatch.setattr(native, "_markup_kernel", lambda: pytest.fail("unexpected load"))
    assert markup.escape(sample) == escape(sample)
    monkeypatch.setenv("JOJO_NATIVE_MARKUP", "1")
    monkeypatch.setattr(native, "_markup_kernel", lambda: None)
    assert markup.escape(sample) == escape(sample)
    monkeypatch.setattr(native, "_markup_kernel", lambda: lambda *_: -1)
    for text in [sample, "孤\ud800", "🙂" * 262145]:
        assert markup.escape(text) == escape(text)


@pytest.fixture
def kernel():
    fn = native._markup_kernel()
    if fn is None:
        pytest.skip("build markup_v1.so for native preview comparisons")
    return fn


def test_markup_abi_and_text(kernel):
    buf = ctypes.create_string_buffer(b"guard")
    assert kernel(b"[a]", 3, buf, 2) == -1
    assert buf.value == b"guard"
    assert kernel(None, 1, buf, len(buf)) == -1
    assert kernel(b"x", 1, None, 2) == -1
    assert native.escape_markup("x" * (1 << 20)) == "x" * (1 << 20)
    assert native.escape_markup("x" * ((1 << 20) + 1)) is None
    rng = random.Random(370)
    atoms = ["[", "]", "\\", "[red]", "[#abc]", "[/]", "[@x]", "[A]", "雪🙂", "\x00", "\n"]
    for _ in range(512):
        sample = "".join(rng.choices(atoms, k=rng.randrange(60)))
        assert native.escape_markup(sample) == escape(sample)


@pytest.mark.parametrize("modern", [True, False])
@pytest.mark.parametrize("text", ["雪 [red]x[/]\\", "[a]\nb\nc\nd\ne\n[bold]🙂[/]"])
def test_preview_dispatch_matches_hermes(kernel, monkeypatch, modern, text):
    import cli
    from hermes_cli import cli_modern_layout

    session = cli.HermesCLI.__new__(cli.HermesCLI)
    session._modern_layout = modern
    session.show_timestamps = False
    output = []
    monkeypatch.setattr(cli, "_cprint", output.append)
    monkeypatch.setattr(cli_modern_layout, "_GAP_PENDING", False)
    monkeypatch.delenv("JOJO_NATIVE_MARKUP", raising=False)
    session._print_user_message_preview(text)
    expected = output.copy()
    output.clear()
    seen = []

    def dispatch(data, n, out, capacity):
        seen.append(data)
        return kernel(data, n, out, capacity)

    monkeypatch.setenv("JOJO_NATIVE_MARKUP", "1")
    monkeypatch.setattr(native, "_markup_kernel", lambda: dispatch)
    monkeypatch.setattr(markup, "_rich_escape", lambda _: pytest.fail("unexpected Python fallback"))
    session._print_user_message_preview(text)
    assert text.splitlines()[0].encode() in seen
    assert expected and output == expected
