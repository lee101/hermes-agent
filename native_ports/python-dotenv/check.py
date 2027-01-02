"""Check the prebuilt scanner against python-dotenv without resolving tokens."""

from itertools import product
import subprocess
import sys

from dotenv.variables import Literal, parse_variables


def expected(value: str) -> str:
    offset = 0
    fields = []
    for atom in parse_variables(value):
        if isinstance(atom, Literal):
            end = offset + len(atom.value.encode())
            fields.append(f"0 {offset} {end} -1;")
            offset = end
        else:
            start = offset + 2
            end = start + len(atom.name.encode())
            separator = -1
            if atom.default is not None:
                separator = end
                end += 2 + len(atom.default.encode())
            fields.append(f"1 {start} {end} {separator};")
            offset = end + 1
    return "".join(fields) + "\n"


def main(driver: str) -> None:
    fragments = ["", "$", "{", "}", "${", ":-", ":", "é", "${X}", "${日:-🥝}", "\n"]
    cases = ["".join(row) for row in product(fragments, repeat=3)]
    cases.extend(["${:-}", "${a:-${b}}", "${x:?${ok}}", "${" * 1000])
    actual = subprocess.check_output([driver, *cases], timeout=10)
    if actual != "".join(map(expected, cases)).encode():
        raise SystemExit("python-dotenv token mismatch")
    print(f"python-dotenv: {len(cases)} cases passed")


if __name__ == "__main__":
    main(sys.argv[1])
