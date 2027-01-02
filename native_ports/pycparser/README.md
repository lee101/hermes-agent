# pycparser `_repr` standalone Mojo port

## Provenance

Converted from the supplied Python implementation of `_repr` in `pycparser/c_ast.py`, using the supplied py2mojo draft as a reference. Targets Mojo 1.2 dev.

## Scope

Accepts exactly `List[List[Int]]`, including empty outer lists, empty rows, uneven rows, zero and negative integers within the target Mojo `Int` range. Preserves the original brackets, comma separators, newlines and indentation. The returned string has no trailing newline after the final bracket.

The two list levels are formatted directly. Arbitrary recursion, mixed element types, booleans, arbitrary-precision integers and other Python `repr` behavior are outside this subset.

## Build and check

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The checker requires an installed pycparser exposing `pycparser.c_ast._repr`. It compares the compiled driver's stdout byte for byte against that implementation, including the newline added by `print`. It performs no downloads or explicit file writes.

## Driver protocol

Each row is encoded as its decimal length followed by that many decimal integers. No arguments encode an empty outer list. A zero length encodes an empty row.

```sh
./driver 2 1 -2 0 1 3
```

This represents `[[1, -2], [], [3]]`.

The port is standalone and requires no Jojo integration.

Checked against pycparser 3.12. See ../notices/pycparser/ for upstream terms. Standalone only.
