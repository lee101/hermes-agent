"""Compare native projected_tool_result against installed nemo_relay."""
import json
import subprocess
import sys

from nemo_relay._tool_result import TOOL_RESULT_SCHEMA, projected_tool_result


def main(driver: str) -> None:
    payloads = [
        {"schema": TOOL_RESULT_SCHEMA, "content": "ok", "result": {"a": 1}, "is_error": False},
        {"schema": TOOL_RESULT_SCHEMA, "content": None, "result": 0, "is_error": True},
        {"schema": TOOL_RESULT_SCHEMA, "content": [{"type": "text", "text": "hi"}], "result": None, "is_error": False},
        {"schema": "other@1", "content": "ok", "result": 1, "is_error": False},
        {"schema": TOOL_RESULT_SCHEMA, "content": "ok", "is_error": False},
        {"schema": TOOL_RESULT_SCHEMA, "result": 1, "is_error": False},
        {"schema": TOOL_RESULT_SCHEMA, "content": 123, "result": 1, "is_error": False},
        {"schema": TOOL_RESULT_SCHEMA, "content": {}, "result": 1, "is_error": False},
        {"schema": TOOL_RESULT_SCHEMA, "content": "ok", "result": 1, "is_error": "false"},
        {"schema": TOOL_RESULT_SCHEMA, "content": "ok", "result": 1},
        [1, 2, 3],
        "hello",
        None,
    ]
    args = [json.dumps(p, separators=(",", ":")) for p in payloads]
    expected = []
    for p in payloads:
        res = projected_tool_result(p)
        if res is None:
            expected.append("NONE")
        else:
            content, is_err = res
            expected.append(f"OK|{'true' if is_err else 'false'}|{json.dumps(content, separators=(',', ':'))}")
    actual = subprocess.check_output([driver, *args], text=True, timeout=10).splitlines()
    if actual != expected:
        for idx, (a, e) in enumerate(zip(actual, expected)):
            if a != e:
                raise SystemExit(f"nemo-relay mismatch at {idx}: {a!r} != {e!r}")
        raise SystemExit("nemo-relay count mismatch")
    print(f"nemo-relay: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
