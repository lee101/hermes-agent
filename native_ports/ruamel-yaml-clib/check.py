"""Compare native YAML scalar scanner against installed ruamel.yaml C loader (_ruamel_yaml)."""
import subprocess
import sys

from ruamel.yaml import YAML


def main(driver: str) -> None:
    yaml = YAML(typ="safe", pure=False)
    docs = [
        "model: gpt-5\nprovider: openai\n",
        "# comment\n---\nname: 'jojo'\nmode: \"native\" # inline\n...\n",
        "max_turns: 25\nstream: true\n",
        "base_url: https://openrouter.ai/api/v1\n",
        "a: 1\nb: hello world\n",
    ]
    expected = []
    for d in docs:
        parsed = yaml.load(d)
        parts = []
        for k, v in parsed.items():
            if isinstance(v, bool):
                vs = "true" if v else "false"
            else:
                vs = str(v)
            parts.append(f"{k}={vs}")
        expected.append(";".join(parts))
    actual = subprocess.check_output([driver, *docs], text=True, timeout=10).splitlines()
    if actual != expected:
        raise SystemExit(f"ruamel-yaml-clib mismatch: {actual} != {expected}")
    print(f"ruamel-yaml-clib: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
