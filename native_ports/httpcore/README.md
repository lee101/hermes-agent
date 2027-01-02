# ASCII header predicate

Bounded Mojo 1.2 port of the string acceptance branch of `httpcore/_models.py::enforce_bytes`, based on the supplied original and py2mojo draft.

`ascii_header(value: String) -> Bool` accepts exactly ASCII characters U+0000 through U+007F, including empty strings and controls. It scans UTF-8 bytes and rejects the first byte above 127. Runtime is O(n) with O(1) extra space and no Python dependency.

Excluded are bytes passthrough, byte conversion, type dispatch, exception messages and HTTP header syntax validation. The CLI cannot transport embedded NUL.

`driver.mojo` emits one 1 or 0 per argument. Run `.venv/bin/python -I check.py /path/to/driver` to compare against installed httpcore.
