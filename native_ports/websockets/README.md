# websockets build_host

Bounded pure Mojo 1.2 port of `websockets.headers.build_host`, based on the supplied Python source and py2mojo draft. The native IPv6 recognizer replaces the draft's unresolved Python `ipaddress` call.

Supports ASCII hostnames, IPv4, full and compressed hexadecimal IPv6, and ordinary malformed colon-containing hosts. Preserves spelling and brackets valid IPv6. Omits default ports 80 and 443 according to `secure` unless forced.

Excludes scoped IPv6, embedded dotted IPv4 in IPv6, ports outside Mojo `Int`, and arguments containing NUL or line breaks. The driver expects groups of four arguments `host port secure always_include_port` with decimal ports and `0` or `1` flags. It prints one result per line.

Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py /path/to/driver` using Jojo's environment. The checker compares against the installed websockets function. Python is only used for verification.
