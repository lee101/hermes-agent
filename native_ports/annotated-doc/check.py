"""Compare native Doc.repr against installed annotated_doc.Doc."""
import subprocess
import sys

from annotated_doc import Doc


def main(driver: str) -> None:
    samples = [
        "",
        "Who to say hi to",
        "it's ok",
        'say "hello"',
        "both 'single' and \"double\"",
        "back\\slash",
        "tab\there",
    ]
    expected = [repr(Doc(s)) for s in samples]
    actual = subprocess.check_output([driver, *samples], text=True, timeout=10).splitlines()
    if actual != expected:
        raise SystemExit(f"annotated-doc mismatch: {actual} != {expected}")
    print(f"annotated-doc: {len(expected)} matches")


if __name__ == "__main__":
    main(sys.argv[1])
