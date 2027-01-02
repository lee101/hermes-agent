"""Compare complete binding records, including malformed-line recovery."""

from io import StringIO
from pathlib import Path
from random import Random
import sys

from dotenv.parser import parse_stream

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hermes_cli.jojo_dotenv import native_bindings


def cases():
    yield "export "
    yield "X= # comment\nX=#value\n"
    yield "bad key\r\nOK=1\r\n"
    yield "X='broken\nNEXT=a\n"
    yield "X='a\nb' bad\nNEXT=a\n"
    yield "\ufeffexport 'a b'=\"雪\\n🥝\" # note\nBARE\n"
    yield "A=\"\\a\\b\\f\\n\\r\\t\\v\\q\\'\\\\\"\n"
    yield "B='a\\'\\n\\\\'\n"
    rng = Random(45)
    fragments = ["export ", "foo", " ", "=", '"', "'", "\n", "\r", "\\",
                 "\\n", "#", "ab", "\u2003", "\r\n", "\x00", "☃"]
    for _ in range(40000):
        yield "".join(rng.choices(fragments, k=rng.randrange(40)))


if __name__ == "__main__":
    for count, text in enumerate(cases(), 1):
        actual = native_bindings(text)
        expected = list(parse_stream(StringIO(text)))
        if actual != expected:
            raise SystemExit(f"case {count}: {text!r}: {actual!r} != {expected!r}")
    print(f"{count} native binding comparisons passed")
