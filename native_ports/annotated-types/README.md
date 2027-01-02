# Ordered signed-integer bound expansion

Standalone Mojo 1.2 dev conversion of `annotated-types`, `annotated_types/__init__.py`, `Interval.__iter__`, based on the supplied Python source.

`expand_interval` accepts four strings in `gt`, `ge`, `lt`, `le` order. Each is a decimal signed integer representable by Mojo `Int`, or `_` for Python `None`. It returns a `List[String]` containing one `Tag:value` entry per present bound, in `Gt`, `Ge`, `Lt`, `Le` order. Zero is present. Equal, redundant and contradictory bounds are preserved. No interval validation is performed.

The driver prints one entry per line. Four absent bounds produce no output. This subset uses eager serialized entries in place of Python's lazy metadata objects. It excludes arbitrary-precision integers, other comparable types and the rest of the package.

## Build and check

```sh
mojo build driver.mojo -o driver
./driver -3 _ 0 8
python check.py ./driver
```

The checker requires the installed `annotated-types` Python package. It compares the compiled driver's output with actual `Interval` iteration across 259 cases, including every presence pattern, negative values, zero, repeated values, contradictory bounds and signed 32-bit endpoints.

Checked against annotated-types 0.8.0. See ../notices/annotated-types/ for upstream license information. Standalone only.
