"""Only the SDK's case-sensitive string coercion. No API calls."""
import subprocess
import sys

from openai._utils._utils import coerce_boolean

cases = ["", "true", "True", "TRUE", "1", "01", "on", "ON", "yes", "off",
         "false", "0", " true", "on\n", "trüe", "１", "1" * 4096]
expected = "".join(f"{coerce_boolean(s)}\n" for s in cases).encode()
if subprocess.check_output([sys.argv[1], *cases], timeout=10) != expected:
    raise SystemExit("OpenAI boolean coercion mismatch")
print(f"openai: {len(cases)} matched")
