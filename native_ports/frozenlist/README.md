# FrozenList.insert

Standalone Mojo 1.2 dev conversion of `FrozenList.insert` from `frozenlist/__init__.py`, based on the supplied Python source.

The port accepts a mutable `List[Int]`, a frozen flag, a signed `Int` position and an `Int` item. Negative positions count from the end. Positions outside the list clamp to the beginning or end. Frozen input raises `Error` with the original message before any mutation. The driver reports this as Python's `RuntimeError` and prints the unchanged contents.

The subset covers machine-sized integers and one insertion per invocation. It excludes arbitrary Python objects, index conversion protocols, integers outside the native `Int` range and the rest of the `FrozenList` API.

## Build and compare

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The checker requires the installed Python `frozenlist` package. It compares status and resulting contents against `FrozenList.insert` for empty and populated lists, signed boundary positions, duplicate values and frozen inputs.

## Driver protocol

```sh
./driver 0 -1 42 1 2 3
```

Arguments are the frozen flag (`0` or `1`), position, item and zero or more initial integers. Output begins with `OK` or `RuntimeError: Cannot modify frozen list.`, followed by one resulting integer per line.

Checked against frozenlist 1.8.0. See ../notices/frozenlist/ for upstream license information. Standalone only.
