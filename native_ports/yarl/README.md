# Bounded yarl split_netloc port

Manual Mojo 1.2 conversion of the supplied `yarl/_parse.py` function. The supplied py2mojo attempt exited 1 and flagged the function for manual review. The runtime uses only Mojo.

Scope covers printable ASCII netlocs up to 1024 bytes, with unsigned decimal ports, empty ports, and malformed ports containing letters or extra colons. It preserves last-`@` splitting, first-colon credential splitting, empty passwords, bracket handling, and port range errors. A missing closing bracket follows the supplied function's behavior.

Excluded are Unicode, control characters, Python integer syntax involving signs, whitespace or underscores, and full URL or IP address validation. The caller supplies inputs within scope.

The driver emits one tab-separated record per argument. `O` precedes four fields in tuple order. `-` means None and `+` prefixes a present value. `E` precedes a ValueError message.

Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py /path/to/driver` using Jojo's environment. The checker compares records against the installed `yarl._parse.split_netloc` and exits nonzero on mismatch.
