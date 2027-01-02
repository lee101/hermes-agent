# Literal type classification

Standalone Mojo 1.2 dev conversion of `_literal_type_check` from `typing-inspection`, `typing_inspection/introspection.py`, based on the supplied Python implementation.

## Scope

The Mojo function accepts an explicit, case-sensitive `String` tag and returns `Bool`. Accepted tags are `int`, `bytes`, `str`, `bool`, `Enum`, `None`, and `NoneType`. All other tags return `False`, including `float`, `list`, `complex`, and unknown tags.

The caller supplies the corresponding category. Python subclasses of allowed types use their allowed base category. Boolean values qualify through Python's `int` hierarchy. Enum members use `Enum`, including members with numeric mixins. `NoneType` represents the exact Python object `type(None)`. Ordinary class objects use `type`.

This subset covers acceptance and rejection only. It excludes runtime Python object inspection, value conversion, exception message formatting, and broader annotation processing.

## Build and check

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The driver prints one `ok` or `TypeError` line per argument. The checker invokes the compiled driver and compares each result with the installed `typing_inspection.introspection._literal_type_check` on representative Python values, including subclasses, enum members, special values, and rejected containers. It exits unsuccessfully on a mismatch or driver failure. The checker requires an existing installation of `typing-inspection` and performs no downloads or file writes.

Checked against typing-inspection 0.4.5. See ../notices/typing-inspection/ for upstream license information. Standalone only.
