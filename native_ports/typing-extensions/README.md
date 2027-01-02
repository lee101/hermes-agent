# `_unpack_args` standalone Mojo port

Provenance is the supplied `typing_extensions.py` implementation of `typing_extensions._unpack_args` from typing-extensions. This port targets Mojo 1.2 dev.

## Scope

`Arg` represents an integer scalar (`s`), a fixed tuple descriptor (`f`), or a tuple descriptor ending in Ellipsis (`e`). The payload contains Mojo `Int` values. A scalar has exactly one value. The `e` tag represents the final Ellipsis separately from its integer prefix.

`_unpack_args` expands fixed descriptors by one level, removes empty fixed descriptors, and preserves scalars and Ellipsis-terminated descriptors in order. Duplicates are preserved. The result uses value copies. Python object identity, dynamic attribute lookup, nested descriptors, arbitrary Python objects, and integers outside the Mojo `Int` range are outside this subset.

## Driver protocol

Pass consecutive arguments as `s VALUE`, `f COUNT VALUES...`, or `e COUNT VALUES...`. Counts exclude the trailing Ellipsis. `f 0` represents an empty fixed tuple and `e 0` represents an Ellipsis-only tuple. The driver prints the resulting token sequence with one token per line. An empty result produces no output.

## Build and compare

```sh
mojo build driver.mojo -o driver
python -B check.py ./driver
```

The checker requires an installed typing-extensions version exposing `_unpack_args`. It constructs Python descriptors with `__typing_unpacked_tuple_args__`, calls the installed implementation, and compares its encoded results with the compiled driver across 15 cases. It requires no network access or temporary files.

Checked against typing-extensions 4.16.0. See ../notices/typing-extensions/ for upstream license information. Standalone only.
