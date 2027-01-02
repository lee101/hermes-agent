"""Test generated code escaping; markdown-it-py also escapes double quotes."""
import itertools
import subprocess
import sys

from markdown.util import code_escape

reference = code_escape
if sys.argv[2:] == ["--markdown-it"]:
    from markdown_it.common.utils import escapeHtml as reference

cases = ["", "a\nb", "&amp;", "📚<日>", "<&>" * 4096]
cases.extend("".join(row) for row in itertools.product("<>&\"'é", repeat=3))
expected = "".join(reference(s) + "\n" for s in cases).encode()
if subprocess.check_output([sys.argv[1], *cases], timeout=10) != expected:
    raise SystemExit(f"{reference.__name__} mismatch")
print(f"{reference.__name__}: {len(cases)} matched")
