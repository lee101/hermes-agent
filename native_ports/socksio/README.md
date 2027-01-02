# socksio address splitting

Bounded Mojo 1.2 port of `socksio/utils.py::split_address_port_from_string`, based on the supplied Python source and py2mojo draft. The runtime uses only Mojo.

Supports ASCII domain or IPv4-style hosts with a single colon separator, conventional bracketed IPv6 literals, and one to nine ASCII decimal port digits. Leading zeros are accepted. There is no host validation or network port range check. Missing, empty and nondecimal ports in the tested subset raise a Mojo error.

Excludes bytes decoding, signed or whitespace-padded ports, underscores, Unicode digits, larger integers, malformed bracket syntax and full IPv6 regex equivalence. Error messages are abbreviated. Driver inputs exclude tabs, newlines and NUL.

Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py /path/to/driver` using Jojo's environment. The checker compares each output with the installed socksio function, including error outcomes, and exits nonzero on mismatch.
