# AnyIO IPv6 socket address conversion

Bounded pure Mojo 1.2 port of `anyio/_core/_sockets.py::convert_ipv6_sockaddr`, adapted from the supplied Python source and py2mojo draft. The draft's dynamic tuple dispatch is replaced with positional arguments and defaults.

Supports `(host, port)` and `(host, port, flowinfo, scope_id)`. Flow information is discarded. A nonzero scope replaces everything from the first `%` onward with `%` and the decimal scope ID. Zero or omitted scope preserves the host exactly.

The driver accepts one address per invocation and prints the host and port on separate lines. Inputs are single-line socket address strings and integers representable by Mojo `Int`. Arbitrary Python objects, other tuple lengths, object identity, malformed inputs and Python unbounded integers are excluded. No Python runtime or network access is needed by the port.

Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py /path/to/driver` using Jojo's environment. The checker compares 12 cases against the installed AnyIO function and fails on malformed output, mismatches or driver errors.
