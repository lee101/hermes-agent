# preserve_literal

Bounded native Mojo 1.2 port of `ruamel/yaml/scalarstring.py::preserve_literal`, based on the supplied original and py2mojo draft (exit 0).

The port normalizes CRLF and lone CR to LF in one UTF-8 byte scan. All other text is preserved. It returns a Mojo `String`. Python `LiteralScalarString` subclass identity, YAML style metadata and serialization are excluded. The runtime uses no Python.

The driver prints each normalized argument followed by one LF. Arguments must be valid UTF-8 without embedded NUL and fit OS argument limits.

Run `.venv/bin/python -I check.py /path/to/driver` after compilation. The checker compares raw stdout bytes against the installed ruamel.yaml function, including the driver's final LF, and fails on any mismatch or driver error.
