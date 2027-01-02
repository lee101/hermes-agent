"""Compare only the post-serialization step using Jinja's custom dumper."""
import json
import subprocess
import sys

from jinja2.utils import htmlsafe_json_dumps


def serialize(value: object) -> str:
    return json.dumps(value, ensure_ascii=False)


cases = [None, False, 0, "", "</script>", "<>&'", r"\u003c", "日\n🚀",
         {"a&b": ["'x'", '"', "<" * 4096]}, "".join(map(chr, range(128)))]
inputs = [serialize(value) for value in cases]
expected = "".join(f"{htmlsafe_json_dumps(value, dumps=serialize)}\n" for value in cases)
actual = subprocess.check_output([sys.argv[1], *inputs], timeout=10)
if actual != expected.encode():
    raise SystemExit("Jinja2 JSON escaping mismatch")
print(f"jinja2: {len(cases)} matched")
