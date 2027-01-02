# Bounded Mojo _parseparam

Pure Mojo 1.2 port of the supplied `python_multipart/multipart.py` function and py2mojo draft. The upstream comment credits CPython 3.14.2 `email.message._parseparam`.

Scope covers printable ASCII and horizontal tabs, including empty fields, escaped quotes, embedded semicolons, first-equals normalization and ASCII name lowercasing. Only unescaped quotes toggle delimiter recognition. Unicode, other control characters, RFC 2231 decoding and full multipart parsing are excluded.

The driver emits a field count followed by one line per field for each argument. Run `.venv/bin/python -I check.py /path/to/driver` to compare against the installed Python function.
