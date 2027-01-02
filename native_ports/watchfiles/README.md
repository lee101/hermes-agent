# watchfiles split_cmd

Hand-written Mojo 1.2 conversion of the supplied `watchfiles/run.py` function and py2mojo draft. The original delegates to `shlex.split`. This port implements its POSIX branch directly in Mojo.

Supports UTF-8 commands, ASCII shell whitespace, single and double quotes, adjacent fragments, empty arguments, escapes, literal comment markers and malformed-input errors. Windows non-POSIX parsing and embedded NUL arguments are excluded. No shell execution or expansion occurs.

The driver emits a token count followed by UTF-8 byte lengths and token contents, each followed by a newline. Errors use an `ERROR` line.

Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py /path/to/driver` on POSIX with watchfiles installed. The checker compares synthetic cases against the installed function, including error messages and exact output bytes.
