"""Compare path quoting and query appending with Uvicorn."""

from itertools import chain, product
import subprocess
import sys

from uvicorn.protocols.utils import get_path_with_query_string


def main(driver: str) -> None:
    paths = ["", "/", "/a%2Fb", "/a b?q#f", "/🥝/日", "a" * 4096]
    paths.extend(f"/{chr(i)}/" for i in range(1, 128))
    cases = list(product(paths, ["", "a=b&c=%20", "?a+b", "x #\n"]))
    expected = "".join(
        get_path_with_query_string({"path": path, "query_string": query.encode()}) + "\n"
        for path, query in cases
    )
    actual = subprocess.check_output([driver, *chain.from_iterable(cases)], timeout=10)
    if actual != expected.encode():
        raise SystemExit("Uvicorn path/query mismatch")
    try:
        get_path_with_query_string({"path": "/", "query_string": "é".encode()})
    except UnicodeDecodeError:
        rejected = subprocess.run([driver, "/", "é"], capture_output=True, timeout=10)
        if rejected.returncode <= 0 or b"query must be ASCII" not in rejected.stderr:
            raise SystemExit("expected an ASCII query error")
    else:
        raise SystemExit("Uvicorn accepted a non-ASCII query")
    print(f"uvicorn: {len(cases) + 1} cases passed")


if __name__ == "__main__":
    main(sys.argv[1])
