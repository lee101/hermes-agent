# aiosignal Signal.__repr__

Standalone Mojo 1.2 dev conversion of `Signal.__repr__` from `aiosignal/__init__.py`, based on the supplied Python implementation.

Scope is `signal-display-owner-simple-string-integer-listeners-and-frozen-boolean`. The owner is a string displayed verbatim, frozen is a Boolean rendered as `True` or `False`, and listeners are ordered Mojo `Int` values displayed using Python list punctuation and decimal formatting. Duplicate values and empty lists are preserved.

The conversion excludes arbitrary Python objects, custom formatting and repr methods, arbitrary-precision integers, signal mutation, callback dispatch, and integration with aiosignal. The command-line driver accepts strings representable in process arguments, excluding embedded NUL characters.

## Build and check

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The checker requires the installed Python `aiosignal` package. It compares the compiled driver's exact stdout bytes against `repr()` of actual `Signal` instances in both frozen states.

## Driver

```sh
./driver owner 1 3 -2 3
```

Expected output is `<Signal owner=owner, frozen=True, [3, -2, 3]>`. The second argument is `0` for mutable or `1` for frozen. Remaining arguments are integer listeners.

Checked against aiosignal 1.4.0. See ../notices/aiosignal/ for upstream license information. Standalone only.
